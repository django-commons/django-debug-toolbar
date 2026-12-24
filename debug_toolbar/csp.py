"""
Let the toolbar's scripts run under the page's Content Security Policy.

The middleware adds a hash of each toolbar script to the response's policy.
Browsers only match a hash against an external script when the script is
loaded with the same hash as its integrity metadata. The toolbar template
gives that metadata to the browser with an import map, which covers the
script tags, the modules they import and the panel scripts added later.
"""

import base64
import hashlib
import json
from functools import cache
from pathlib import Path

from django.templatetags.static import static

HEADERS = ("Content-Security-Policy", "Content-Security-Policy-Report-Only")
# A hash only allows a script under the most specific directive present.
SCRIPT_DIRECTIVES = ("script-src-elem", "script-src")
FALLBACK_DIRECTIVE = "default-src"
SCRIPTS_DIR = Path(__file__).resolve().parent / "static" / "debug_toolbar" / "js"


def _sha256(content: bytes) -> str:
    return "sha256-" + base64.b64encode(hashlib.sha256(content).digest()).decode()


@cache
def script_hashes() -> dict[str, str]:
    """
    Map the static path of each toolbar script to its ``sha256-...`` digest.
    """
    return {
        f"debug_toolbar/js/{path.name}": _sha256(path.read_bytes())
        for path in sorted(SCRIPTS_DIR.glob("*.js"))
    }


def import_map() -> str:
    """
    Return the import map that gives the browser the integrity of the
    toolbar's scripts.
    """
    integrity = {static(path): digest for path, digest in script_hashes().items()}
    # Escape "<" so the JSON can't close the surrounding <script> element.
    return json.dumps({"integrity": integrity}).replace("<", "\\u003c")


def has_policy(response) -> bool:
    return any(header in response for header in HEADERS)


def update_response(response) -> None:
    """
    Allow the toolbar's scripts in the response's Content Security Policies.
    """
    sources = [f"'{digest}'" for digest in script_hashes().values()]
    sources.append(f"'{_sha256(import_map().encode())}'")
    for header in HEADERS:
        if header in response:
            response.headers[header] = update_policy(response.headers[header], sources)


def update_policy(header: str, sources: list[str]) -> str:
    """
    Add ``sources`` to the directives that control scripts in each policy of
    a Content-Security-Policy header value.
    """
    return ", ".join(
        _update_single_policy(policy, sources) for policy in header.split(",")
    )


def _update_single_policy(policy: str, sources: list[str]) -> str:
    directives = [d.split() for d in policy.split(";") if d.strip()]
    names = {directive[0].lower() for directive in directives}
    targets = [name for name in SCRIPT_DIRECTIVES if name in names]
    if not targets and FALLBACK_DIRECTIVE in names:
        targets = [FALLBACK_DIRECTIVE]

    updated = []
    for name, *values in directives:
        if name.lower() in targets and not _allows_any_inline(values):
            values = [v for v in values if v.lower() != "'none'"] + sources
        updated.append(" ".join([name, *values]))
    return "; ".join(updated)


def _allows_any_inline(values: list[str]) -> bool:
    """
    Return whether the directive relies on 'unsafe-inline', which browsers
    ignore once a hash is present. The page's own scripts would then break.
    """
    lowered = [value.lower() for value in values]
    return "'unsafe-inline'" in lowered and not any(
        value.startswith(("'nonce-", "'sha256-", "'sha384-", "'sha512-"))
        for value in lowered
    )
