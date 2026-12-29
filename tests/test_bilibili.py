"""B站公开搜索抓取与标准化单元测试（不访问真实网络）。"""

import unittest
from unittest.mock import Mock, patch

import requests

from src.clean.bilibili import normalize_bilibili_video
from src.config import WINDOW_END_TS, WINDOW_START_TS
from src.fetch.bilibili import (
    BilibiliAPIError,
    create_bilibili_session,
    fetch_bilibili_videos,
    search_bilibili_page,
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


SAMPLE_VIDEO = {
    "bvid": "BV17C4P6CE5f",
    "title": '【漫士】<em class="keyword">AI时代</em>，<em class="keyword">数学</em>该何去何从？还能学吗？',
    "description": "<em class=\"keyword\">AI</em> 时代的数学讨论 &amp; 学习",
    "pubdate": 1793626250,
    "play": 610163,
}


class NormalizeBilibiliVideoTests(unittest.TestCase):
    def test_maps_video_to_items_record_and_removes_highlight_without_spaces(self):
        record = normalize_bilibili_video(SAMPLE_VIDEO, fetched_at=1800000000)
        self.assertEqual(record["source"], "bilibili")
        self.assertEqual(record["source_id"], "BV17C4P6CE5f")
        self.assertEqual(
            record["title"], "【漫士】AI时代，数学该何去何从？还能学吗？"
        )
        self.assertEqual(record["url"], "https://www.bilibili.com/video/BV17C4P6CE5f")
        self.assertEqual(record["description"], "AI 时代的数学讨论 & 学习")
        self.assertEqual(record["published_at"], 1793626250)
        self.assertEqual(record["fetched_at"], 1800000000)
        self.assertEqual(record["score"], 610163)
        self.assertEqual(record["dedupe_key"], "bilibili:BV17C4P6CE5f")

    def test_description_fallback_and_validation(self):
        video = dict(SAMPLE_VIDEO)
        video.pop("description")
        video["desc"] = "仅 desc"
        self.assertEqual(normalize_bilibili_video(video)["description"], "仅 desc")
        with self.assertRaises(ValueError):
            normalize_bilibili_video({"bvid": "BV1", "title": "x"})
        with self.assertRaises(ValueError):
            normalize_bilibili_video({"bvid": "BV1", "pubdate": 1})


class BilibiliFetchTests(unittest.TestCase):
    def test_search_sends_time_window_and_video_params(self):
        session = Mock()
        session.get.return_value = FakeResponse(payload={"code": 0, "data": {"result": []}})
        payload = search_bilibili_page("MCP", page=2, session=session, timeout=15)
        self.assertEqual(payload["code"], 0)
        _, kwargs = session.get.call_args
        self.assertEqual(kwargs["params"]["keyword"], "MCP")
        self.assertEqual(kwargs["params"]["search_type"], "video")
        self.assertEqual(kwargs["params"]["order"], "click")
        self.assertEqual(kwargs["params"]["page"], 2)
        self.assertEqual(kwargs["params"]["pubtime_begin_s"], WINDOW_START_TS)
        self.assertEqual(kwargs["params"]["pubtime_end_s"], WINDOW_END_TS)
        self.assertEqual(kwargs["timeout"], 15)

    def test_api_error_code_and_http_error_raise(self):
        session = Mock()
        session.get.return_value = FakeResponse(
            payload={"code": -412, "message": "request was banned"}
        )
        with self.assertRaisesRegex(BilibiliAPIError, "-412"):
            search_bilibili_page("MCP", session=session)
        session.get.return_value = FakeResponse(status_code=502, text="bad gateway")
        with self.assertRaisesRegex(BilibiliAPIError, "502"):
            search_bilibili_page("MCP", session=session)

    def test_invalid_arguments_raise_before_request(self):
        session = Mock()
        with self.assertRaises(ValueError):
            search_bilibili_page("   ", session=session)
        with self.assertRaises(ValueError):
            search_bilibili_page("MCP", page=0, session=session)
        with self.assertRaises(ValueError):
            fetch_bilibili_videos(queries=(), session=session)
        with self.assertRaises(ValueError):
            fetch_bilibili_videos(pages=0, session=session)
        session.get.assert_not_called()

    def test_anonymous_session_gets_cookies(self):
        session = requests.Session()
        session.get = Mock(
            return_value=FakeResponse(
                payload={"code": 0, "data": {"b_3": "b3-value", "b_4": "b4-value"}}
            )
        )
        with patch("src.fetch.bilibili.requests.Session", return_value=session):
            result = create_bilibili_session()
        self.assertIs(result, session)
        self.assertEqual(session.cookies.get("buvid3"), "b3-value")
        self.assertEqual(session.cookies.get("buvid4"), "b4-value")
        session.close()

    def test_anonymous_session_rejects_malformed_payload_and_closes_session(self):
        payloads = (
            [],
            [{"code": 0, "data": {"b_3": "b3-value", "b_4": "b4-value"}}],
            {"code": 0, "data": []},
            {"code": 0, "data": {"b_3": "b3-value"}},
            {"code": -101, "message": "账号未登录"},
        )
        for payload in payloads:
            with self.subTest(payload=payload):
                session = requests.Session()
                session.get = Mock(return_value=FakeResponse(payload=payload))
                session.close = Mock(wraps=session.close)
                with patch(
                    "src.fetch.bilibili.requests.Session", return_value=session
                ):
                    with self.assertRaises(BilibiliAPIError):
                        create_bilibili_session()
                session.close.assert_called_once()

    def test_page_upper_bound_blocks_request_beyond_50(self):
        session = Mock()
        session.get.return_value = FakeResponse(
            payload={"code": 0, "data": {"result": []}}
        )
        search_bilibili_page("MCP", page=50, session=session)
        session.get.assert_called_once()
        with self.assertRaisesRegex(ValueError, "1 到 50"):
            search_bilibili_page("MCP", page=51, session=session)
        self.assertEqual(session.get.call_count, 1)

    def test_fetch_dedupes_by_bvid_and_stops_short_page(self):
        payload = {
            "code": 0,
            "data": {
                "result": [
                    {"bvid": "BV1", "title": "one"},
                    {"bvid": "BV2", "title": "two"},
                    {"bvid": "BV1", "title": "one again"},
                ],
                "numPages": 5,
            },
        }
        with patch(
            "src.fetch.bilibili.search_bilibili_page", return_value=payload
        ) as search:
            videos = fetch_bilibili_videos(
                queries=("a",), pages=3, session=Mock()
            )
        self.assertEqual([v["bvid"] for v in videos], ["BV1", "BV2"])
        self.assertEqual(search.call_count, 1)

    def test_fetch_dedupes_across_queries(self):
        results = [
            {"bvid": f"BV{index}", "title": f"video {index}"}
            for index in range(20)
        ]
        payload = {"code": 0, "data": {"result": results, "numPages": 10}}
        with patch(
            "src.fetch.bilibili.search_bilibili_page", return_value=payload
        ) as search:
            videos = fetch_bilibili_videos(
                queries=("a", "b"), pages=1, session=Mock()
            )
        self.assertEqual(len(videos), 20)
        self.assertEqual(search.call_count, 2)


if __name__ == "__main__":
    unittest.main()
