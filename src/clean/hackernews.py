"""把 Hacker News Algolia 的 hit 转成 items 表的统一记录。"""

from __future__ import annotations

import time
from collections.abc import Mapping
from typing import Any

from .text import html_to_text

REQUIRED_FIELDS = ("objectID", "title", "created_at_i")


def normalize_hackernews_story(
    story: Mapping[str, Any],
    fetched_at: int | None = None,
) -> dict[str, Any]:
    """把一条 HN story 转成可写入 items 表的字典。"""
    missing = [name for name in REQUIRED_FIELDS if story.get(name) is None]
    if missing:
        raise ValueError(f"HN story 缺少必需字段：{', '.join(missing)}")

    if fetched_at is None:
        fetched_at = int(time.time())

    source_id = str(story["objectID"])
    title = html_to_text(story["title"])
    url = story.get("url") or f"https://news.ycombinator.com/item?id={source_id}"
    return {
        "source": "hackernews",
        "source_id": source_id,
        "title": title,
        "url": str(url),
        "description": html_to_text(story.get("story_text")),
        "published_at": int(story["created_at_i"]),
        "fetched_at": int(fetched_at),
        "score": int(story.get("points") or 0),
        "dedupe_key": f"hackernews:{source_id}",
    }
