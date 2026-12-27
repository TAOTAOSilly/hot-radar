"""hot-radar CLI：W2 的单页 GitHub 抓取 → 标准化 → SQLite upsert 演示。"""

from __future__ import annotations

import time
from pathlib import Path

from .clean.github import normalize_github_repo
from .db import (
    DEFAULT_DB_PATH,
    connect_db,
    count_items,
    init_db,
    upsert_items,
)
from .fetch.github import DEFAULT_KEYWORD, search_github_page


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


def main() -> None:
    summary = ingest_github_page()
    print("API total_count:", summary["api_total_count"])
    print("fetched rows on this page:", summary["fetched"])
    print("upserted rows:", summary["processed"])
    print("github rows in SQLite:", summary["github_rows"])


if __name__ == "__main__":
    main()
