"""多关键词/多页收集逻辑的离线测试。"""

import unittest
from unittest.mock import Mock, patch

from src.fetch.github import fetch_github_repositories


def page(*repo_ids):
    return {"items": [{"id": repo_id} for repo_id in repo_ids]}


class FetchGitHubRepositoriesTests(unittest.TestCase):
    def test_multiple_terms_pages_and_dedupe(self):
        pages = [
            page(1, 2),
            page(2, 3),
            page(1, 4),
            page(4, 5),
        ]
        with patch(
            "src.fetch.github.search_github_page", side_effect=pages
        ) as search:
            repos = fetch_github_repositories(
                terms=("a", "b"),
                pages=2,
                per_page=2,
                session=Mock(),
            )

        self.assertEqual([repo["id"] for repo in repos], [1, 2, 3, 4, 5])
        self.assertEqual(search.call_count, 4)

    def test_stops_paging_when_a_page_is_short(self):
        with patch(
            "src.fetch.github.search_github_page", return_value=page(1)
        ) as search:
            repos = fetch_github_repositories(
                terms=("a",),
                pages=3,
                per_page=2,
                session=Mock(),
            )

        self.assertEqual([repo["id"] for repo in repos], [1])
        self.assertEqual(search.call_count, 1)

    def test_rejects_bad_arguments_before_network(self):
        with self.assertRaises(ValueError):
            fetch_github_repositories(terms=(), session=Mock())
        with self.assertRaises(ValueError):
            fetch_github_repositories(pages=0, session=Mock())
        with self.assertRaises(ValueError):
            fetch_github_repositories(per_page=101, session=Mock())
        with self.assertRaises(ValueError):
            fetch_github_repositories(pages=11, per_page=100, session=Mock())


if __name__ == "__main__":
    unittest.main()
