# W2 示范教程：从零抓 GitHub 到 SQLite

> 这份教程是给“还没有 Python / SQL 基础”的时候看的参考。
> **2026-12-27 起，实现由 AI 负责；这份教程只用于理解流程、字段口径和检查方法，不需要逐项手写完成。**
> W2 完成时，应能用 GitHub Search API 抓取近三个月仓库，存进 SQLite，并抽查结果。

## 先看全貌

W2 只做一条最短链路：

```text
GitHub Search API
      ↓  拿到 JSON
Python 把一条 repo 变成统一字段（字典）
      ↓
SQLite 写入 items 表
      ↓
用 SQL 查出来，抽查来源、时间、热度、链接
```

W2 分四小关（已全部实现；下面留作流程参考）：

| 关卡 | 做什么 | 产出 |
|---|---|---|
| 0 | 装上 `requests`，发出一次 GitHub 搜索请求 | 终端打印 3 个仓库 |
| 1 | 把 1 个 repo 转成 `items` 的字段，并插入 SQLite | 表里有 1 行 |
| 2 | 写抓取函数：分页、token、限流、去重 upsert | 能重复运行，重复运行后行数不涨 |
| 3 | 回填 2026-09-24～2026-12-23 的 GitHub 数据并抽查 | 数据库文件 + 抽查记录 |

---

## 第 0 关：发出第一个请求

### 1. 认识三个 Python 名词

不会 Python 也可以先看懂这三样：

| 名字 | 长相 | 在项目里对应什么 |
|---|---|---|
| 字典 `dict` | `{"full_name": "a/b", "stargazers_count": 10}` | JSON 里的一个 repo |
| 列表 `list` | `[repo1, repo2, repo3]` | API 返回的 `items` |
| 循环 `for` | `for repo in data["items"]:` | 逐条处理 repo |

取字典里的值用 `repo["full_name"]`；取值前不确定有没有这个字段，用 `repo.get("description")`。

### 2. 安装 `requests`

当前虚拟环境只有 pip 和 setuptools，还没有 `requests`。在 `hot-radar` 目录下运行：

```powershell
.\.venv\Scripts\python.exe -m pip install requests
```

确认解释器是虚拟环境里的 Python 3.11：

```powershell
.\.venv\Scripts\python.exe --version
```

### 3. 先设置 GitHub token（不要提交）

匿名 Search API 通常每分钟只有 10 次额度；带 token 的 Search API 额度更高。抓完整批需要 token。

在 GitHub 的 Settings → Developer settings → Personal access tokens 创建一个 **fine-grained token**，只读公开仓库即可。不要给写权限，也不要把 token 发给我或写进代码。

PowerShell 当前窗口临时设置：

```powershell
$env:GITHUB_TOKEN = "你的 token，不要发给别人"
```

程序从 `os.getenv("GITHUB_TOKEN")` 读；`.env` 和 `.venv` 已在 `.gitignore` 里，但最稳妥的是只放当前终端环境变量。

### 4. 在 `data/github_probe.py` 写一个探路脚本

`data/` 不会进 git，适合放临时探路脚本。**先不要写完整抓取模块**，只发一次请求、打印 3 行：

```python
import os
import requests

API_URL = "https://api.github.com/search/repositories"
SEARCH_QUERY = '"MCP server" in:description created:2026-09-24..2026-12-24'

params = {
    "q": SEARCH_QUERY,
    "sort": "stars",
    "order": "desc",
    "per_page": 3,
    "page": 1,
}
headers = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "hot-radar-learning",
}

token = os.getenv("GITHUB_TOKEN")
if token:
    headers["Authorization"] = f"Bearer {token}"

response = requests.get(API_URL, headers=headers, params=params, timeout=30)
print("status:", response.status_code)
print("rate remaining:", response.headers.get("X-RateLimit-Remaining"))

if response.status_code != 200:
    print("message:", response.text[:500])
    raise SystemExit(1)

data = response.json()
print("total_count:", data.get("total_count"))
print("incomplete_results:", data.get("incomplete_results"))

for repo in data["items"]:
    print(repo["full_name"], "|", repo["created_at"], "|",
          repo["stargazers_count"], "|", repo.get("description"))
```

运行：

```powershell
.\.venv\Scripts\python.exe data\github_probe.py
```

成功时应当看到：

- `status: 200`
- `total_count` 是一个大于 0 的整数
- 3 个仓库的 `full_name`、`created_at`、stars、简介

GitHub 返回的 JSON 顶层至少有三个关键字段：

| JSON 字段 | 含义 |
|---|---|
| `total_count` | 这次查询共有多少结果（不一定能翻到全部） |
| `incomplete_results` | 查询是否超时/不完整；正常应为 `false` |
| `items` | 当前这一页的 repo 列表，每个元素是一个字典 |

**这一关的验收要点：**状态码、`total_count`、前 3 个 repo 的 `full_name` / `created_at` / stars、是否用了 token。不要贴 token 和完整 response。

---

## 第 1 关：一条 repo 应该存成什么

W1 的 schema 是初稿。到 W2 真正入库前，要先补两个字段：

- `description`：GitHub 仓库简介。**必须存**，因为 BM25 只搜 repo 名会漏掉很多评测 gold（例如 `TokenEconomizer` 的简介才有 “Coding Agents”）。
- `fetched_at`：抓取时的 UTC Unix 秒。以后能知道热度是什么时候看到的。

`items` 的 W2 建表 SQL：

```sql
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
);
```

为什么 `UNIQUE (source, source_id)`？以后重复抓到同一个 GitHub 仓库时，数据库不会多出一行。

GitHub repo → `items` 各字段的对应关系：

| `items` 字段 | 从 API 的哪里取 | 说明 |
|---|---|---|
| `source` | 固定 `"github"` | 三个源之一 |
| `source_id` | `str(repo["id"])` | 用数字 ID，仓库改名也不会变；存成文本 |
| `title` | `repo["full_name"]` | 如 `wrong-nebula/sculta` |
| `url` | `repo["html_url"]` | 网页链接 |
| `description` | `repo.get("description") or ""` | 可能为 null，统一变成空串 |
| `published_at` | `created_at` 转 Unix 秒 | GitHub 的发布时间取创建时间 |
| `fetched_at` | 当前时间 Unix 秒 | `int(time.time())` |
| `score` | `repo["stargazers_count"]` | GitHub 原始热度 |
| `dedupe_key` | `f"github:{repo['id']}"` | 同源去重键 |

先看日期怎么转：

```python
from datetime import datetime

created = "2026-12-02T18:09:07Z"
published_at = int(datetime.fromisoformat(created.replace("Z", "+00:00")).timestamp())
print(published_at)   # 1796234947
```

统一用 UTC Unix 秒。存进数据库的是整数，不是字符串。

---

## 第 1 关续：SQLite 最小操作

数据库文件固定放 `data/hot_radar.db`；Python 标准库自带 `sqlite3`，不用另装数据库软件。

### 建表

```python
import sqlite3

conn = sqlite3.connect("data/hot_radar.db")
conn.execute("""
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
""")
conn.commit()
conn.close()
```

### 插入并防重复（upsert）

先用一个真实的 repo 字典做练习；实际抓取时也是这个顺序：

```python
from datetime import datetime
import sqlite3
import time

repo = {
    "id": 1481116531,
    "full_name": "wrong-nebula/sculta",
    "html_url": "https://github.com/wrong-nebula/sculta",
    "description": "A 1.2 MB pure-Rust 3D modeling engine...",
    "created_at": "2026-12-02T18:09:07Z",
    "stargazers_count": 37027,
}

published_at = int(datetime.fromisoformat(repo["created_at"].replace("Z", "+00:00")).timestamp())
values = (
    "github", str(repo["id"]), repo["full_name"], repo["html_url"],
    repo.get("description") or "", published_at, int(time.time()),
    repo["stargazers_count"], f"github:{repo['id']}",
)
```

每次用**问号占位符**，不要自己拼 SQL 字符串：

```python
sql = """
INSERT INTO items
    (source, source_id, title, url, description, published_at, fetched_at, score, dedupe_key)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(source, source_id) DO UPDATE SET
    title = excluded.title,
    url = excluded.url,
    description = excluded.description,
    published_at = excluded.published_at,
    fetched_at = excluded.fetched_at,
    score = excluded.score,
    dedupe_key = excluded.dedupe_key
"""

conn = sqlite3.connect("data/hot_radar.db")
conn.execute(sql, values)
conn.commit()
conn.close()
```

同一段代码执行两次，表里仍只有一行；第二次是更新 `score` 和 `fetched_at`。

### 查询检查

```python
import sqlite3

conn = sqlite3.connect("data/hot_radar.db")
rows = conn.execute(
    "SELECT title, score, published_at FROM items WHERE source = ? ORDER BY score DESC LIMIT 5",
    ("github",),
).fetchall()
conn.close()

for title, score, published_at in rows:
    print(title, score, published_at)
```

在 Python 交互环境或一段检查脚本里也可以运行：

```sql
-- 总行数
SELECT COUNT(*) FROM items WHERE source = 'github';

-- 时间边界
SELECT MIN(published_at), MAX(published_at) FROM items WHERE source = 'github';

-- 同一仓库是否重复（应返回 0 行）
SELECT source, source_id, COUNT(*) AS n
FROM items
GROUP BY source, source_id
HAVING n > 1;

-- 人工抽查
SELECT title, url, description, published_at, score
FROM items
WHERE source = 'github'
ORDER BY score DESC
LIMIT 20;
```

SQL 小白只要记住：

- `SELECT 列 FROM 表 WHERE 条件 ORDER BY 列 LIMIT 数量`：查。
- `INSERT INTO ... VALUES (...)`：插。
- `?` 是参数占位符；值放在第二个参数元组里。
- `conn.commit()` 才把改动落盘。
- `WHERE source = 'github'` 中的 `github` 是我们约定的 `source` 值。

---

## 第 2 关：抓取函数要处理的事

等你通过第 0、1 关再写完整抓取。函数职责建议拆小：

```text
fetch_page(keyword, page) -> API 返回的 dict
normalize(repo) -> 一条 items 字段
upsert_many(records) -> 写入 SQLite
```

### 分页

- `per_page` 最大 100；`page` 从 1 开始。
- Search API 最多只能翻到前 1000 条。
- 一个关键词取几页由你定；先每关键词 1～2 页做小批量，确认链路通了再扩大。
- 抓到的 repo 要再次按 `created_at` 过滤，保证 `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)`，不能只看 API 的日期参数。

### 查询词

评测集里的 GitHub gold 来自这些主题：MCP、AI memory、coding agent、RAG、local LLM、agent。一个建议的回填搜索词集合：

```text
mcp
AI memory
coding agent
RAG
local LLM
agent
```

这些词与 `created:2026-09-24..2026-12-24` 拼成 `q`，`sort=stars&order=desc`。是否加 `in:description` 或引号，可以先用 `per_page=3` 试；**目标是最终 7 条 GitHub gold 都能在库里查到**，不是为了只抓 gold。

### 限流

- Search API 匿名通常每分钟 10 次、带 token 通常每分钟 30 次；实际看响应头。
- 看响应头 `X-RateLimit-Remaining`、`X-RateLimit-Reset`。
- 成功响应也会消耗额度；一次批处理不要发几百个请求。
- 遇到 403/429，先打印状态码和接口返回的 `message`，不要立刻循环重试。
- `requests.get(..., timeout=30)` 必须加超时。

### 去掉重复并更新热度

内存中可按 `repo["id"]` 去重；数据库用 `UNIQUE(source, source_id)` + upsert 兜底。

---

## 第 3 关：回填与抽查

完成标准不是“脚本没报错”，而是能拿出证据：

- 数据库 `data/hot_radar.db` 里有 `items` 表；
- `WHERE source='github'` 有批量数据，`published_at` 全部落窗口；
- 同一个 `source_id` 不存在多行；
- 对 `title/url/description/score` 抽查至少 20 条，和 API 返回一致；
- 评测集里 7 条 GitHub gold 的 `title` 全部能在 `items` 里找到；
- 能把抓取命令跑第二次，行数不变或只更新，不产生重复；
- `own.md` 的「工作进展」写清这一步做了什么、结果怎样；「特别感悟（我可以补充）」由你自己写。

---

## 报错时怎么看我

| 现象 | 先检查 |
|---|---|
| `ModuleNotFoundError: No module named 'requests'` | 用错解释器了？必须调 `.venv\Scripts\python.exe`；或还没 `pip install requests` |
| `403` | 看响应文本是不是 rate limit；看剩余额度；是否设置了 token |
| `401` | token 错或过期；不要重试打印 token |
| `422` | `q` 语法有误；先用最小查询 `mcp created:2026-09-24..2026-12-24` |
| `403` 而非限流 | 可能是 SSO/权限/网络问题，贴出去掉 token 的报错原文 |
| 程序卡住 | 是否忘了 `timeout=30`；是否有等待循环 |
| `UNIQUE constraint failed` | 插入 SQL 少了 `ON CONFLICT`，或你绕过了 upsert |
| 中文乱码 | 终端编码问题；先把 `PYTHONUTF8=1`，不要改数据 |

**永远不要把 token 贴进聊天、截图或 git。** 如果已经泄露，立即去 GitHub 撤销并重新生成。

---

## 现在只做第 0 关

1. 安装 `requests`；
2. 创建 `data/github_probe.py`，照上面的示范跑一次；
3. 用三条话说结果：状态码、`total_count`、前 3 条 repo 的 `full_name / created_at / stars`。

三个字段看懂了、请求能成功，再写第 1 关的入库；不要现在就把整条抓取管线一次写完。
