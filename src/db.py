"""SQLite 存储层：打开数据库、建表和写入 items。"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "hot_radar.db"

CREATE_ITEMS_SQL = """
CREATE TABLE IF NOT EXISTS items (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    source        TEXT    NOT NULL,
    source_id     TEXT    NOT NULL,
    title         TEXT    NOT NULL,
    url           TEXT    NOT NULL,
    description   TEXT    NOT NULL DEFAULT '',
    published_at  INTEGER NOT NULL,
    fetched_at    INTEGER NOT NULL,
    score         INTEGER NOT NULL DEFAULT 0,
    dedupe_key    TEXT    NOT NULL,
    UNIQUE (source, source_id)
)
"""

UPSERT_ITEM_SQL = """
INSERT INTO items
    (source, source_id, title, url, description,
     published_at, fetched_at, score, dedupe_key)
VALUES
    (:source, :source_id, :title, :url, :description,
     :published_at, :fetched_at, :score, :dedupe_key)
ON CONFLICT(source, source_id) DO UPDATE SET
    title = excluded.title,
    url = excluded.url,
    description = excluded.description,
    published_at = excluded.published_at,
    fetched_at = excluded.fetched_at,
    score = excluded.score,
    dedupe_key = excluded.dedupe_key
"""


def connect_db(db_path: str | Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """打开 SQLite 连接；父目录不存在时先创建。"""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """创建 items 表（已存在则跳过）。"""
    conn.execute(CREATE_ITEMS_SQL)
    conn.commit()


def upsert_items(
    conn: sqlite3.Connection,
    records: Iterable[Mapping[str, Any]],
) -> int:
    """批量插入或更新 items，返回处理的记录数。"""
    rows = list(records)
    if not rows:
        return 0
    conn.executemany(UPSERT_ITEM_SQL, rows)
    conn.commit()
    return len(rows)


def count_items(conn: sqlite3.Connection, source: str | None = None) -> int:
    """返回 items 的行数；给了 source 就只数该来源。"""
    if source is None:
        row = conn.execute("SELECT COUNT(*) FROM items").fetchone()
    else:
        row = conn.execute(
            "SELECT COUNT(*) FROM items WHERE source = ?",
            (source,),
        ).fetchone()
    return int(row[0])
