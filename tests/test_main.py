"""main 入库流程与 CLI 的离线集成测试（只使用临时 SQLite 数据库）。"""

import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src import main as main_module
from src.clean.github import normalize_github_repo
from src.db import connect_db, init_db, upsert_items
from src.fetch.bilibili import BilibiliAPIError
from src.fetch.github import GitHubAPIError
from src.fetch.hackernews import HackerNewsAPIError
from src.main import (
    WINDOW_END_TS,
    WINDOW_START_TS,
    ingest_bilibili_backfill,
    ingest_github_backfill,
    ingest_github_page,
    ingest_hackernews_backfill,
)


def make_github_repo(repo_id: int, published_at: int) -> dict[str, object]:
    return {
        "id": repo_id,
        "full_name": f"owner/repo-{repo_id}",
        "html_url": f"https://github.com/owner/repo-{repo_id}",
        "description": f"Description {repo_id}",
        "created_at": datetime.fromtimestamp(
            published_at, timezone.utc
        ).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stargazers_count": repo_id,
    }


def make_hackernews_story(
    object_id: str, published_at: int
) -> dict[str, object]:
    return {
        "objectID": object_id,
        "title": f"Story {object_id}",
        "url": f"https://example.com/{object_id}",
        "story_text": None,
        "created_at_i": published_at,
        "points": 10,
    }


def make_bilibili_video(bvid: str, published_at: int) -> dict[str, object]:
    return {
        "bvid": bvid,
        "title": f"Video {bvid}",
        "description": f"Description {bvid}",
        "pubdate": published_at,
        "play": 123,
    }


class IngestTests(unittest.TestCase):
    def test_hackernews_backfill_filters_half_open_window_and_writes_rows(self):
        stories = [
            make_hackernews_story("before", WINDOW_START_TS - 1),
            make_hackernews_story("in_start", WINDOW_START_TS),
            make_hackernews_story("in_end", WINDOW_END_TS - 1),
            make_hackernews_story("at_end", WINDOW_END_TS),
        ]
        with TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "nested" / "hot_radar.db"
            with (
                patch.object(
                    main_module,
                    "fetch_hackernews_stories",
                    return_value=stories,
                ) as fetch,
                patch.object(
                    main_module.time, "time", return_value=1800000000
                ),
            ):
                summary = ingest_hackernews_backfill(
                    queries=("AI memory", "MCP"),
                    pages=2,
                    hits_per_page=50,
                    db_path=db_path,
                )

            fetch.assert_called_once_with(
                queries=("AI memory", "MCP"),
                pages=2,
                hits_per_page=50,
            )
            self.assertEqual(
                summary,
                {
                    "queries": 2,
                    "raw_unique": 4,
                    "in_window": 2,
                    "out_of_window": 2,
                    "invalid": 0,
                    "upserted": 2,
                    "hackernews_rows": 2,
                },
            )

            conn = connect_db(db_path)
            try:
                rows = conn.execute(
                    "SELECT source, source_id, title, url, description, "
                    "published_at, fetched_at, score, dedupe_key "
                    "FROM items ORDER BY published_at"
                ).fetchall()
            finally:
                conn.close()

            self.assertEqual(
                [row["source_id"] for row in rows],
                ["in_start", "in_end"],
            )
            self.assertEqual([row["source"] for row in rows], ["hackernews"] * 2)
            self.assertEqual(
                [row["published_at"] for row in rows],
                [WINDOW_START_TS, WINDOW_END_TS - 1],
            )
            self.assertEqual([row["fetched_at"] for row in rows], [1800000000] * 2)
            self.assertEqual([row["score"] for row in rows], [10, 10])
            self.assertEqual(
                [row["dedupe_key"] for row in rows],
                ["hackernews:in_start", "hackernews:in_end"],
            )
            self.assertEqual(
                [row["description"] for row in rows],
                ["", ""],
            )
            self.assertEqual(
                rows[0]["url"],
                "https://example.com/in_start",
            )

    def test_hackernews_backfill_is_idempotent_and_preserves_other_sources(self):
        seed = normalize_github_repo(
            make_github_repo(99, WINDOW_START_TS),
            fetched_at=1800000000,
        )
        story = make_hackernews_story("42", WINDOW_START_TS)

        with TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "hot_radar.db"
            conn = connect_db(db_path)
            try:
                init_db(conn)
                upsert_items(conn, [seed])
            finally:
                conn.close()

            with (
                patch.object(
                    main_module,
                    "fetch_hackernews_stories",
                    return_value=[story],
                ),
                patch.object(
                    main_module.time,
                    "time",
                    side_effect=[1800000100, 1800000200],
                ),
            ):
                first = ingest_hackernews_backfill(db_path=db_path)
                second = ingest_hackernews_backfill(db_path=db_path)

            self.assertEqual(first["upserted"], 1)
            self.assertEqual(first["hackernews_rows"], 1)
            self.assertEqual(second["upserted"], 1)
            self.assertEqual(second["hackernews_rows"], 1)

            conn = connect_db(db_path)
            try:
                counts = conn.execute(
                    "SELECT source, COUNT(*) AS row_count "
                    "FROM items GROUP BY source ORDER BY source"
                ).fetchall()
                fetched_at = conn.execute(
                    "SELECT fetched_at FROM items WHERE source = 'hackernews'"
                ).fetchone()[0]
            finally:
                conn.close()

            self.assertEqual(
                [(row["source"], row["row_count"]) for row in counts],
                [("github", 1), ("hackernews", 1)],
            )
            self.assertEqual(fetched_at, 1800000200)

    def test_bilibili_backfill_filters_window_skips_invalid_and_writes_rows(self):
        before = make_bilibili_video("BVbefore", WINDOW_START_TS - 1)
        in_start = make_bilibili_video("BVinStart", WINDOW_START_TS)
        bad = make_bilibili_video("BVbad", WINDOW_START_TS)
        del bad["title"]
        in_end = make_bilibili_video("BVinEnd", WINDOW_END_TS - 1)
        at_end = make_bilibili_video("BVatEnd", WINDOW_END_TS)
        with TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "hot_radar.db"
            with (
                patch.object(
                    main_module,
                    "fetch_bilibili_videos",
                    return_value=[before, in_start, bad, in_end, at_end],
                ) as fetch,
                patch.object(main_module.time, "time", return_value=1800000000),
                self.assertLogs("src.main", level="WARNING") as logs,
            ):
                summary = ingest_bilibili_backfill(
                    queries=("x", "y"), pages=2, db_path=db_path
                )

            fetch.assert_called_once_with(queries=("x", "y"), pages=2)
            self.assertEqual(
                summary,
                {
                    "queries": 2,
                    "raw_unique": 5,
                    "in_window": 2,
                    "out_of_window": 2,
                    "invalid": 1,
                    "upserted": 2,
                    "bilibili_rows": 2,
                },
            )
            self.assertIn("bilibili", logs.output[0])
            self.assertIn("BVbad", logs.output[0])

            conn = connect_db(db_path)
            try:
                rows = conn.execute(
                    "SELECT source_id FROM items ORDER BY source_id"
                ).fetchall()
            finally:
                conn.close()
            self.assertEqual([row[0] for row in rows], ["BVinEnd", "BVinStart"])

    def test_github_backfill_filters_window_and_passes_fetch_options(self):
        repos = [
            make_github_repo(1, WINDOW_START_TS - 1),
            make_github_repo(2, WINDOW_START_TS),
            make_github_repo(3, WINDOW_END_TS - 1),
            make_github_repo(4, WINDOW_END_TS),
        ]
        with TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "hot_radar.db"
            with (
                patch.object(
                    main_module,
                    "fetch_github_repositories",
                    return_value=repos,
                ) as fetch,
                patch.object(
                    main_module.time, "time", return_value=1800000000
                ),
            ):
                summary = ingest_github_backfill(
                    terms=("a", "b"),
                    pages=2,
                    per_page=10,
                    db_path=db_path,
                    token="not-a-real-token",
                )

            fetch.assert_called_once_with(
                terms=("a", "b"),
                pages=2,
                per_page=10,
                token="not-a-real-token",
            )
            self.assertEqual(
                summary,
                {
                    "terms": 2,
                    "raw_unique": 4,
                    "in_window": 2,
                    "out_of_window": 2,
                    "invalid": 0,
                    "upserted": 2,
                    "github_rows": 2,
                },
            )

            conn = connect_db(db_path)
            try:
                rows = conn.execute(
                    "SELECT source_id, published_at, fetched_at "
                    "FROM items ORDER BY published_at"
                ).fetchall()
            finally:
                conn.close()

            self.assertEqual(
                [(row["source_id"], row["published_at"]) for row in rows],
                [("2", WINDOW_START_TS), ("3", WINDOW_END_TS - 1)],
            )
            self.assertEqual([row["fetched_at"] for row in rows], [1800000000] * 2)

    def test_github_backfill_skips_invalid_records_and_keeps_valid_ones(self):
        bad = make_github_repo(100, WINDOW_START_TS)
        del bad["full_name"]
        valid = make_github_repo(101, WINDOW_START_TS)
        outside = make_github_repo(102, WINDOW_END_TS)
        with TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "hot_radar.db"
            with (
                patch.object(
                    main_module,
                    "fetch_github_repositories",
                    return_value=[bad, valid, outside],
                ),
                patch.object(main_module.time, "time", return_value=1800000000),
                self.assertLogs("src.main", level="WARNING") as logs,
            ):
                summary = ingest_github_backfill(
                    terms=("a",), pages=1, per_page=10, db_path=db_path
                )

            self.assertEqual(summary["raw_unique"], 3)
            self.assertEqual(summary["in_window"], 1)
            self.assertEqual(summary["out_of_window"], 1)
            self.assertEqual(summary["invalid"], 1)
            self.assertEqual(summary["upserted"], 1)
            self.assertEqual(summary["github_rows"], 1)
            self.assertIn("github", logs.output[0])
            self.assertIn("100", logs.output[0])

            conn = connect_db(db_path)
            try:
                rows = conn.execute("SELECT source_id FROM items").fetchall()
            finally:
                conn.close()
            self.assertEqual([row[0] for row in rows], ["101"])

    def test_hackernews_backfill_skips_invalid_records_and_keeps_valid_ones(self):
        bad = make_hackernews_story("bad", WINDOW_START_TS)
        del bad["title"]
        valid = make_hackernews_story("good", WINDOW_START_TS)
        outside = make_hackernews_story("late", WINDOW_END_TS)
        with TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "hot_radar.db"
            with (
                patch.object(
                    main_module,
                    "fetch_hackernews_stories",
                    return_value=[bad, valid, outside],
                ),
                patch.object(main_module.time, "time", return_value=1800000000),
                self.assertLogs("src.main", level="WARNING") as logs,
            ):
                summary = ingest_hackernews_backfill(
                    queries=("a",), pages=1, hits_per_page=10, db_path=db_path
                )

            self.assertEqual(summary["raw_unique"], 3)
            self.assertEqual(summary["in_window"], 1)
            self.assertEqual(summary["out_of_window"], 1)
            self.assertEqual(summary["invalid"], 1)
            self.assertEqual(summary["upserted"], 1)
            self.assertEqual(summary["hackernews_rows"], 1)
            self.assertIn("hackernews", logs.output[0])
            self.assertIn("bad", logs.output[0])

            conn = connect_db(db_path)
            try:
                rows = conn.execute("SELECT source_id FROM items").fetchall()
            finally:
                conn.close()
            self.assertEqual([row[0] for row in rows], ["good"])

    def test_github_page_applies_window_and_skips_invalid_records(self):
        good = make_github_repo(11, WINDOW_START_TS)
        bad = make_github_repo(12, WINDOW_START_TS)
        del bad["full_name"]
        outside = make_github_repo(13, WINDOW_END_TS)
        payload = {
            "total_count": 99,
            "incomplete_results": False,
            "items": [good, bad, outside],
        }
        with TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "hot_radar.db"
            with (
                patch.object(
                    main_module, "search_github_page", return_value=payload
                ),
                patch.object(main_module.time, "time", return_value=1800000000),
                self.assertLogs("src.main", level="WARNING"),
            ):
                summary = ingest_github_page(db_path=db_path)

            self.assertEqual(
                summary,
                {
                    "api_total_count": 99,
                    "fetched": 3,
                    "in_window": 1,
                    "out_of_window": 1,
                    "invalid": 1,
                    "processed": 1,
                    "github_rows": 1,
                },
            )

    def test_github_page_ingestion_writes_records_and_returns_summary(self):
        repo = make_github_repo(7, WINDOW_START_TS)
        payload = {
            "total_count": 123,
            "incomplete_results": False,
            "items": [repo],
        }
        with TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "hot_radar.db"
            with (
                patch.object(
                    main_module,
                    "search_github_page",
                    return_value=payload,
                ) as search,
                patch.object(
                    main_module.time, "time", return_value=1800000000
                ),
            ):
                summary = ingest_github_page(
                    keyword="mcp",
                    page=2,
                    per_page=4,
                    db_path=db_path,
                )

            search.assert_called_once_with(
                keyword="mcp", page=2, per_page=4
            )
            self.assertEqual(
                summary,
                {
                    "api_total_count": 123,
                    "fetched": 1,
                    "in_window": 1,
                    "out_of_window": 0,
                    "invalid": 0,
                    "processed": 1,
                    "github_rows": 1,
                },
            )

            conn = connect_db(db_path)
            try:
                row = conn.execute(
                    "SELECT source, source_id, title, fetched_at FROM items"
                ).fetchone()
            finally:
                conn.close()

            self.assertEqual(row["source"], "github")
            self.assertEqual(row["source_id"], "7")
            self.assertEqual(row["title"], "owner/repo-7")
            self.assertEqual(row["fetched_at"], 1800000000)


class CliTests(unittest.TestCase):
    def test_hackernews_source_passes_options_and_prints_summary(self):
        summary = {
            "queries": 5,
            "raw_unique": 30,
            "in_window": 25,
            "out_of_window": 5,
            "invalid": 0,
            "upserted": 25,
            "hackernews_rows": 25,
        }
        output = StringIO()
        with (
            patch.object(
                main_module,
                "ingest_hackernews_backfill",
                return_value=summary,
            ) as ingest,
            patch.object(main_module.logging, "basicConfig") as basic_config,
            redirect_stdout(output),
        ):
            main_module.main(
                [
                    "--source",
                    "hackernews",
                    "--pages",
                    "2",
                    "--per-page",
                    "50",
                ]
            )

        ingest.assert_called_once_with(pages=2, hits_per_page=50)
        basic_config.assert_called_once()
        self.assertEqual(
            output.getvalue().splitlines(),
            [f"{key}: {value}" for key, value in summary.items()],
        )

    def test_github_is_the_default_source(self):
        summary = {
            "terms": 6,
            "raw_unique": 531,
            "in_window": 531,
            "out_of_window": 0,
            "invalid": 0,
            "upserted": 531,
            "github_rows": 531,
        }
        output = StringIO()
        with (
            patch.object(
                main_module,
                "ingest_github_backfill",
                return_value=summary,
            ) as ingest,
            patch.object(main_module.logging, "basicConfig"),
            redirect_stdout(output),
        ):
            main_module.main([])

        ingest.assert_called_once_with(pages=1, per_page=100)
        self.assertEqual(
            output.getvalue().splitlines(),
            [f"{key}: {value}" for key, value in summary.items()],
        )

    def test_bilibili_source_passes_pages_and_prints_summary(self):
        summary = {
            "queries": 10,
            "raw_unique": 100,
            "in_window": 95,
            "out_of_window": 4,
            "invalid": 1,
            "upserted": 95,
            "bilibili_rows": 95,
        }
        output = StringIO()
        with (
            patch.object(
                main_module,
                "ingest_bilibili_backfill",
                return_value=summary,
            ) as ingest,
            patch.object(main_module.logging, "basicConfig"),
            redirect_stdout(output),
        ):
            main_module.main(["--source", "bilibili", "--pages", "2"])

        ingest.assert_called_once_with(pages=2)
        self.assertEqual(
            output.getvalue().splitlines(),
            [f"{key}: {value}" for key, value in summary.items()],
        )

    def test_invalid_paging_options_are_rejected_before_ingestion(self):
        cases = (
            (
                "bilibili pages over limit",
                ["--source", "bilibili", "--pages", "51"],
                "ingest_bilibili_backfill",
                "--pages 必须在 1 到 50 之间",
            ),
            (
                "bilibili per-page unsupported",
                ["--source", "bilibili", "--per-page", "5"],
                "ingest_bilibili_backfill",
                "--per-page 不适用于 B站",
            ),
            (
                "github per-page over limit",
                ["--source", "github", "--per-page", "101"],
                "ingest_github_backfill",
                "--per-page 必须在 1 到 100 之间",
            ),
            (
                "github pages below one",
                ["--source", "github", "--pages", "0"],
                "ingest_github_backfill",
                "--pages 必须 >= 1",
            ),
            (
                "github total results over 1000",
                ["--source", "github", "--pages", "11"],
                "ingest_github_backfill",
                "不能超过 1000",
            ),
            (
                "hackernews per-page over limit",
                ["--source", "hackernews", "--per-page", "1001"],
                "ingest_hackernews_backfill",
                "--per-page 必须在 1 到 1000 之间",
            ),
            (
                "hackernews total results over 1000",
                ["--source", "hackernews", "--pages", "11"],
                "ingest_hackernews_backfill",
                "不能超过 1000",
            ),
        )
        for label, args, target, message in cases:
            with self.subTest(case=label):
                stderr = StringIO()
                with (
                    patch.object(main_module, target) as ingest,
                    patch.object(main_module.logging, "basicConfig") as basic_config,
                    redirect_stderr(stderr),
                ):
                    with self.assertRaises(SystemExit) as context:
                        main_module.main(args)

                self.assertEqual(context.exception.code, 2)
                self.assertIn(message, stderr.getvalue())
                ingest.assert_not_called()
                basic_config.assert_not_called()

    def test_api_errors_become_readable_system_exit(self):
        cases = (
            (
                "bilibili",
                ["--source", "bilibili"],
                "ingest_bilibili_backfill",
                BilibiliAPIError("boom"),
                "B站请求失败：boom",
            ),
            (
                "hackernews",
                ["--source", "hackernews"],
                "ingest_hackernews_backfill",
                HackerNewsAPIError("boom"),
                "Hacker News 请求失败：boom",
            ),
            (
                "github",
                [],
                "ingest_github_backfill",
                GitHubAPIError("boom"),
                "GitHub 请求失败：boom",
            ),
        )
        for label, args, target, error, message in cases:
            with self.subTest(source=label):
                with (
                    patch.object(main_module, target, side_effect=error),
                    patch.object(main_module.logging, "basicConfig"),
                ):
                    with self.assertRaises(SystemExit) as context:
                        main_module.main(args)

                self.assertEqual(str(context.exception), message)
                self.assertIs(context.exception.__cause__, error)

    def test_value_errors_become_readable_system_exit(self):
        cases = (
            (
                "bilibili",
                ["--source", "bilibili"],
                "ingest_bilibili_backfill",
                "B站参数错误：boom",
            ),
            (
                "hackernews",
                ["--source", "hackernews"],
                "ingest_hackernews_backfill",
                "Hacker News 参数错误：boom",
            ),
            (
                "github",
                ["--source", "github"],
                "ingest_github_backfill",
                "GitHub 参数错误：boom",
            ),
        )
        for label, args, target, message in cases:
            with self.subTest(source=label):
                error = ValueError("boom")
                with (
                    patch.object(main_module, target, side_effect=error),
                    patch.object(main_module.logging, "basicConfig"),
                ):
                    with self.assertRaises(SystemExit) as context:
                        main_module.main(args)

                self.assertEqual(str(context.exception), message)
                self.assertIs(context.exception.__cause__, error)


if __name__ == "__main__":
    unittest.main()
