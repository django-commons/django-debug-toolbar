from debug_toolbar.panels.headers import HeadersPanel

from ..base import BaseTestCase


class HeadersPanelTestCase(BaseTestCase):
    panel_id = HeadersPanel.panel_id

    def test_non_string_environ_key(self):
        self.request.META[b"HTTP_OTHER"] = "ignored"
        self.request.META["HTTP_ACCEPT"] = "text/html"
        self.panel.process_request(self.request)
        self.assertEqual(self.panel.request_headers["Accept"], "text/html")
        self.assertNotIn("Other", self.panel.request_headers)
        self.assertEqual(self.panel.environ["REQUEST_METHOD"], "GET")
