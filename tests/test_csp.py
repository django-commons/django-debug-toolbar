import base64
import hashlib
import re
from pathlib import Path

from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase
from django.test.utils import override_settings

from debug_toolbar import csp

from .base import IntegrationTestCase
from .test_csp_rendering import MIDDLEWARE_CSP_LIB_BEFORE, MIDDLEWARE_CSP_LIB_LAST

SOURCES = {
    "script-src": ["'sha384-js'"],
    "style-src": ["'sha384-css'"],
    "font-src": ["http://testserver/a.woff2"],
    "connect-src": ["http://testserver/__debug__/"],
}


class UpdatePolicyTestCase(SimpleTestCase):
    def assertPolicy(self, policy, expected):
        self.assertEqual(csp.update_policy(policy, SOURCES), expected)

    def test_directives(self):
        self.assertPolicy(
            "script-src 'self'; style-src 'self'; font-src 'self'; connect-src 'self'",
            "script-src 'self' 'sha384-js'; "
            "style-src 'self' 'sha384-css'; "
            "font-src 'self' http://testserver/a.woff2; "
            "connect-src 'self' http://testserver/__debug__/",
        )

    def test_most_specific_directive(self):
        self.assertPolicy(
            "script-src-elem 'self'; script-src 'self'; style-src-elem 'none'",
            "script-src-elem 'self' 'sha384-js'; script-src 'self'; "
            "style-src-elem 'sha384-css'",
        )

    def test_default_src_is_copied(self):
        self.assertPolicy(
            "default-src 'none'; style-src 'self'",
            "default-src 'none'; style-src 'self' 'sha384-css'; "
            "script-src 'sha384-js'; "
            "font-src http://testserver/a.woff2; "
            "connect-src http://testserver/__debug__/",
        )

    def test_unrestricted(self):
        self.assertPolicy("img-src 'self'", "img-src 'self'")

    def test_nonce_kept(self):
        self.assertPolicy(
            "script-src 'nonce-aBc' 'strict-dynamic' 'unsafe-inline'",
            "script-src 'nonce-aBc' 'strict-dynamic' 'unsafe-inline' 'sha384-js'",
        )

    def test_unsafe_inline_untouched(self):
        # A hash would make browsers ignore 'unsafe-inline'.
        self.assertPolicy(
            "script-src 'unsafe-inline'; style-src 'self' 'unsafe-inline'",
            "script-src 'unsafe-inline'; style-src 'self' 'unsafe-inline'",
        )
        self.assertPolicy(
            "default-src 'self' 'unsafe-inline'",
            "default-src 'self' 'unsafe-inline'; "
            "font-src 'self' 'unsafe-inline' http://testserver/a.woff2; "
            "connect-src 'self' 'unsafe-inline' http://testserver/__debug__/",
        )

    def test_repeated_directive(self):
        self.assertPolicy(
            "SCRIPT-SRC 'none'; script-src 'self'", "script-src 'sha384-js'"
        )

    def test_multiple_policies(self):
        self.assertPolicy(
            "script-src 'self', script-src 'none'",
            "script-src 'self' 'sha384-js', script-src 'sha384-js'",
        )


class UpdateResponseTestCase(SimpleTestCase):
    def update(self, response, **extra):
        request = RequestFactory().get("/", **extra)
        csp.update_response(request, response, csp.Assets.load())

    def test_no_policy(self):
        response = HttpResponse()
        self.assertIsNone(csp.get_assets(response))
        self.update(response)
        self.assertNotIn("Content-Security-Policy", response)
        self.assertNotIn("Content-Security-Policy-Report-Only", response)

    def test_both_headers(self):
        response = HttpResponse()
        response["Content-Security-Policy"] = "script-src 'self'"
        response["Content-Security-Policy-Report-Only"] = "script-src 'none'"
        self.update(response)
        script_hash = csp.Assets.load().script_integrity
        self.assertIn(script_hash, response["Content-Security-Policy"])
        self.assertIn(script_hash, response["Content-Security-Policy-Report-Only"])

    def test_url_sources(self):
        response = HttpResponse()
        response["Content-Security-Policy"] = "default-src 'none'"
        self.update(response)
        policy = response["Content-Security-Policy"]
        self.assertIn("connect-src http://testserver/__debug__/;", f"{policy};")
        self.assertIn(
            "font-src http://testserver/static/debug_toolbar/fonts/Alef-Bold.woff2 ",
            policy,
        )

    @override_settings(STATIC_URL="https://cdn.example.com/")
    def test_static_files_on_another_host(self):
        response = HttpResponse()
        response["Content-Security-Policy"] = "font-src 'none'"
        self.update(response)
        self.assertIn(
            "font-src https://cdn.example.com/debug_toolbar/fonts/Alef-Bold.woff2 ",
            response["Content-Security-Policy"],
        )

    def test_disallowed_host(self):
        response = HttpResponse()
        response["Content-Security-Policy"] = "default-src 'none'"
        self.update(response, HTTP_HOST="not a host")
        policy = response["Content-Security-Policy"]
        self.assertIn("script-src 'sha384-", policy)
        self.assertNotIn("connect-src", policy)


class AssetsTestCase(SimpleTestCase):
    def test_script_has_no_imports(self):
        # The integrity of a script tag doesn't cover the modules it imports.
        script = (csp.STATIC_DIR / "js/toolbar.js").read_text(encoding="utf-8")
        self.assertNotRegex(script, r"(?m)^\s*(import\b|export\b.*\bfrom\b)")

    def test_styles_can_be_inlined(self):
        assets = csp.Assets.load()
        for css in (assets.fonts_css, assets.toolbar_css):
            self.assertNotIn("../", css)
            self.assertNotIn("</", css)
            # The response's charset might not be UTF-8.
            self.assertTrue(css.isascii())
        for url in assets.font_urls:
            name = url.removeprefix("/static/debug_toolbar/")
            self.assertTrue(Path(csp.STATIC_DIR, name).is_file(), url)


@override_settings(DEBUG=True)
class ToolbarPolicyTestCase(IntegrationTestCase):
    def test_policy_allows_toolbar(self):
        with self.settings(
            MIDDLEWARE=MIDDLEWARE_CSP_LIB_LAST,
            CONTENT_SECURITY_POLICY={"DIRECTIVES": {"default-src": ["'none'"]}},
        ):
            response = self.client.get("/regular/basic/")
        policy = response["Content-Security-Policy"]
        content = response.content.decode()

        styles = re.findall(r"<style>(.*?)</style>", content, re.DOTALL)
        self.assertEqual(len(styles), 2)
        for style in styles:
            digest = hashlib.sha384(style.encode()).digest()
            self.assertIn(f"'sha384-{base64.b64encode(digest).decode()}'", policy)

        integrity = re.search(r'toolbar\.js" integrity="([^"]+)" async>', content)[1]
        self.assertIn(f"script-src '{integrity}'", policy)
        # Nothing in the toolbar needs these.
        self.assertNotIn("<link", content)
        self.assertNotIn("<img", content)

    def assertLinkedAssets(self, response):
        self.assertContains(response, "debug_toolbar/css/toolbar.css")
        self.assertNotContains(response, "<style")
        self.assertNotContains(response, "integrity=")

    def test_no_policy(self):
        response = self.client.get("/regular/basic/")
        self.assertNotIn("Content-Security-Policy", response)
        self.assertLinkedAssets(response)

    def test_policy_set_after_the_toolbar(self):
        # The toolbar can't change this policy. An inline style would need
        # more from it than a link does.
        with self.settings(
            MIDDLEWARE=MIDDLEWARE_CSP_LIB_BEFORE,
            CONTENT_SECURITY_POLICY={"DIRECTIVES": {"default-src": ["'self'"]}},
        ):
            response = self.client.get("/regular/basic/")
        self.assertIn("Content-Security-Policy", response)
        self.assertLinkedAssets(response)
