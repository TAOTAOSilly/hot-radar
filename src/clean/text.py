"""清洗搜索接口返回文本的小工具。"""

from __future__ import annotations

import re
from html import unescape
from typing import Any

_TAG_RE = re.compile(r"<[^>]+>")
_WHITESPACE_RE = re.compile(r"\s+")


def html_to_text(fragment: Any, *, inline_tags: str = "") -> str:
    """去掉 HTML 标签、解码实体并压缩空白。

    inline_tags 中的标签会被直接删掉而不补空格，适合 B站的 <em> 高亮等行内标签。
    """
    if not isinstance(fragment, str) or not fragment:
        return ""
    text = fragment
    if inline_tags:
        text = re.sub(rf"</?(?:{inline_tags})(?:\s[^>]*)?>", "", text, flags=re.IGNORECASE)
    text = unescape(_TAG_RE.sub(" ", text))
    return _WHITESPACE_RE.sub(" ", text).strip()
