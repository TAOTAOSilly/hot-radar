"""Hacker News 抓取与标准化单元测试（不访问真实网络）。"""

import unittest
from unittest.mock import Mock, patch

import requests

from src.clean.hackernews import html_to_text, normalize_hackernews_story
from src.fetch.hackernews import (
    API_URL,
    HackerNewsAPIError,
    fetch_hackernews_stories,
    search_hackernews_page,
)


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload
        self.text = text

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


SAMPLE_STORY = {
    "objectID": "50707775",
    "title": "Hanare – AI memory with no LLM on the server",
    "url": "https://hanare.ai/",
    "story_text": None,
    "created_at_i": 1796078976,
    "points": 2,
}


class NormalizeHackerNewsStoryTests(unittest.TestCase):
    def test_maps_story_to_items_record(self):
        record = normalize_hackernews_story(SAMPLE_STORY, fetched_at=1800000000)
        self.assertEqual(record["source"], "hackernews")
        self.assertEqual(record["source_id"], "50707775")
        self.assertEqual(record["title"], SAMPLE_STORY["title"])
        self.assertEqual(record["url"], "https://hanare.ai/")
        self.assertEqual(record["description"], "")
        self.assertEqual(record["published_at"], 1796078976)
        self.assertEqual(record["fetched_at"], 1800000000)
        self.assertEqual(record["score"], 2)
        self.assertEqual(record["dedupe_key"], "hackernews:50707775")

    def test_missing_url_falls_back_and_story_text_is_cleaned(self):
        story = dict(
            SAMPLE_STORY,
            url=None,
            story_text="<p>Hello &amp; <b>world</b></p>",
            points=None,
        )
        record = normalize_hackernews_story(story)
        self.assertEqual(record["url"], "https://news.ycombinator.com/item?id=50707775")
        self.assertEqual(record["description"], "Hello & world")
        self.assertEqual(record["score"], 0)

    def test_invalid_story_raises(self):
        with self.assertRaises(ValueError):
            normalize_hackernews_story({"objectID": "1", "title": "x"})
        self.assertEqual(html_to_text(None), "")

    def test_each_required_field_is_checked(self):
        for field in ("objectID", "title", "created_at_i"):
            with self.subTest(field=field):
                story = dict(SAMPLE_STORY)
                del story[field]
                with self.assertRaisesRegex(ValueError, field):
                    normalize_hackernews_story(story)

    def test_cleans_title_html_and_entities_and_converts_source_id(self):
        story = dict(
            SAMPLE_STORY,
            objectID=123,
            title="<b> A &amp;\n B </b>",
            story_text="<p>One&nbsp; two</p>",
        )
        record = normalize_hackernews_story(story, fetched_at=1800000000)
        self.assertEqual(record["source_id"], "123")
        self.assertEqual(record["title"], "A & B")
        self.assertEqual(record["description"], "One two")
        self.assertEqual(record["dedupe_key"], "hackernews:123")

    def test_fetched_at_defaults_to_current_integer_time(self):
        with patch("src.clean.hackernews.time.time", return_value=1800000123.9):
            record = normalize_hackernews_story(SAMPLE_STORY)
        self.assertEqual(record["fetched_at"], 1800000123)

    def test_html_to_text_handles_non_strings(self):
        for value in (None, "", 0, [], {}):
            with self.subTest(value=value):
                self.assertEqual(html_to_text(value), "")


class HackerNewsFetchTests(unittest.TestCase):
    def test_page_request_uses_expected_params(self):
        session = Mock()
        session.get.return_value = FakeResponse(payload={"hits": []})
        payload = search_hackernews_page("MCP", page=1, hits_per_page=20, session=session)
        self.assertEqual(payload, {"hits": []})
        args, kwargs = session.get.call_args
        self.assertEqual(args[0], API_URL)
        self.assertEqual(kwargs["params"]["query"], "MCP")
        self.assertEqual(kwargs["params"]["page"], 1)
        self.assertEqual(kwargs["params"]["hitsPerPage"], 20)
        self.assertEqual(kwargs["params"]["tags"], "story")
        self.assertEqual(
            kwargs["params"]["numericFilters"],
            "created_at_i>=1790208000,created_at_i<1798070400",
        )
        self.assertEqual(kwargs["headers"], {"User-Agent": "hot-radar-learning"})
        self.assertEqual(kwargs["timeout"], 30)

    def test_page_trims_query_and_accepts_custom_window(self):
        session = Mock()
        session.get.return_value = FakeResponse(payload={"hits": []})

        search_hackernews_page(
            "  MCP  ",
            page=0,
            hits_per_page=1,
            start_ts=100,
            end_ts=200,
            timeout=7,
            session=session,
        )

        kwargs = session.get.call_args.kwargs
        self.assertEqual(
            kwargs["params"],
            {
                "query": "MCP",
                "tags": "story",
                "numericFilters": "created_at_i>=100,created_at_i<200",
                "hitsPerPage": 1,
                "page": 0,
            },
        )
        self.assertEqual(kwargs["timeout"], 7)

    def test_page_uses_requests_get_when_session_is_omitted(self):
        with patch("src.fetch.hackernews.requests.get") as get:
            get.return_value = FakeResponse(payload={"hits": []})
            result = search_hackernews_page("MCP")
        self.assertEqual(result, {"hits": []})
        get.assert_called_once()

    def test_network_error_is_wrapped_and_keeps_cause(self):
        failure = requests.ConnectionError("network down")
        session = Mock()
        session.get.side_effect = failure

        with self.assertRaisesRegex(HackerNewsAPIError, "network down") as context:
            search_hackernews_page("MCP", session=session)

        self.assertIs(context.exception.__cause__, failure)

    def test_non_200_raises_readable_error(self):
        session = Mock()
        session.get.return_value = FakeResponse(status_code=429, text="rate limit")
        with self.assertRaisesRegex(HackerNewsAPIError, "429"):
            search_hackernews_page("MCP", session=session)

    def test_non_200_message_is_truncated_and_does_not_parse_json(self):
        response = Mock(status_code=500, text="x" * 600)
        session = Mock()
        session.get.return_value = response

        with self.assertRaises(HackerNewsAPIError) as context:
            search_hackernews_page("MCP", session=session)

        self.assertEqual(
            str(context.exception),
            f"HN Algolia API 返回 500：{'x' * 500}",
        )
        response.json.assert_not_called()

    def test_invalid_json_raises_readable_error(self):
        session = Mock()
        session.get.return_value = FakeResponse(payload=ValueError("not json"))
        with self.assertRaisesRegex(HackerNewsAPIError, "不是合法 JSON"):
            search_hackernews_page("MCP", session=session)

    def test_bad_payload_shapes_raise(self):
        payloads = (None, [], {}, {"not_hits": []}, {"hits": None}, {"hits": {}})
        for payload in payloads:
            with self.subTest(payload=payload):
                session = Mock()
                session.get.return_value = FakeResponse(payload=payload)
                with self.assertRaisesRegex(HackerNewsAPIError, "缺少 hits 列表"):
                    search_hackernews_page("MCP", session=session)

    def test_invalid_page_args_raise_before_request(self):
        session = Mock()
        cases = (
            ("blank query", {"query": "   "}),
            ("negative page", {"query": "MCP", "page": -1}),
            ("zero hits", {"query": "MCP", "hits_per_page": 0}),
            ("too many hits", {"query": "MCP", "hits_per_page": 1001}),
            (
                "empty date window",
                {"query": "MCP", "start_ts": 100, "end_ts": 100},
            ),
            (
                "reversed date window",
                {"query": "MCP", "start_ts": 101, "end_ts": 100},
            ),
            ("non-positive timeout", {"query": "MCP", "timeout": 0}),
            ("negative timeout", {"query": "MCP", "timeout": -1}),
        )
        for label, kwargs in cases:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    search_hackernews_page(session=session, **kwargs)
        session.get.assert_not_called()

    def test_page_enforces_the_1000_result_limit(self):
        for page, hits_per_page in ((0, 1000), (9, 100), (999, 1)):
            with self.subTest(page=page, hits_per_page=hits_per_page):
                session = Mock()
                session.get.return_value = FakeResponse(payload={"hits": []})
                search_hackernews_page(
                    "MCP",
                    page=page,
                    hits_per_page=hits_per_page,
                    session=session,
                )
                session.get.assert_called_once()

        for page, hits_per_page in ((1, 1000), (10, 100), (1000, 1)):
            with self.subTest(page=page, hits_per_page=hits_per_page):
                session = Mock()
                with self.assertRaisesRegex(ValueError, "前 1000 条"):
                    search_hackernews_page(
                        "MCP",
                        page=page,
                        hits_per_page=hits_per_page,
                        session=session,
                    )
                session.get.assert_not_called()

    def test_invalid_batch_args_raise_before_request(self):
        session = Mock()
        cases = (
            ("empty queries", {"queries": ()}),
            ("zero pages", {"queries": ("a",), "pages": 0}),
            ("zero hits", {"queries": ("a",), "hits_per_page": 0}),
            ("too many hits", {"queries": ("a",), "hits_per_page": 1001}),
            (
                "too many results",
                {"queries": ("a",), "pages": 11, "hits_per_page": 100},
            ),
        )
        for label, kwargs in cases:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    fetch_hackernews_stories(session=session, **kwargs)
        session.get.assert_not_called()

    def test_fetch_skips_hits_without_object_id(self):
        payload = {
            "hits": [
                None,
                "not a dict",
                {"title": "missing id"},
                {"objectID": 1, "title": "kept"},
                {"objectID": "1", "title": "duplicate"},
            ]
        }
        with patch(
            "src.fetch.hackernews.search_hackernews_page", return_value=payload
        ), self.assertLogs("src.fetch.hackernews", level="WARNING") as logs:
            stories = fetch_hackernews_stories(
                queries=("a",), hits_per_page=5, session=Mock()
            )
        self.assertEqual(stories, [{"objectID": 1, "title": "kept"}])
        self.assertEqual(len(logs.records), 3)

    def test_fetch_creates_and_closes_its_own_session(self):
        owned_session = Mock()
        owned_session.get.return_value = FakeResponse(
            payload={"hits": [{"objectID": "1"}]}
        )
        with patch(
            "src.fetch.hackernews.requests.Session", return_value=owned_session
        ):
            stories = fetch_hackernews_stories(
                queries=("a",), pages=1, hits_per_page=1
            )

        self.assertEqual(stories, [{"objectID": "1"}])
        owned_session.get.assert_called_once()
        owned_session.close.assert_called_once()

    def test_fetch_closes_owned_session_on_error_and_keeps_injected_one_open(self):
        owned_session = Mock()
        owned_session.get.side_effect = requests.ConnectionError("network down")
        with patch(
            "src.fetch.hackernews.requests.Session", return_value=owned_session
        ):
            with self.assertRaises(HackerNewsAPIError):
                fetch_hackernews_stories(queries=("a",))
        owned_session.close.assert_called_once()

        injected_session = Mock()
        injected_session.get.return_value = FakeResponse(payload={"hits": []})
        stories = fetch_hackernews_stories(
            queries=("a",), session=injected_session
        )
        self.assertEqual(stories, [])
        injected_session.close.assert_not_called()

    def test_fetch_does_not_request_after_a_short_page(self):
        with patch(
            "src.fetch.hackernews.search_hackernews_page",
            return_value={"hits": [{"objectID": "1"}]},
        ) as search:
            stories = fetch_hackernews_stories(
                queries=("a",),
                pages=3,
                hits_per_page=2,
                session=Mock(),
            )
        self.assertEqual(stories, [{"objectID": "1"}])
        search.assert_called_once()

    def test_fetch_dedupes_by_object_id(self):
        pages = [
            {"hits": [{"objectID": "1"}, {"objectID": "2"}]},
            {"hits": [{"objectID": "2"}, {"objectID": "3"}]},
        ]
        with patch(
            "src.fetch.hackernews.search_hackernews_page", side_effect=pages
        ) as search:
            stories = fetch_hackernews_stories(
                queries=("a", "b"),
                pages=1,
                hits_per_page=2,
                session=Mock(),
            )
        self.assertEqual([s["objectID"] for s in stories], ["1", "2", "3"])
        self.assertEqual(search.call_count, 2)

    def test_search_hackernews_page_does_not_close_injected_session(self):
        session = Mock()
        session.get.return_value = FakeResponse(payload={"hits": []})
        search_hackernews_page("MCP", session=session)
        session.close.assert_not_called()


if __name__ == "__main__":
    unittest.main()
