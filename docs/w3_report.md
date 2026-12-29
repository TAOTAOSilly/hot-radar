# W3 多源接入与去重报告

> 状态：Hacker News 已接入并完成 gold 核验；B站与同源去重 v1 待做。

## 1. Hacker News 接入

### 配置

- **接口：** Hacker News Algolia Search API（`search`，`tags=story`）
- **时间窗：** `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)`，用 `numericFilters` 按 `created_at_i` 过滤
- **关键词：** `AI memory`、`MCP`、`RAG`、`local LLM`、`coding agent`
- **请求量：** 每个关键词 100 条，1 页
- **快照时间：** 2026-12-29 08:19:06 UTC（`fetched_at = 1798532346`）
- **代码：** `src/fetch/hackernews.py`、`src/clean/hackernews.py`、`src/main.py`

### 入库结果

```powershell
.\.venv\Scripts\python.exe -m src.main --source hackernews
```

| 指标 | 数值 |
|---|---:|
| 关键词数 | 5 |
| 按 `objectID` 去重后的 story | 495 |
| 时间窗内并入库 | **495** |
| 被时间窗过滤 | 0 |
| `items` 中 `source='hackernews'` 的行数 | **495** |
| 重复的 `source_id` | 0 |
| 最早 / 最晚发布时间 | 2026-09-24 16:24:26Z / 2026-12-23 19:58:46Z |

字段映射：`objectID → source_id`，`title → title`，`url → url`（Ask HN 无外链时回落到 HN 讨论页），`story_text → description`（去掉 HTML 标签），`created_at_i → published_at`，`points → score`，`dedupe_key = hackernews:<objectID>`。

### W1 评测集 HN gold 核验

5 条 Hacker News gold 全部入库：

| 评测集编号 | objectID | 标题 | 是否入库 |
|---|---:|---|---:|
| #2 | 50707775 | Hanare – AI memory with no LLM on the server (90.8% on LoCoMo) | 是 |
| #9 | 50238739 | PaperPilot – Zero-Cloud, Pure-Rust PDF Engine with WASM and MCP | 是 |
| #10 | 50455633 | Faster Retrieval for Better, More Efficient RAG | 是 |
| #11 | 50806994 | Local LLM development is here? | 是 |
| #12 | 50774578 | Mistral Vibe: The coding agent for chonky codebases | 是 |

### 测试复核（2026-12-29）

W3 测试意见见 [w3_test_review.md](w3_test_review.md)：修复了 HN 单页接口的 1000 条分页上限校验，补充了 HN 与入口流程测试。全量 **55 条自动化测试通过**，现有数据库完整性、时间窗、唯一性核验正常。结论只覆盖已实现的 GitHub/HN，不代表 B站、去重或 BM25 已验收。

## 2. 当前限制

- 目前只做了 HN 的第 1 页高相关结果，每个关键词最多 100 条，不是 HN 全量。
- `score` 是抓取时的 points 快照，会随时间变化；没有存 `num_comments`，后续热度排序需要时再加。
- 搜索是 Algolia 的相关性排序，不等于“全站最热”；它只是基线语料的来源。
- 目前仍未做中文 B站、同源去重 v1、跨源去重和 BM25。
