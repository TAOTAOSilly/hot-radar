"""src.fetch.github 的单元测试（不访问真实网络）。"""

import unittest
from datetime import date
from unittest.mock import Mock

from src.fetch.github import (
    API_URL,
    GitHubAPIError,
    build_search_query,
    search_github_page,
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


class BuildSearchQueryTests(unittest.TestCase):
    def test_appends_creation_date_range(self):
        query = build_search_query("mcp", date(2026, 9, 24), date(2026, 12, 24))
        self.assertEqual(query, "mcp created:2026-09-24..2026-12-24")

    def test_rejects_empty_keyword_and_bad_dates(self):
        with self.assertRaises(ValueError):
            build_search_query("   ")
        with self.assertRaises(ValueError):
            build_search_query("mcp", date(2026, 12, 24), date(2026, 12, 24))


class SearchGitHubPageTests(unittest.TestCase):
    def make_session(self, response):
        session = Mock()
        session.get.return_value = response
        return session

    def test_returns_payload_and_sends_expected_request(self):
        payload = {
            "total_count": 1,
            "incomplete_results": False,
            "items": [{"full_name": "a/b"}],
        }
        session = self.make_session(FakeResponse(payload=payload))

        result = search_github_page(
            keyword="mcp",
            page=2,
            per_page=5,
            token="not-a-real-token",
            session=session,
            timeout=20,
        )

        self.assertEqual(result, payload)
        args, kwargs = session.get.call_args
        self.assertEqual(args[0], API_URL)
        self.assertEqual(kwargs["params"]["q"], "mcp created:2026-09-24..2026-12-24")
        self.assertEqual(kwargs["params"]["page"], 2)
        self.assertEqual(kwargs["params"]["per_page"], 5)
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer not-a-real-token")
        self.assertEqual(kwargs["timeout"], 20)

    def test_non_200_raises_readable_error(self):
        session = self.make_session(
            FakeResponse(status_code=403, text="API rate limit exceeded")
        )
        with self.assertRaisesRegex(GitHubAPIError, "403"):
            search_github_page("mcp", session=session)

    def test_invalid_json_and_bad_shape_raise(self):
        session = self.make_session(
            FakeResponse(payload=ValueError("not json"))
        )
        with self.assertRaises(GitHubAPIError):
            search_github_page("mcp", session=session)

        session = self.make_session(FakeResponse(payload={"total_count": 1}))
        with self.assertRaises(GitHubAPIError):
            search_github_page("mcp", session=session)

    def test_pagination_bounds(self):
        with self.assertRaises(ValueError):
            search_github_page("mcp", page=0, session=Mock())
        with self.assertRaises(ValueError):
            search_github_page("mcp", per_page=101, session=Mock())
        with self.assertRaises(ValueError):
            search_github_page("mcp", page=11, per_page=100, session=Mock())


if __name__ == "__main__":
    unittest.main()
