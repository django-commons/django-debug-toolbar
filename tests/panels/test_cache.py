from django.core import cache

from debug_toolbar.panels.cache import CachePanel

from ..base import BaseTestCase


class ArrayLike:
    """
    Mimic how NumPy arrays compare, without depending on NumPy.

    ``array == array`` returns an array with one result per item, for example
    ``[True, False]``. Using that in an ``if`` raises a ValueError, because it's
    neither true nor false as a whole.
    """

    def __eq__(self, other):
        return self

    def __bool__(self):
        raise ValueError("Ambiguous truth value")


class CachePanelTestCase(BaseTestCase):
    panel_id = CachePanel.panel_id

    def test_recording(self):
        self.assertEqual(len(self.panel.calls), 0)
        cache.cache.set("foo", "bar")
        cache.cache.get("foo")
        cache.cache.delete("foo")
        self.assertFalse(cache.cache.touch("foo"))
        cache.cache.set("foo", "bar")
        self.assertTrue(cache.cache.touch("foo"))
        # Verify that the cache has a valid clear method.
        cache.cache.clear()
        self.assertEqual(len(self.panel.calls), 7)

    def test_recording_caches(self):
        self.assertEqual(len(self.panel.calls), 0)
        default_cache = cache.caches[cache.DEFAULT_CACHE_ALIAS]
        second_cache = cache.caches["second"]
        default_cache.set("foo", "bar")
        second_cache.get("foo")
        self.assertEqual(len(self.panel.calls), 2)

    def test_hits_and_misses(self):
        cache.cache.clear()
        cache.cache.get("foo")
        self.assertEqual(self.panel.hits, 0)
        self.assertEqual(self.panel.misses, 1)
        cache.cache.set("foo", 1)
        cache.cache.get("foo")
        self.assertEqual(self.panel.hits, 1)
        self.assertEqual(self.panel.misses, 1)
        cache.cache.get_many(["foo", "bar"])
        self.assertEqual(self.panel.hits, 2)
        self.assertEqual(self.panel.misses, 2)
        cache.cache.set("bar", 2)
        cache.cache.get_many(keys=["foo", "bar"])
        self.assertEqual(self.panel.hits, 4)
        self.assertEqual(self.panel.misses, 2)

    def test_get_many_with_iterator(self):
        cache.cache.clear()
        cache.cache.set("foo", 1)
        self.assertEqual(cache.cache.get_many(k for k in ["foo", "bar"]), {"foo": 1})
        self.assertEqual(cache.cache.get_many(keys=iter(["foo", "bar"])), {"foo": 1})
        self.assertEqual(self.panel.hits, 2)

    def test_get_default_counts_as_miss(self):
        """
        Using get that fetches a cached value that's the same as the default
        results in a miss despite it being a hit.
        """
        cache.cache.clear()

        # cached None with default None is ambiguous
        cache.cache.set("foo", None)
        self.assertIsNone(cache.cache.get("foo"))
        self.assertIsNone(cache.cache.get("foo"))
        self.assertEqual(self.panel.misses, 2)
        self.assertEqual(self.panel.hits, 0)

        # cached value equal to default is ambiguous
        cache.cache.set("bar", "baz")
        self.assertEqual(cache.cache.get("bar", "baz"), "baz")
        self.assertEqual(cache.cache.get("bar", "baz"), "baz")
        self.assertEqual(self.panel.misses, 4)
        self.assertEqual(self.panel.hits, 0)

    def test_get_with_array_values(self):
        cache.cache.set("array", ArrayLike())
        self.assertIsInstance(cache.cache.get("array"), ArrayLike)
        default = ArrayLike()
        self.assertIsInstance(cache.cache.get("array", default), ArrayLike)
        self.assertIs(cache.cache.get("missing", default), default)
        self.assertEqual(self.panel.hits, 2)
        self.assertEqual(self.panel.misses, 1)

    def test_get_with_args(self):
        """
        Test get to calculate the default in a variety of ways.
        """
        cache.cache.clear()
        self.assertIsNone(cache.cache.get("foo"))
        self.assertEqual(self.panel.misses, 1)
        self.assertEqual(cache.cache.get("foo", "bar"), "bar")
        self.assertEqual(self.panel.misses, 2)
        self.assertEqual(cache.cache.get("foo", default="bar"), "bar")
        self.assertEqual(self.panel.misses, 3)
        self.assertEqual(cache.cache.get(key="foo", default="bar"), "bar")
        self.assertEqual(self.panel.misses, 4)
        self.assertEqual(self.panel.hits, 0)

    def test_get_or_set_value(self):
        cache.cache.get_or_set("baz", "val")
        self.assertEqual(cache.cache.get("baz"), "val")
        calls = [
            (call["name"], call["args"], call["kwargs"]) for call in self.panel.calls
        ]
        self.assertEqual(
            calls,
            [
                ("get_or_set", ("baz", "val"), {}),
                ("get", ("baz",), {}),
            ],
        )
        self.assertEqual(
            self.panel.counts,
            {
                "add": 0,
                "get": 1,
                "set": 0,
                "get_or_set": 1,
                "touch": 0,
                "delete": 0,
                "clear": 0,
                "get_many": 0,
                "set_many": 0,
                "delete_many": 0,
                "has_key": 0,
                "incr": 0,
                "decr": 0,
                "incr_version": 0,
                "decr_version": 0,
            },
        )

    def test_get_or_set_does_not_override_existing_value(self):
        cache.cache.set("foo", "bar")
        cached_value = cache.cache.get_or_set("foo", "other")
        self.assertEqual(cached_value, "bar")
        calls = [
            (call["name"], call["args"], call["kwargs"]) for call in self.panel.calls
        ]
        self.assertEqual(
            calls,
            [
                ("set", ("foo", "bar"), {}),
                ("get_or_set", ("foo", "other"), {}),
            ],
        )
        self.assertEqual(
            self.panel.counts,
            {
                "add": 0,
                "get": 0,
                "set": 1,
                "get_or_set": 1,
                "touch": 0,
                "delete": 0,
                "clear": 0,
                "get_many": 0,
                "set_many": 0,
                "delete_many": 0,
                "has_key": 0,
                "incr": 0,
                "decr": 0,
                "incr_version": 0,
                "decr_version": 0,
            },
        )

    def test_get_or_set_none_counts_as_miss(self):
        """
        Using get_or_set to set a None value is counted as a miss even
        though it was a hit on the second try.
        """
        cache.cache.clear()
        self.assertIsNone(cache.cache.get_or_set("foo", None))
        self.assertIsNone(cache.cache.get_or_set("foo", None))
        self.assertEqual(self.panel.misses, 2)
        self.assertEqual(self.panel.hits, 0)

    def test_insert_content(self):
        """
        Test that the panel only inserts content after generate_stats and
        not the process_request.
        """
        cache.cache.get("café")
        response = self.panel.process_request(self.request)
        # ensure the panel does not have content yet.
        self.assertNotIn("café", self.panel.content)
        self.panel.generate_stats(self.request, response)
        self.reload_stats()
        # ensure the panel renders correctly.
        content = self.panel.content
        self.assertIn("café", content)
        self.assertValidHTML(content)
        # ensure traces aren't escaped
        self.assertIn('<span class="djdt-path">', content)

    def test_generate_server_timing(self):
        self.assertEqual(len(self.panel.calls), 0)
        cache.cache.set("foo", "bar")
        cache.cache.get("foo")
        cache.cache.delete("foo")

        self.assertEqual(len(self.panel.calls), 3)

        response = self.panel.process_request(self.request)
        self.panel.generate_stats(self.request, response)
        self.panel.generate_server_timing(self.request, response)

        stats = self.panel.get_stats()

        expected_data = {
            "total_time": {
                "title": "Cache {} Calls".format(stats["total_calls"]),
                "value": stats["total_time"],
            }
        }

        self.assertEqual(self.panel.get_server_timing_stats(), expected_data)

    def test_backend_alias_is_recorded(self):
        cache.cache.get("foo")
        self.assertEqual(self.panel.calls[0]["backend"], "default (LocMemCache)")

    def test_patching_only_applied_once(self):
        """
        Confirm that reapplying and disabling the cache patching only wraps
        the cache methods once
        """
        for _ in range(2):
            self.panel.enable_instrumentation()
            self.panel.disable_instrumentation()
        nested_wraps = 0
        wrapped = cache.cache.get.__wrapped__
        while wrapped is not None:
            try:
                wrapped = wrapped.__wrapped__
                nested_wraps += 1
            except AttributeError:
                break
        self.assertEqual(nested_wraps, 0)
