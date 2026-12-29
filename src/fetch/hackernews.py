"""Hacker News 抓取层：使用公开的 Algolia Search API。"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import requests

API_URL = "https://hn.algolia.com/api/v1/search"
WINDOW_START_TS = int(datetime(2026, 9, 24, tzinfo=timezone.utc).timestamp())
WINDOW_END_TS = int(datetime(2026, 12, 24, tzinfo=timezone.utc).timestamp())
DEFAULT_QUERIES = ("AI memory", "MCP", "RAG", "local LLM", "coding agent")
DEFAULT_HITS_PER_PAGE = 100

logger = logging.getLogger(__name__)


class HackerNewsAPIError(RuntimeError):
    """Hacker News Algolia API 返回了不可用响应。"""


def search_hackernews_page(
    query: str,
    page: int = 0,
    hits_per_page: int = DEFAULT_HITS_PER_PAGE,
    *,
    start_ts: int = WINDOW_START_TS,
    end_ts: int = WINDOW_END_TS,
    timeout: int = 30,
    session: requests.Session | None = None,
) -> dict[str, Any]:
    """请求一页 HN Algolia story 搜索结果（page 从 0 开始）。"""
    query = query.strip()
    if not query:
        raise ValueError("query 不能为空")
    if page < 0:
        raise ValueError("page 必须 >= 0")
    if not 1 <= hits_per_page <= 1000:
        raise ValueError("hits_per_page 必须在 1 到 1000 之间")
    if (page + 1) * hits_per_page > 1000:
        raise ValueError("HN Algolia 最多只能翻到前 1000 条")
    if start_ts >= end_ts:
        raise ValueError("start_ts 必须早于 end_ts")
    if timeout <= 0:
        raise ValueError("timeout 必须大于 0")

    params = {
        "query": query,
        "tags": "story",
        "numericFilters": f"created_at_i>={start_ts},created_at_i<{end_ts}",
        "hitsPerPage": hits_per_page,
        "page": page,
    }
    headers = {"User-Agent": "hot-radar-learning"}
    client = session if session is not None else requests

    try:
        response = client.get(API_URL, params=params, headers=headers, timeout=timeout)
    except requests.RequestException as exc:
        raise HackerNewsAPIError(f"连接 HN Algolia 失败：{exc}") from exc

    if response.status_code != 200:
        message = response.text[:500]
        raise HackerNewsAPIError(
            f"HN Algolia API 返回 {response.status_code}：{message}"
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise HackerNewsAPIError("HN Algolia 返回的不是合法 JSON") from exc

    if not isinstance(payload, dict) or not isinstance(payload.get("hits"), list):
        raise HackerNewsAPIError("HN Algolia 响应结构不符合预期：缺少 hits 列表")
    return payload


def fetch_hackernews_stories(
    queries: tuple[str, ...] = DEFAULT_QUERIES,
    pages: int = 1,
    hits_per_page: int = DEFAULT_HITS_PER_PAGE,
    *,
    timeout: int = 30,
    session: requests.Session | None = None,
) -> list[dict[str, Any]]:
    """按多个关键词抓取若干页 HN story，按 objectID 去重后返回原始 hit 列表。"""
    if not queries:
        raise ValueError("queries 不能为空")
    if pages < 1:
        raise ValueError("pages 必须 >= 1")
    if not 1 <= hits_per_page <= 1000:
        raise ValueError("hits_per_page 必须在 1 到 1000 之间")
    if pages * hits_per_page > 1000:
        raise ValueError("HN Algolia 最多只能翻到前 1000 条")

    client = session if session is not None else requests.Session()
    stories_by_id: dict[str, dict[str, Any]] = {}
    try:
        for query in queries:
            for page in range(pages):
                payload = search_hackernews_page(
                    query=query,
                    page=page,
                    hits_per_page=hits_per_page,
                    timeout=timeout,
                    session=client,
                )
                hits = payload["hits"]
                logger.info(
                    "HN 搜索 %r 第 %d 页：返回 %d 条", query, page + 1, len(hits)
                )
                for hit in hits:
                    object_id = hit.get("objectID") if isinstance(hit, dict) else None
                    if object_id is None:
                        logger.warning("跳过缺少 objectID 的 hit：%r", hit)
                        continue
                    stories_by_id.setdefault(str(object_id), hit)
                if len(hits) < hits_per_page:
                    break
    finally:
        if session is None:
            client.close()

    return list(stories_by_id.values())
