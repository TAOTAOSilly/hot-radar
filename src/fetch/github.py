"""GitHub 仓库搜索的抓取层（W2 第一步：单页请求）。

这一层只负责向 GitHub Search API 发一次请求、检查 HTTP/JSON 错误，
并返回搜索响应字典。分页、清洗和入库在后续步骤实现。
"""

from __future__ import annotations

import os
from datetime import date
from typing import Any

import requests

API_URL = "https://api.github.com/search/repositories"
DEFAULT_START_DATE = date(2026, 9, 24)
DEFAULT_END_DATE = date(2026, 12, 24)
DEFAULT_KEYWORD = '"MCP server" in:description'
DEFAULT_PER_PAGE = 3


class GitHubAPIError(RuntimeError):
    """GitHub Search API 返回了非 200 或无法使用的响应。"""


def build_search_query(
    keyword: str,
    start_date: date = DEFAULT_START_DATE,
    end_date: date = DEFAULT_END_DATE,
) -> str:
    """把关键词和创建日期范围拼成 GitHub 搜索的 q 参数。"""
    keyword = keyword.strip()
    if not keyword:
        raise ValueError("keyword 不能为空")
    if start_date >= end_date:
        raise ValueError("start_date 必须早于 end_date")
    return f"{keyword} created:{start_date.isoformat()}..{end_date.isoformat()}"


def search_github_page(
    keyword: str = DEFAULT_KEYWORD,
    page: int = 1,
    per_page: int = DEFAULT_PER_PAGE,
    *,
    token: str | None = None,
    session: requests.Session | None = None,
    timeout: int = 30,
) -> dict[str, Any]:
    """请求 GitHub 搜索的一页，返回含 total_count / incomplete_results / items 的字典。

    token 不传时自动读取环境变量 GITHUB_TOKEN；没有 token 时匿名请求。
    """
    if page < 1:
        raise ValueError("page 必须 >= 1")
    if not 1 <= per_page <= 100:
        raise ValueError("per_page 必须在 1 到 100 之间")
    if page * per_page > 1000:
        raise ValueError("GitHub Search API 最多只能翻到前 1000 条")
    if timeout <= 0:
        raise ValueError("timeout 必须大于 0")

    params = {
        "q": build_search_query(keyword),
        "sort": "stars",
        "order": "desc",
        "per_page": per_page,
        "page": page,
    }
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "hot-radar-learning",
    }

    if token is None:
        token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    client = session if session is not None else requests
    try:
        response = client.get(API_URL, headers=headers, params=params, timeout=timeout)
    except requests.RequestException as exc:
        raise GitHubAPIError(f"连接 GitHub 失败：{exc}") from exc

    if response.status_code != 200:
        message = response.text[:500]
        raise GitHubAPIError(f"GitHub Search API 返回 {response.status_code}：{message}")

    try:
        payload = response.json()
    except ValueError as exc:
        raise GitHubAPIError("GitHub 返回的响应不是合法 JSON") from exc

    if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
        raise GitHubAPIError("GitHub 响应结构不符合预期：缺少 items 列表")

    return payload


if __name__ == "__main__":
    data = search_github_page()
    print("total_count:", data.get("total_count"))
    print("incomplete_results:", data.get("incomplete_results"))
    print("items in this page:", len(data["items"]))
    for repo in data["items"]:
        print(
            repo.get("full_name"),
            "|",
            repo.get("created_at"),
            "|",
            repo.get("stargazers_count"),
        )
