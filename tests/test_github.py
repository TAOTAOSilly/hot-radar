"""src.fetch.github 的单元测试（不访问真实网络）。"""

import os
import unittest
from datetime import date
from unittest.mock import Mock, patch

import requests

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

    def test_strips_keyword_and_uses_default_date_range(self):
        query = build_search_query("  mcp server  ")
        self.assertEqual(query, "mcp server created:2026-09-24..2026-12-24")

    def test_rejects_empty_keyword(self):
        for keyword in ("", "   ", "\t\n"):
            with self.subTest(keyword=keyword):
                with self.assertRaises(ValueError):
                    build_search_query(keyword)

    def test_rejects_date_range_that_is_not_increasing(self):
        for start_date, end_date in (
            (date(2026, 12, 24), date(2026, 12, 24)),
            (date(2026, 12, 25), date(2026, 12, 24)),
        ):
            with self.subTest(start_date=start_date, end_date=end_date):
                with self.assertRaises(ValueError):
                    build_search_query("mcp", start_date, end_date)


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
        self.assertEqual(
            kwargs["params"],
            {
                "q": "mcp created:2026-09-24..2026-12-24",
                "sort": "stars",
                "order": "desc",
                "per_page": 5,
                "page": 2,
            },
        )
        self.assertEqual(
            kwargs["headers"],
            {
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "hot-radar-learning",
                "Authorization": "Bearer not-a-real-token",
            },
        )
        self.assertEqual(kwargs["timeout"], 20)

    def test_uses_default_options_and_anonymous_request_without_token(self):
        payload = {"total_count": 0, "incomplete_results": False, "items": []}
        session = self.make_session(FakeResponse(payload=payload))

        with patch.dict(os.environ, {"GITHUB_TOKEN": ""}):
            result = search_github_page(session=session)

        self.assertIs(result, payload)
        args, kwargs = session.get.call_args
        self.assertEqual(args, (API_URL,))
        self.assertEqual(
            kwargs["params"],
            {
                "q": '"MCP server" in:description '
                "created:2026-09-24..2026-12-24",
                "sort": "stars",
                "order": "desc",
                "per_page": 3,
                "page": 1,
            },
        )
        self.assertEqual(
            kwargs["headers"],
            {
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "hot-radar-learning",
            },
        )
        self.assertEqual(kwargs["timeout"], 30)

    def test_reads_token_from_environment(self):
        session = self.make_session(FakeResponse(payload={"items": []}))

        with patch.dict(os.environ, {"GITHUB_TOKEN": "env-token"}):
            search_github_page("mcp", session=session)

        headers = session.get.call_args.kwargs["headers"]
        self.assertEqual(headers["Authorization"], "Bearer env-token")

    def test_explicit_token_takes_precedence_over_environment(self):
        session = self.make_session(FakeResponse(payload={"items": []}))

        with patch.dict(os.environ, {"GITHUB_TOKEN": "env-token"}):
            search_github_page(
                "mcp", token="explicit-token", session=session
            )

        headers = session.get.call_args.kwargs["headers"]
        self.assertEqual(headers["Authorization"], "Bearer explicit-token")

    def test_uses_requests_get_when_session_is_omitted(self):
        payload = {"items": []}
        with patch("src.fetch.github.requests.get") as get:
            get.return_value = FakeResponse(payload=payload)
            with patch.dict(os.environ, {"GITHUB_TOKEN": ""}):
                result = search_github_page("mcp", timeout=7)

        self.assertIs(result, payload)
        get.assert_called_once()
        self.assertEqual(get.call_args.kwargs["timeout"], 7)

    def test_network_error_is_wrapped_and_keeps_cause(self):
        failure = requests.ConnectionError("network down")
        session = self.make_session(FakeResponse())
        session.get.side_effect = failure

        with self.assertRaisesRegex(GitHubAPIError, "network down") as context:
            search_github_page("mcp", session=session)

        self.assertIs(context.exception.__cause__, failure)

    def test_non_200_raises_readable_error(self):
        session = self.make_session(
            FakeResponse(status_code=403, text="API rate limit exceeded")
        )
        with self.assertRaisesRegex(
            GitHubAPIError, "403.*API rate limit exceeded"
        ):
            search_github_page("mcp", session=session)

    def test_non_200_error_message_is_truncated_and_does_not_parse_json(self):
        response = Mock(status_code=502, text="x" * 600)
        session = self.make_session(response)

        with self.assertRaises(GitHubAPIError) as context:
            search_github_page("mcp", session=session)

        self.assertEqual(
            str(context.exception),
            f"GitHub Search API 返回 502：{'x' * 500}",
        )
        response.json.assert_not_called()

    def test_invalid_json_raises_readable_error(self):
        session = self.make_session(
            FakeResponse(payload=ValueError("not json"))
        )
        with self.assertRaisesRegex(GitHubAPIError, "不是合法 JSON"):
            search_github_page("mcp", session=session)

    def test_bad_payload_shape_raises(self):
        payloads = (
            None,
            [],
            {},
            {"total_count": 1},
            {"items": None},
            {"items": {}},
        )
        for payload in payloads:
            with self.subTest(payload=payload):
                session = self.make_session(FakeResponse(payload=payload))
                with self.assertRaisesRegex(GitHubAPIError, "缺少 items 列表"):
                    search_github_page("mcp", session=session)

    def test_invalid_pagination_and_timeout_are_rejected_before_request(self):
        invalid_options = (
            {"page": 0},
            {"page": -1},
            {"per_page": 0},
            {"per_page": 101},
            {"timeout": 0},
            {"timeout": -1},
            {"page": 11, "per_page": 100},
        )
        for options in invalid_options:
            with self.subTest(options=options):
                session = Mock()
                with self.assertRaises(ValueError):
                    search_github_page("mcp", session=session, **options)
                session.get.assert_not_called()

    def test_accepts_boundary_values_within_search_result_limit(self):
        for page, per_page in ((1, 1), (1, 100), (10, 100), (1000, 1)):
            with self.subTest(page=page, per_page=per_page):
                session = self.make_session(FakeResponse(payload={"items": []}))
                search_github_page(
                    "mcp",
                    page=page,
                    per_page=per_page,
                    session=session,
                )
                session.get.assert_called_once()


if __name__ == "__main__":
    unittest.main()
