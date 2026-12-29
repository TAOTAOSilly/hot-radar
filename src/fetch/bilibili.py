"""B站视频搜索抓取层：公开只读接口 + 匿名游客 Cookie。"""

from __future__ import annotations

import logging
from typing import Any

import requests

from ..config import (
    BILIBILI_SEARCH_QUERIES,
    WINDOW_END_TS,
    WINDOW_START_TS,
)

SEARCH_URL = "https://api.bilibili.com/x/web-interface/search/type"
FINGER_URL = "https://api.bilibili.com/x/frontend/finger/spi"
MAX_PAGES = 50
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0 Safari/537.36"
    ),
    "Referer": "https://search.bilibili.com/",
}

logger = logging.getLogger(__name__)


class BilibiliAPIError(RuntimeError):
    """B站公开接口返回了不可用响应。"""


def create_bilibili_session(timeout: int = 30) -> requests.Session:
    """创建带匿名游客 Cookie 的 Session（不登录账号）。"""
    session = requests.Session()
    try:
        session.headers.update(HEADERS)
        response = session.get(FINGER_URL, timeout=timeout)
        if response.status_code != 200:
            raise BilibiliAPIError(
                f"B站游客 Cookie 接口返回 {response.status_code}：{response.text[:300]}"
            )
        payload = response.json()
        if not isinstance(payload, dict):
            raise BilibiliAPIError(
                "B站游客 Cookie 接口响应结构不符合预期：不是 JSON 对象"
            )
        if payload.get("code") != 0:
            raise BilibiliAPIError(
                f"无法取得 B站游客 Cookie：{payload.get('code')} {payload.get('message')}"
            )
        data = payload.get("data")
        if not isinstance(data, dict) or not data.get("b_3") or not data.get("b_4"):
            raise BilibiliAPIError(
                "B站游客 Cookie 接口响应结构不符合预期：缺少 b_3/b_4"
            )
        session.cookies.set("buvid3", str(data["b_3"]))
        session.cookies.set("buvid4", str(data["b_4"]))
    except Exception as exc:
        session.close()
        if isinstance(exc, BilibiliAPIError):
            raise
        if isinstance(exc, (requests.RequestException, ValueError)):
            raise BilibiliAPIError(f"准备 B站匿名会话失败：{exc}") from exc
        raise
    return session


def search_bilibili_page(
    keyword: str,
    page: int = 1,
    *,
    order: str = "click",
    session: requests.Session | None = None,
    timeout: int = 30,
) -> dict[str, Any]:
    """搜索一页 B站视频，返回 B站原始 JSON（page 从 1 开始）。"""
    keyword = keyword.strip()
    if not keyword:
        raise ValueError("keyword 不能为空")
    if not 1 <= page <= MAX_PAGES:
        raise ValueError(f"page 必须在 1 到 {MAX_PAGES} 之间")
    if timeout <= 0:
        raise ValueError("timeout 必须大于 0")

    owns_session = session is None
    client = session if session is not None else create_bilibili_session(timeout=timeout)
    params = {
        "search_type": "video",
        "keyword": keyword,
        "order": order,
        "page": page,
        "pubtime_begin_s": WINDOW_START_TS,
        "pubtime_end_s": WINDOW_END_TS,
    }
    try:
        try:
            response = client.get(SEARCH_URL, params=params, timeout=timeout)
        except requests.RequestException as exc:
            raise BilibiliAPIError(f"连接 B站搜索接口失败：{exc}") from exc
        if response.status_code != 200:
            raise BilibiliAPIError(
                f"B站搜索接口返回 {response.status_code}：{response.text[:300]}"
            )
        try:
            payload = response.json()
        except ValueError as exc:
            raise BilibiliAPIError("B站搜索接口返回的不是合法 JSON") from exc
        if not isinstance(payload, dict) or payload.get("code") != 0:
            raise BilibiliAPIError(
                f"B站搜索接口报错：{payload.get('code') if isinstance(payload, dict) else '?'} "
                f"{payload.get('message', '') if isinstance(payload, dict) else ''}"
            )
        if not isinstance(payload.get("data"), dict):
            raise BilibiliAPIError("B站搜索响应结构不符合预期：缺少 data 对象")
        return payload
    finally:
        if owns_session:
            client.close()


def fetch_bilibili_videos(
    queries: tuple[str, ...] = BILIBILI_SEARCH_QUERIES,
    pages: int = 1,
    *,
    session: requests.Session | None = None,
    timeout: int = 30,
) -> list[dict[str, Any]]:
    """按多个关键词抓取 B站视频搜索结果，按 bvid 去重后返回原始 list。"""
    if not queries:
        raise ValueError("queries 不能为空")
    if not 1 <= pages <= MAX_PAGES:
        raise ValueError(f"pages 必须在 1 到 {MAX_PAGES} 之间")

    owns_session = session is None
    client = session if session is not None else create_bilibili_session(timeout=timeout)
    videos_by_bvid: dict[str, dict[str, Any]] = {}
    try:
        for query in queries:
            for page in range(1, pages + 1):
                payload = search_bilibili_page(
                    keyword=query,
                    page=page,
                    session=client,
                    timeout=timeout,
                )
                data = payload["data"]
                results = data.get("result") or []
                logger.info(
                    "B站搜索 %r 第 %d 页：返回 %d 条", query, page, len(results)
                )
                for item in results:
                    bvid = item.get("bvid") if isinstance(item, dict) else None
                    if not bvid:
                        logger.warning("跳过缺少 bvid 的视频：%r", item)
                        continue
                    videos_by_bvid.setdefault(str(bvid), item)
                num_pages = data.get("numPages")
                if len(results) < 20 or (isinstance(num_pages, int) and page >= num_pages):
                    break
    finally:
        if owns_session:
            client.close()
    return list(videos_by_bvid.values())
