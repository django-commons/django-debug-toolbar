"""
Let the toolbar run under the page's Content Security Policy.

The middleware adds what the toolbar needs to the response's policy, and
nothing else, so the policy still applies to the page itself:

* ``toolbar.js`` is allowed by its hash. Browsers only match a hash against an
  external script when its tag has the same hash as ``integrity`` attribute.
* The styles are allowed by their hashes. Hashes don't work for external
  stylesheets, so the template inlines them when there is a policy.
* ``font-src`` and ``connect-src`` don't support hashes. They get the URLs of
  the toolbar's fonts and views.
"""

from __future__ import annotations

import base64
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from django.core.exceptions import DisallowedHost
from django.http import HttpRequest, HttpResponse
from django.templatetags.static import static
from django.urls import reverse

HEADERS = ("Content-Security-Policy", "Content-Security-Policy-Report-Only")
HASH_DIRECTIVES = ("script-src", "style-src")
STATIC_DIR = Path(__file__).resolve().parent / "static" / "debug_toolbar"


@dataclass(frozen=True)
class Assets:
    """The toolbar's assets in the form needed to allow them in a policy."""

    script_integrity: str
    fonts_css: str
    toolbar_css: str
    font_urls: tuple[str, ...]

    @classmethod
    def load(cls) -> Assets:
        font_urls = []

        def absolute_font_url(match: re.Match[str]) -> str:
            # Relative URLs in an inline style are relative to the page.
            font_urls.append(static(f"debug_toolbar/{match[1]}"))
            return f'url("{font_urls[-1]}")'

        return cls(
            script_integrity=_digest((STATIC_DIR / "js/toolbar.js").read_bytes()),
            fonts_css=re.sub(
                r'url\("\.\./([^"]+)"\)', absolute_font_url, _read_css("fonts.css")
            ),
            toolbar_css=_read_css("toolbar.css"),
            font_urls=tuple(font_urls),
        )


def _read_css(name: str) -> str:
    return (STATIC_DIR / "css" / name).read_text(encoding="utf-8")


def _digest(content: bytes) -> str:
    return "sha384-" + base64.b64encode(hashlib.sha384(content).digest()).decode()


def get_assets(response: HttpResponse) -> Assets | None:
    """
    Return the toolbar's assets if the response has a policy to add them to.
    """
    if any(header in response for header in HEADERS):
        return Assets.load()
    return None


def update_response(
    request: HttpRequest, response: HttpResponse, assets: Assets
) -> None:
    """
    Allow the toolbar's assets in the response's Content Security Policies.
    """
    # The common prefix of the toolbar's views, including those of panels.
    views_url = reverse("djdt:render_panel").removesuffix("render_panel/")
    sources = {
        "script-src": [f"'{assets.script_integrity}'"],
        "style-src": [
            f"'{_digest(css.encode())}'"
            for css in (assets.fonts_css, assets.toolbar_css)
        ],
        "font-src": _url_sources(request, assets.font_urls),
        "connect-src": _url_sources(request, [views_url]),
    }
    for header in HEADERS:
        if header in response:
            response.headers[header] = update_policy(response.headers[header], sources)


def _url_sources(request: HttpRequest, urls) -> list[str]:
    try:
        return [
            # A source can't have a query string.
            urlsplit(request.build_absolute_uri(url))._replace(query="").geturl()
            for url in urls
        ]
    except DisallowedHost:
        return []


def update_policy(header: str, sources: dict[str, list[str]]) -> str:
    """
    Add ``sources``, a list for each directive, to each policy of a
    Content-Security-Policy header value.
    """
    return ", ".join(
        _update_single_policy(policy, sources) for policy in header.split(",")
    )


def _update_single_policy(policy: str, sources: dict[str, list[str]]) -> str:
    directives: dict[str, list[str]] = {}
    for directive in policy.split(";"):
        if directive.strip():
            name, *values = directive.split()
            # Browsers ignore a repeated directive.
            directives.setdefault(name.lower(), values)

    for name, added in sources.items():
        # Browsers only look at the most specific directive.
        for candidate in (f"{name}-elem", name, "default-src"):
            if candidate in directives:
                break
        else:
            continue
        values = directives[candidate]
        if not added or (name in HASH_DIRECTIVES and _allows_any_inline(values)):
            continue
        # Copy default-src to the directive instead of changing it, so the
        # sources are only allowed where they are needed.
        target = name if candidate == "default-src" else candidate
        directives[target] = [v for v in values if v.lower() != "'none'"] + added

    return "; ".join(" ".join([name, *values]) for name, values in directives.items())


def _allows_any_inline(values: list[str]) -> bool:
    """
    Return whether the directive relies on 'unsafe-inline', which browsers
    ignore once a hash is present. The page's own code would then break.
    """
    lowered = [value.lower() for value in values]
    return "'unsafe-inline'" in lowered and not any(
        value.startswith(("'nonce-", "'sha256-", "'sha384-", "'sha512-"))
        for value in lowered
    )
