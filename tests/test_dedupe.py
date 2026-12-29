"""W3 同源去重 v1 验收：来源内按稳定 ID 去重，来源之间互不影响。"""

import sqlite3
import unittest

from src.clean.bilibili import normalize_bilibili_video
from src.clean.github import normalize_github_repo
from src.clean.hackernews import normalize_hackernews_story
from src.db import count_items, init_db, upsert_items


class SameSourceDedupeTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        init_db(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_three_sources_upsert_twice_without_growing(self):
        github = {
            "id": 1001,
            "full_name": "owner/repo",
            "html_url": "https://github.com/owner/repo",
            "description": "initial",
            "created_at": "2026-11-01T00:00:00Z",
            "stargazers_count": 10,
        }
        hackernews = {
            "objectID": "2002",
            "title": "Story",
            "url": "https://example.com/story",
            "story_text": "initial",
            "created_at_i": 1793491200,
            "points": 20,
        }
        bilibili = {
            "bvid": "BV1test",
            "title": "Video",
            "description": "initial",
            "pubdate": 1793491200,
            "play": 30,
        }
        first = [
            normalize_github_repo(github, fetched_at=1800000000),
            normalize_hackernews_story(hackernews, fetched_at=1800000000),
            normalize_bilibili_video(bilibili, fetched_at=1800000000),
        ]
        self.assertEqual(upsert_items(self.conn, first), 3)
        self.assertEqual(count_items(self.conn), 3)
        self.assertEqual(
            {record["dedupe_key"] for record in first},
            {"github:1001", "hackernews:2002", "bilibili:BV1test"},
        )

        updated = [
            normalize_github_repo(dict(github, stargazers_count=11), fetched_at=1800000100),
            normalize_hackernews_story(dict(hackernews, points=21), fetched_at=1800000100),
            normalize_bilibili_video(dict(bilibili, play=31), fetched_at=1800000100),
        ]
        self.assertEqual(upsert_items(self.conn, updated), 3)
        self.assertEqual(count_items(self.conn), 3)
        self.assertEqual(
            self.conn.execute(
                "SELECT source, score, fetched_at FROM items ORDER BY source"
            ).fetchall(),
            [
                ("bilibili", 31, 1800000100),
                ("github", 11, 1800000100),
                ("hackernews", 21, 1800000100),
            ],
        )

    def test_duplicate_same_key_in_one_batch_collapses_to_one_row(self):
        base = {
            "source": "github",
            "source_id": "123",
            "title": "old",
            "url": "https://example.com/a",
            "description": "",
            "published_at": 1,
            "fetched_at": 2,
            "score": 3,
            "dedupe_key": "github:123",
        }
        updated = dict(base, title="new", score=4, fetched_at=5)
        self.assertEqual(upsert_items(self.conn, [base, updated]), 2)
        self.assertEqual(count_items(self.conn), 1)
        self.assertEqual(
            tuple(
                self.conn.execute(
                    "SELECT title, score, fetched_at FROM items"
                ).fetchone()
            ),
            ("new", 4, 5),
        )


if __name__ == "__main__":
    unittest.main()
