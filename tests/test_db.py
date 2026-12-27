"""SQLite 存储层单元测试（使用内存数据库，不碰 data/）。"""

import sqlite3
import unittest

from src.clean.github import normalize_github_repo
from src.db import count_items, init_db, upsert_items


class DbTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        init_db(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_upsert_inserts_then_updates_without_duplicate(self):
        record = normalize_github_repo(
            {
                "id": 1481116531,
                "full_name": "wrong-nebula/sculta",
                "html_url": "https://github.com/wrong-nebula/sculta",
                "description": "initial",
                "created_at": "2026-12-02T18:09:07Z",
                "stargazers_count": 37219,
            },
            fetched_at=1800000000,
        )

        self.assertEqual(upsert_items(self.conn, [record]), 1)
        self.assertEqual(count_items(self.conn, "github"), 1)

        updated = dict(record, description="changed", score=40000, fetched_at=1800000100)
        self.assertEqual(upsert_items(self.conn, [updated]), 1)
        self.assertEqual(count_items(self.conn, "github"), 1)

        row = self.conn.execute(
            "SELECT description, score, fetched_at FROM items WHERE source_id = ?",
            ("1481116531",),
        ).fetchone()
        self.assertEqual(tuple(row), ("changed", 40000, 1800000100))

    def test_same_source_id_from_another_source_is_allowed(self):
        base = {
            "source": "github",
            "source_id": "123",
            "title": "a",
            "url": "https://example.com/a",
            "description": "",
            "published_at": 1,
            "fetched_at": 2,
            "score": 3,
            "dedupe_key": "github:123",
        }
        other = dict(base, source="hackernews", dedupe_key="hackernews:123")

        upsert_items(self.conn, [base, other])
        self.assertEqual(count_items(self.conn), 2)
        self.assertEqual(count_items(self.conn, "github"), 1)


if __name__ == "__main__":
    unittest.main()
