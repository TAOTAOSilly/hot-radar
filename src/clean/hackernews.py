"""把 Hacker News Algolia 的 hit 转成 items 表的统一记录。"""

from __future__ import annotations

import re
import time
from collections.abc import Mapping
from html import unescape
from typing import Any

REQUIRED_FIELDS = ("objectID", "title", "created_at_i")

_TAG_RE = re.compile(r"<[^>]+>")
_WHITESPACE_RE = re.compile(r"\s+")


def html_to_text(fragment: Any) -> str:
    """去掉 Algolia 返回的 HTML 标签，再压缩空白。"""
    if not isinstance(fragment, str) or not fragment:
        return ""
    text = unescape(_TAG_RE.sub(" ", fragment))
    return _WHITESPACE_RE.sub(" ", text).strip()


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
