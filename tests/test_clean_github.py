"""GitHub repo → items 记录的单元测试。"""

import unittest

from src.clean.github import normalize_github_repo


SAMPLE_REPO = {
    "id": 1481116531,
    "full_name": "wrong-nebula/sculta",
    "html_url": "https://github.com/wrong-nebula/sculta",
    "description": "A pure-Rust 3D modeling engine for AI agents",
    "created_at": "2026-12-02T18:09:07Z",
    "stargazers_count": 37219,
}


class NormalizeGithubRepoTests(unittest.TestCase):
    def test_maps_repo_to_item_fields(self):
        record = normalize_github_repo(SAMPLE_REPO, fetched_at=1800000000)
        self.assertEqual(
            record,
            {
                "source": "github",
                "source_id": "1481116531",
                "title": "wrong-nebula/sculta",
                "url": "https://github.com/wrong-nebula/sculta",
                "description": "A pure-Rust 3D modeling engine for AI agents",
                "published_at": 1796234947,
                "fetched_at": 1800000000,
                "score": 37219,
                "dedupe_key": "github:1481116531",
            },
        )

    def test_none_description_becomes_empty_string(self):
        record = normalize_github_repo(dict(SAMPLE_REPO, description=None))
        self.assertEqual(record["description"], "")

    def test_missing_required_field_or_bad_date_raises(self):
        without_name = dict(SAMPLE_REPO)
        del without_name["full_name"]
        with self.assertRaises(ValueError):
            normalize_github_repo(without_name)
        with self.assertRaises(ValueError):
            normalize_github_repo(dict(SAMPLE_REPO, created_at="not-a-date"))


if __name__ == "__main__":
    unittest.main()
