"""hot-radar 共享配置：回填时间窗和每个来源的关键词。"""

from __future__ import annotations

from datetime import date, datetime, timezone

WINDOW_START_DATE = date(2026, 9, 24)
WINDOW_END_DATE = date(2026, 12, 24)


def _utc_midnight(day: date) -> int:
    return int(datetime(day.year, day.month, day.day, tzinfo=timezone.utc).timestamp())


WINDOW_START_TS = _utc_midnight(WINDOW_START_DATE)
WINDOW_END_TS = _utc_midnight(WINDOW_END_DATE)


def is_in_window(published_at: int) -> bool:
    """时间窗为左闭右开：[WINDOW_START_TS, WINDOW_END_TS)。"""
    return WINDOW_START_TS <= published_at < WINDOW_END_TS


GITHUB_DEFAULT_KEYWORD = '"MCP server" in:description'
GITHUB_SEARCH_TERMS = (
    "mcp",
    '"AI memory"',
    '"coding agent"',
    "RAG",
    '"local LLM"',
    "agent",
)

HACKERNEWS_SEARCH_QUERIES = (
    "AI memory",
    "MCP",
    "RAG",
    "local LLM",
    "coding agent",
)

BILIBILI_SEARCH_QUERIES = (
    "AI时代 数学",
    "MCP 模型上下文协议",
    "RAG 大模型私有化",
    "Qwen4 本地部署",
    "编码智能体",
    "AI Agent",
    "智能体记忆",
    "智能体记忆系统",
    "本地大模型 部署",
    "MCP",
    "RAG",
    "PyCharm JetBrains Air",
)
