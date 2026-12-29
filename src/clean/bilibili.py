"""把 B站搜索接口的视频结果转成 items 表的统一记录。"""

from __future__ import annotations

import time
from collections.abc import Mapping
from typing import Any

from .text import html_to_text

REQUIRED_FIELDS = ("bvid", "title", "pubdate")


def normalize_bilibili_video(
    video: Mapping[str, Any],
    fetched_at: int | None = None,
) -> dict[str, Any]:
    """把一条 B站搜索视频转成可写入 items 表的字典。"""
    missing = [name for name in REQUIRED_FIELDS if video.get(name) is None]
    if missing:
        raise ValueError(f"B站视频缺少必需字段：{', '.join(missing)}")

    if fetched_at is None:
        fetched_at = int(time.time())

    source_id = str(video["bvid"])
    description = video.get("description") or video.get("desc") or ""
    return {
        "source": "bilibili",
        "source_id": source_id,
        "title": html_to_text(video["title"], inline_tags="em"),
        "url": f"https://www.bilibili.com/video/{source_id}",
        "description": html_to_text(description, inline_tags="em"),
        "published_at": int(video["pubdate"]),
        "fetched_at": int(fetched_at),
        "score": int(video.get("play") or 0),
        "dedupe_key": f"bilibili:{source_id}",
    }
