"""Hacker News 抓取与标准化单元测试（不访问真实网络）。"""

import unittest
from unittest.mock import Mock, patch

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
        self.assertIn("created_at_i>=", kwargs["params"]["numericFilters"])

    def test_non_200_and_bad_payload_raise(self):
        session = Mock()
        session.get.return_value = FakeResponse(status_code=429, text="rate limit")
        with self.assertRaisesRegex(HackerNewsAPIError, "429"):
            search_hackernews_page("MCP", session=session)
        session.get.return_value = FakeResponse(payload={"not_hits": []})
        with self.assertRaises(HackerNewsAPIError):
            search_hackernews_page("MCP", session=session)

    def test_invalid_args_raise_before_request(self):
        session = Mock()
        with self.assertRaises(ValueError):
            search_hackernews_page("   ", session=session)
        with self.assertRaises(ValueError):
            search_hackernews_page("MCP", page=-1, session=session)
        with self.assertRaises(ValueError):
            fetch_hackernews_stories(queries=(), session=session)
        session.get.assert_not_called()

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

    def test_fetch_stops_when_page_is_short(self):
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
        self.assertEqual([s["objectID"] for s in stories], ["1"])
        self.assertEqual(search.call_count, 1)


if __name__ == "__main__":
    unittest.main()
