"""把 GitHub API 的仓库对象转成 items 表的统一记录。"""

from __future__ import annotations

import time
from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

REQUIRED_FIELDS = ("id", "full_name", "html_url", "created_at", "stargazers_count")


def _iso_to_unix(created_at: str) -> int:
    """把 GitHub 的 ISO 8601 时间字符串转成 UTC Unix 秒。"""
    if not isinstance(created_at, str):
        raise ValueError(f"无法解析 created_at：{created_at!r}")
    try:
        dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"无法解析 created_at：{created_at!r}") from exc

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


def normalize_github_repo(
    repo: Mapping[str, Any],
    fetched_at: int | None = None,
) -> dict[str, Any]:
    """把一条 GitHub repo 转成可写入 items 表的字典。"""
    missing = [name for name in REQUIRED_FIELDS if repo.get(name) is None]
    if missing:
        raise ValueError(f"GitHub repo 缺少必需字段：{', '.join(missing)}")

    if fetched_at is None:
        fetched_at = int(time.time())

    source_id = str(repo["id"])
    description = repo.get("description")
    return {
        "source": "github",
        "source_id": source_id,
        "title": str(repo["full_name"]),
        "url": str(repo["html_url"]),
        "description": "" if description is None else str(description),
        "published_at": _iso_to_unix(repo["created_at"]),
        "fetched_at": int(fetched_at),
        "score": int(repo["stargazers_count"]),
        "dedupe_key": f"github:{source_id}",
    }
