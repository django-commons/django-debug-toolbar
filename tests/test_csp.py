import json
import re

from django.http import HttpResponse
from django.test import SimpleTestCase
from django.test.utils import override_settings

from debug_toolbar import csp

from .base import IntegrationTestCase
from .test_csp_rendering import MIDDLEWARE_CSP_LIB_LAST

HASHES = ["'sha256-a'", "'sha256-b'"]


class UpdatePolicyTestCase(SimpleTestCase):
    def test_script_src(self):
        self.assertEqual(
            csp.update_policy("default-src 'self'; script-src 'self'", HASHES),
            "default-src 'self'; script-src 'self' 'sha256-a' 'sha256-b'",
        )

    def test_script_src_elem(self):
        self.assertEqual(
            csp.update_policy("script-src-elem 'self'; script-src 'self'", HASHES),
            "script-src-elem 'self' 'sha256-a' 'sha256-b'; "
            "script-src 'self' 'sha256-a' 'sha256-b'",
        )

    def test_default_src_fallback(self):
        self.assertEqual(
            csp.update_policy("default-src 'self'; style-src 'self'", HASHES),
            "default-src 'self' 'sha256-a' 'sha256-b'; style-src 'self'",
        )

    def test_no_script_directive(self):
        self.assertEqual(
            csp.update_policy("img-src 'self'", HASHES),
            "img-src 'self'",
        )

    def test_nonce_kept(self):
        self.assertEqual(
            csp.update_policy("script-src 'nonce-abc' 'strict-dynamic'", HASHES),
            "script-src 'nonce-abc' 'strict-dynamic' 'sha256-a' 'sha256-b'",
        )

    def test_none_replaced(self):
        self.assertEqual(
            csp.update_policy("script-src 'none'", HASHES),
            "script-src 'sha256-a' 'sha256-b'",
        )

    def test_unsafe_inline_untouched(self):
        # A hash would make browsers ignore 'unsafe-inline'.
        self.assertEqual(
            csp.update_policy("script-src 'self' 'unsafe-inline'", HASHES),
            "script-src 'self' 'unsafe-inline'",
        )

    def test_multiple_policies(self):
        self.assertEqual(
            csp.update_policy("script-src 'self', default-src 'none'", HASHES),
            "script-src 'self' 'sha256-a' 'sha256-b', default-src 'sha256-a' 'sha256-b'",
        )


class UpdateResponseTestCase(SimpleTestCase):
    def test_no_policy(self):
        response = HttpResponse()
        csp.update_response(response)
        self.assertNotIn("Content-Security-Policy", response)
        self.assertNotIn("Content-Security-Policy-Report-Only", response)

    def test_both_headers(self):
        response = HttpResponse()
        response["Content-Security-Policy"] = "script-src 'self'"
        response["Content-Security-Policy-Report-Only"] = "script-src 'none'"
        csp.update_response(response)
        toolbar_hash = csp.script_hashes()["debug_toolbar/js/toolbar.js"]
        self.assertIn(toolbar_hash, response["Content-Security-Policy"])
        self.assertIn(toolbar_hash, response["Content-Security-Policy-Report-Only"])


@override_settings(DEBUG=True)
class ToolbarScriptHashesTestCase(IntegrationTestCase):
    def get_import_map(self, response):
        match = re.search(rb'<script type="importmap">(.*?)</script>', response.content)
        return match and match[1].decode()

    def test_policy_allows_toolbar_scripts(self):
        with self.settings(
            MIDDLEWARE=MIDDLEWARE_CSP_LIB_LAST,
            CONTENT_SECURITY_POLICY={"DIRECTIVES": {"script-src": ["'none'"]}},
        ):
            response = self.client.get("/regular/basic/")
        policy = response["Content-Security-Policy"]
        for path, digest in csp.script_hashes().items():
            self.assertIn(f"'{digest}'", policy, path)

        import_map = self.get_import_map(response)
        self.assertIsNotNone(import_map)
        self.assertIn(f"'{csp._sha256(import_map.encode())}'", policy)
        self.assertEqual(
            json.loads(import_map)["integrity"]["/static/debug_toolbar/js/toolbar.js"],
            csp.script_hashes()["debug_toolbar/js/toolbar.js"],
        )

    def test_no_policy(self):
        response = self.client.get("/regular/basic/")
        self.assertContains(response, "djDebug")
        self.assertNotIn("Content-Security-Policy", response)
        self.assertIsNone(self.get_import_map(response))
