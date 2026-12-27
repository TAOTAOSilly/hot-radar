# W2 GitHub 回填与抽查报告

**快照时间：** 2026-12-27 12:56:31 UTC（`fetched_at = 1798376191`）  
**抽查时间：** 2026-12-27 12:58:18 UTC  
**范围：** GitHub 公开仓库，只做 W2；Hacker News、B站和 BM25 留到后续。

## 1. 这次做了什么

用 GitHub Search API 回填近三个月的 GitHub 仓库，按统一 `items` 结构写入 `data/hot_radar.db`：

```text
Search API 多关键词抓取
  → 按 GitHub 数字 id 去重
  → 标准化为 items 字段
  → 按发布时间过滤
  → SQLite upsert
  → 对照 API 抽查
```

关键文件：

- `src/fetch/github.py`：调用 GitHub Search API，支持单页请求和多关键词分页收集；
- `src/clean/github.py`：把 repo 转成统一字段；
- `src/db.py`：`items` 建表、批量 upsert、计数；
- `src/main.py`：回填入口。

## 2. 采集配置

- **时间窗：** `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)`，按 GitHub `created_at`。
- **排序：** `sort=stars`、`order=desc`。
- **关键词：** `mcp`、`"AI memory"`、`"coding agent"`、`RAG`、`"local LLM"`、`agent`。
- **请求量：** 每个关键词取第 1 页、每页 100 条，共 6 次搜索请求。
- **数据快照：** 回填时 `fetched_at` 全部为 `1798376191`，即 2026-12-27 12:56:31 UTC。

## 3. 回填结果

命令：

```powershell
.\.venv\Scripts\python.exe -m src.main
```

| 指标 | 数值 |
|---|---:|
| 关键词数 | 6 |
| 按 GitHub 数字 id 去重后的 repo | 533 |
| 发布时间在窗内并入库 | **531** |
| 超出时间窗、被过滤 | 2 |
| `items` 中 GitHub 总行数 | **531** |
| 重复的 `source_id` | 0 |
| 最早发布时间 | 2026-09-24 05:20:03 UTC |
| 最晚发布时间 | 2026-12-23 20:09:15 UTC |

说明：2 条被过滤的记录创建时间落在时间窗右边界之外。时间窗按 UTC 左闭右开，不包含 2026-12-24 00:00:00Z 及之后的记录。

## 4. 评测集 GitHub gold 覆盖

W1 评测集有 7 个 GitHub gold。回填后按 `items.title` 检查，**7 / 7 全部在数据库中**：

| 评测集编号 | Gold | 是否入库 |
|---|---|---:|
| #1 | `wrong-nebula/sculta` | 是 |
| #3 | `gh9ko8y/graphmemory` | 是 |
| #4 | `microsoft/TokenEconomizer` | 是 |
| #5 | `jaikydota/BullFlow` | 是 |
| #6 | `opensetlabs/openset-llm` | 是 |
| #7 | `n8n-io/nod` | 是 |
| #8 | `mdiri-ai/SoduWork` | 是 |

这说明 W2 的语料覆盖至少已经能支撑这 7 条 GitHub 评测题；它不代表 W4 的 BM25 一定能搜到它们。

## 5. 20 条抽查

### 抽样方法

把 531 条按数据库 `id` 排序，用固定随机种子 `20261227` 的 `random.Random(20261227).sample(..., 20)` 抽 20 条。抽样可复现，不是只挑高星或只挑 gold。

### 检查方法

对每条样本调用 GitHub REST API `GET /repos/{owner}/{repo}`，再和快照里的值比较：

- `source_id` 对 API 数字 `id` 转字符串；
- `title` 对 `full_name`；
- `url` 对 `html_url`；
- `description` 对 `description`（NULL 与空串统一）；
- `published_at` 对 `created_at` 转 UTC Unix 秒；
- `score` 对当前 `stargazers_count`。

### 结果

- HTTP 200：**20 / 20**
- `source_id`、`title`、`url`、`description`、`published_at` 全部一致：**20 / 20**
- `score` 与刚回填时的值一致：**20 / 20**
- 抽查原始结果保存在本地 `data/w2_spotcheck_raw.json`（`data/` 不入库）。

| # | 仓库 | 快照 stars | 抽查时 stars | 字段一致性 |
|---:|---|---:|---:|---|
| 1 | `chescheswu/agy-plugin-memory-vault` | 4 | 4 | 一致 |
| 2 | `EL4CTEO/rust-blender-mcp` | 1777 | 1777 | 一致 |
| 3 | `anandapurva55/agentic-claims-adjudication-aws` | 282 | 282 | 一致 |
| 4 | `ak-alz/ai-memory-public` | 5 | 5 | 一致 |
| 5 | `JamesDimachkie/make-the-film` | 1053 | 1053 | 一致 |
| 6 | `relai-ai/agent-eval-loop` | 413 | 413 | 一致 |
| 7 | `Eduardovh1/LocalLLM-Uncenz-PC` | 78 | 78 | 一致 |
| 8 | `Kai-Jungsthoefel/SOMA` | 649 | 649 | 一致 |
| 9 | `codepawl/crucible` | 1248 | 1248 | 一致 |
| 10 | `PostHog/tastelab` | 802 | 802 | 一致 |
| 11 | `brooks-fedor61/letta-memgpt` | 438 | 438 | 一致 |
| 12 | `Lowaltitudeflight/local-llm-tuning-guide` | 109 | 109 | 一致 |
| 13 | `gosuda/The-Dalcom-Skills` | 945 | 945 | 一致 |
| 14 | `sc117-labs/plinth` | 241 | 241 | 一致 |
| 15 | `chekiboy/ownpast` | 9 | 9 | 一致 |
| 16 | `HexaFuture/HexaShell` | 542 | 542 | 一致 |
| 17 | `openfilm/openfilm` | 11404 | 11404 | 一致 |
| 18 | `IT-Shelter-Labs/Shelter-Humanizer` | 70 | 70 | 一致 |
| 19 | `pixeldev52/redis-vector` | 436 | 436 | 一致 |
| 20 | `acruz6421-bot/autopilot-local-llm` | 17 | 17 | 一致 |

## 6. 测试与可复现性

- 单元测试：`24` 条全部通过（`python -m unittest discover -s tests -v`）。
- 全部数据都在 `data/hot_radar.db`，该目录不入 git；代码与报告入库。
- 重复运行回填不会按 `(source, source_id)` 增加重复行。

## 7. 已知限制

- **不是 GitHub 全量。** 每个关键词只取 stars 最高的前 100 条，而且只抓第 1 页。
- **关键词较宽。** `agent`、`RAG` 等会带进只在描述里提到该词的项目；W2 检查字段，不判断质量或相关性。
- **热度只是原始信号。** `score` 是 star 数，可能变化，也不等于项目质量；高星不等于一定与热点主题深度相关。
- **目前只有 GitHub。** HN、B站数据、跨源去重、BM25、评测指标还没做。
- **20 条是小样本抽查。** 它验证采集字段与 API 一致，不是对整个数据集的统计保证。
