"""hot-radar CLI：多来源抓取 → 标准化 → SQLite upsert。"""

from __future__ import annotations

import argparse
import logging
import time
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

from .clean.bilibili import normalize_bilibili_video
from .clean.github import normalize_github_repo
from .clean.hackernews import normalize_hackernews_story
from .config import (
    BILIBILI_SEARCH_QUERIES,
    GITHUB_DEFAULT_KEYWORD,
    GITHUB_SEARCH_TERMS,
    HACKERNEWS_SEARCH_QUERIES,
    WINDOW_END_TS,
    WINDOW_START_TS,
    is_in_window,
)
from .db import (
    DEFAULT_DB_PATH,
    connect_db,
    count_items,
    init_db,
    upsert_items,
)
from .fetch.bilibili import (
    BilibiliAPIError,
    MAX_PAGES as BILIBILI_MAX_PAGES,
    fetch_bilibili_videos,
)
from .fetch.github import (
    GitHubAPIError,
    fetch_github_repositories,
    search_github_page,
)
from .fetch.hackernews import (
    HackerNewsAPIError,
    fetch_hackernews_stories,
)

logger = logging.getLogger(__name__)


def _prepare_records(
    items: Sequence[Mapping[str, Any]],
    normalizer: Callable[..., dict[str, Any]],
    source: str,
    fetched_at: int,
) -> tuple[list[dict[str, Any]], int, int]:
    """逐条标准化并过滤时间窗；坏记录只记警告，不中断整批。"""
    records: list[dict[str, Any]] = []
    outside_window = 0
    invalid = 0
    for item in items:
        raw_id = None
        if isinstance(item, Mapping):
            for key in ("id", "objectID", "bvid"):
                if item.get(key) is not None:
                    raw_id = item[key]
                    break
        try:
            record = normalizer(item, fetched_at=fetched_at)
        except (TypeError, ValueError) as exc:
            invalid += 1
            logger.warning(
                "跳过无效的 %s 记录 source_id=%r：%s", source, raw_id, exc
            )
            continue
        if not is_in_window(record["published_at"]):
            outside_window += 1
            continue
        records.append(record)
    return records, outside_window, invalid


def ingest_github_page(
    keyword: str = GITHUB_DEFAULT_KEYWORD,
    page: int = 1,
    per_page: int = 3,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, int]:
    """抓取一页 GitHub 搜索结果，标准化后 upsert 进 SQLite。"""
    payload = search_github_page(keyword=keyword, page=page, per_page=per_page)
    fetched_at = int(time.time())
    items = payload["items"]
    records, outside_window, invalid = _prepare_records(
        items, normalize_github_repo, "github", fetched_at
    )

    conn = connect_db(db_path)
    try:
        init_db(conn)
        processed = upsert_items(conn, records)
        github_rows = count_items(conn, "github")
    finally:
        conn.close()

    return {
        "api_total_count": int(payload.get("total_count") or 0),
        "fetched": len(items),
        "in_window": len(records),
        "out_of_window": outside_window,
        "invalid": invalid,
        "processed": processed,
        "github_rows": github_rows,
    }


def ingest_github_backfill(
    terms: tuple[str, ...] = GITHUB_SEARCH_TERMS,
    pages: int = 1,
    per_page: int = 100,
    db_path: str | Path = DEFAULT_DB_PATH,
    token: str | None = None,
) -> dict[str, int]:
    """按多个关键词回填 GitHub 数据：抓取、过滤时间窗、标准化并 upsert。"""
    repos = fetch_github_repositories(
        terms=terms,
        pages=pages,
        per_page=per_page,
        token=token,
    )
    fetched_at = int(time.time())
    records, outside_window, invalid = _prepare_records(
        repos, normalize_github_repo, "github", fetched_at
    )

    conn = connect_db(db_path)
    try:
        init_db(conn)
        processed = upsert_items(conn, records)
        github_rows = count_items(conn, "github")
    finally:
        conn.close()

    return {
        "terms": len(terms),
        "raw_unique": len(repos),
        "in_window": len(records),
        "out_of_window": outside_window,
        "invalid": invalid,
        "upserted": processed,
        "github_rows": github_rows,
    }


def ingest_hackernews_backfill(
    queries: tuple[str, ...] = HACKERNEWS_SEARCH_QUERIES,
    pages: int = 1,
    hits_per_page: int = 100,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, int]:
    """按多个关键词回填 Hacker News 数据：抓取、过滤时间窗、标准化并 upsert。"""
    stories = fetch_hackernews_stories(
        queries=queries,
        pages=pages,
        hits_per_page=hits_per_page,
    )
    fetched_at = int(time.time())
    records, outside_window, invalid = _prepare_records(
        stories, normalize_hackernews_story, "hackernews", fetched_at
    )

    conn = connect_db(db_path)
    try:
        init_db(conn)
        processed = upsert_items(conn, records)
        hackernews_rows = count_items(conn, "hackernews")
    finally:
        conn.close()

    return {
        "queries": len(queries),
        "raw_unique": len(stories),
        "in_window": len(records),
        "out_of_window": outside_window,
        "invalid": invalid,
        "upserted": processed,
        "hackernews_rows": hackernews_rows,
    }


def ingest_bilibili_backfill(
    queries: tuple[str, ...] = BILIBILI_SEARCH_QUERIES,
    pages: int = 1,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, int]:
    """按多个关键词回填 B站视频：抓取、过滤时间窗、标准化并 upsert。"""
    videos = fetch_bilibili_videos(queries=queries, pages=pages)
    fetched_at = int(time.time())
    records, outside_window, invalid = _prepare_records(
        videos, normalize_bilibili_video, "bilibili", fetched_at
    )

    conn = connect_db(db_path)
    try:
        init_db(conn)
        processed = upsert_items(conn, records)
        bilibili_rows = count_items(conn, "bilibili")
    finally:
        conn.close()

    return {
        "queries": len(queries),
        "raw_unique": len(videos),
        "in_window": len(records),
        "out_of_window": outside_window,
        "invalid": invalid,
        "upserted": processed,
        "bilibili_rows": bilibili_rows,
    }


def _validate_cli_args(
    parser: argparse.ArgumentParser,
    args: argparse.Namespace,
) -> None:
    """在发起网络请求前校验分页参数，并给出可读的 CLI 报错。"""
    if args.source == "bilibili":
        if args.per_page is not None:
            parser.error(
                "--per-page 不适用于 B站；B站搜索每页约 20 条，不能自定义"
            )
        if not 1 <= args.pages <= BILIBILI_MAX_PAGES:
            parser.error(
                f"--pages 必须在 1 到 {BILIBILI_MAX_PAGES} 之间（B站）"
            )
        return

    if args.per_page is None:
        args.per_page = 100
    if args.source == "github":
        if not 1 <= args.per_page <= 100:
            parser.error("--per-page 必须在 1 到 100 之间（GitHub）")
    else:
        if not 1 <= args.per_page <= 1000:
            parser.error("--per-page 必须在 1 到 1000 之间（Hacker News）")
    if args.pages < 1:
        parser.error("--pages 必须 >= 1")
    if args.pages * args.per_page > 1000:
        parser.error(
            "--pages × --per-page 不能超过 1000（GitHub/Hacker News 接口上限）"
        )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="hot-radar 多来源数据回填")
    parser.add_argument(
        "--source",
        choices=("github", "hackernews", "bilibili"),
        default="github",
        help="要回填的来源（默认 github）",
    )
    parser.add_argument(
        "--pages",
        type=int,
        default=1,
        help=(
            f"每个关键词抓几页（默认 1；B站 1–{BILIBILI_MAX_PAGES}，"
            "GitHub/HN 还要求 --pages × --per-page ≤ 1000）"
        ),
    )
    parser.add_argument(
        "--per-page",
        type=int,
        default=None,
        help=(
            "每页条数：GitHub/HN 默认 100（GitHub 上限 100，HN 上限 1000）；"
            "B站每页约 20 条，不支持该参数"
        ),
    )
    args = parser.parse_args(argv)
    _validate_cli_args(parser, args)

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if args.source == "bilibili":
        try:
            summary = ingest_bilibili_backfill(pages=args.pages)
        except BilibiliAPIError as exc:
            raise SystemExit(f"B站请求失败：{exc}") from exc
        except ValueError as exc:
            raise SystemExit(f"B站参数错误：{exc}") from exc
        keys = (
            "queries",
            "raw_unique",
            "in_window",
            "out_of_window",
            "invalid",
            "upserted",
            "bilibili_rows",
        )
    elif args.source == "hackernews":
        try:
            summary = ingest_hackernews_backfill(
                pages=args.pages,
                hits_per_page=args.per_page,
            )
        except HackerNewsAPIError as exc:
            raise SystemExit(f"Hacker News 请求失败：{exc}") from exc
        except ValueError as exc:
            raise SystemExit(f"Hacker News 参数错误：{exc}") from exc
        keys = (
            "queries",
            "raw_unique",
            "in_window",
            "out_of_window",
            "invalid",
            "upserted",
            "hackernews_rows",
        )
    else:
        try:
            summary = ingest_github_backfill(pages=args.pages, per_page=args.per_page)
        except GitHubAPIError as exc:
            raise SystemExit(f"GitHub 请求失败：{exc}") from exc
        except ValueError as exc:
            raise SystemExit(f"GitHub 参数错误：{exc}") from exc
        keys = (
            "terms",
            "raw_unique",
            "in_window",
            "out_of_window",
            "invalid",
            "upserted",
            "github_rows",
        )

    for key in keys:
        print(f"{key}: {summary[key]}")


if __name__ == "__main__":
    main()
