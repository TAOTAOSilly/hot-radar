"""hot-radar CLI：W2 的 GitHub 抓取 → 标准化 → SQLite upsert。"""

from __future__ import annotations

import argparse
import logging
import time
from datetime import date, datetime, timezone
from pathlib import Path

from .clean.github import normalize_github_repo
from .db import (
    DEFAULT_DB_PATH,
    connect_db,
    count_items,
    init_db,
    upsert_items,
)
from .fetch.github import (
    DEFAULT_END_DATE,
    DEFAULT_KEYWORD,
    DEFAULT_SEARCH_TERMS,
    DEFAULT_START_DATE,
    GitHubAPIError,
    fetch_github_repositories,
    search_github_page,
)


def _utc_midnight(day: date) -> int:
    return int(datetime(day.year, day.month, day.day, tzinfo=timezone.utc).timestamp())


WINDOW_START_TS = _utc_midnight(DEFAULT_START_DATE)
WINDOW_END_TS = _utc_midnight(DEFAULT_END_DATE)


def ingest_github_page(
    keyword: str = DEFAULT_KEYWORD,
    page: int = 1,
    per_page: int = 3,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, int]:
    """抓取一页 GitHub 搜索结果，标准化后 upsert 进 SQLite。"""
    payload = search_github_page(keyword=keyword, page=page, per_page=per_page)
    fetched_at = int(time.time())
    records = [
        normalize_github_repo(repo, fetched_at=fetched_at)
        for repo in payload["items"]
    ]

    conn = connect_db(db_path)
    try:
        init_db(conn)
        processed = upsert_items(conn, records)
        github_rows = count_items(conn, "github")
    finally:
        conn.close()

    return {
        "api_total_count": int(payload.get("total_count") or 0),
        "fetched": len(records),
        "processed": processed,
        "github_rows": github_rows,
    }


def ingest_github_backfill(
    terms: tuple[str, ...] = DEFAULT_SEARCH_TERMS,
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
    records: list[dict[str, object]] = []
    outside_window = 0
    for repo in repos:
        record = normalize_github_repo(repo, fetched_at=fetched_at)
        if WINDOW_START_TS <= record["published_at"] < WINDOW_END_TS:
            records.append(record)
        else:
            outside_window += 1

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
        "upserted": processed,
        "github_rows": github_rows,
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="hot-radar W2 GitHub 数据回填")
    parser.add_argument("--pages", type=int, default=1, help="每个关键词抓几页（默认 1）")
    parser.add_argument("--per-page", type=int, default=100, help="每页条数（默认 100）")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        summary = ingest_github_backfill(pages=args.pages, per_page=args.per_page)
    except GitHubAPIError as exc:
        raise SystemExit(f"GitHub 请求失败：{exc}") from exc

    for key in ("terms", "raw_unique", "in_window", "out_of_window", "upserted", "github_rows"):
        print(f"{key}: {summary[key]}")


if __name__ == "__main__":
    main()
