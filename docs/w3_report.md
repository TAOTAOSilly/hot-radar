# W3 多源接入与去重报告

> 状态：W3 已完成。GitHub、Hacker News、B站三源均已入库，同源去重 v1 已核验，20 条评测查询的 gold 全部在库。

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

### P1 修订（2026-12-29）

- **统一配置：** 新增 `src/config.py`，集中定义回填时间窗 `[2026-09-24, 2026-12-24)`、GitHub 的 6 个搜索词、HN 的 5 个查询词；两个 fetch 模块和 `main.py` 改为引用同一份配置，不再各自写常量。
- **单条容错：** 两个来源的标准化和过滤统一走 `_prepare_records`：逐条捕获字段缺失或类型/格式错误，记录 `source_id` 并跳过，其他有效记录继续入库；摘要新增 `invalid` 计数。
- **单页入口一致：** `ingest_github_page` 也应用同一时间窗与逐条容错，避免只有批量入口才符合口径。
- **验证：** 新增配置一致性、边界和坏记录不中断等测试，全量 **61 条测试通过**。

## 2. B站接入

### 配置

- **接口：** B站公开视频搜索接口 `https://api.bilibili.com/x/web-interface/search/type`
- **匿名会话：** 先请求公开的 `https://api.bilibili.com/x/frontend/finger/spi`，把返回的 `b_3`、`b_4` 设为游客 Cookie `buvid3`、`buvid4`，并带浏览器 `User-Agent` 和 `Referer`；**不登录账号，不使用 WBI 签名**。
- **时间窗：** `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)`，通过 `pubtime_begin_s` / `pubtime_end_s` 传给接口。
- **关键词（12 个）：** `AI时代 数学`、`MCP 模型上下文协议`、`RAG 大模型私有化`、`Qwen4 本地部署`、`编码智能体`、`AI Agent`、`智能体记忆`、`智能体记忆系统`、`本地大模型 部署`、`MCP`、`RAG`、`PyCharm JetBrains Air`
- **取数与排序：** `search_type=video`、`order=click`、每个关键词 1 页（通常 20 条，结果不足时更少）。
- **代码：** `src/fetch/bilibili.py`、`src/clean/bilibili.py`、`src/main.py`

### 入库结果

```powershell
.\.venv\Scripts\python.exe -m src.main --source bilibili
```

| 指标 | 数值 |
|---|---:|
| 关键词数 | 12 |
| 本轮按 `bvid` 去重后的视频 | 221 |
| 时间窗内并入库 | **221** |
| 被时间窗过滤 | 0 |
| 无效记录 | 0 |
| `items` 中 `source='bilibili'` 的总行数 | **233** |
| 重复的 `(source, source_id)` | 0 |
| 最早 / 最晚发布时间 | 2026-09-24 02:51:46Z / 2026-12-23 17:48:23Z |

本轮抓取按 `bvid` 去重后是 221 条；库内 233 条是此前几轮回填按 `UPSERT` 累积的结果（187 → 216 → 233）。历史行没有删除，但全部仍在时间窗内；本轮重新抓取的 221 条已包含全部 6 个唯一 B站 gold，gold 覆盖不依赖历史轮次碰巧保留。

字段映射：`bvid → source_id`，`title → title`（去掉 `<em>` 高亮标签），`description`（缺失时回退到 `desc`）→ `description`，`pubdate → published_at`，`play → score`，链接固定为 `https://www.bilibili.com/video/<bvid>`，`dedupe_key = bilibili:<bvid>`。B站有些短视频没有简介，当前有 32 条 `description` 为空串；标题中已没有 HTML 标签。

### B站 gold 核验

5 条单源 B站 gold，加上跨源 #18–#20 中的 B站条目，共 8 个 B站 gold 引用、6 个唯一 BVID，全部在库；本轮重新抓取的 221 条也包含这 6 个唯一 BVID。

| BVID | 评测集编号 | 标题 | 是否入库 |
|---|---|---|---:|
| BV17C4P6CE5f | #13 | 【漫士】AI时代，数学该何去何从？还能学吗？ | 是 |
| BV1Jo1ezwEdM | #14、#20 | 【2027最新】MCP 模型上下文协议精讲｜AI Agent 通用工具标准，打通大模型与文件、数据库、第三方服务，一次开发多端复用！ | 是 |
| BV1iz4w6BEza | #15 | 【2026版】一周搞定大模型私有化！RAG实战+DeepSeek本地部署+API调用，手把手带你从0搭建私有化LLM应用，全程干货无废话！！ | 是 |
| BV1pBCwzTE7Y | #16 | 用5种消费级显卡本地部署Qwen4-35B-A3B！RTX 3060、3090、5060Ti、5090！实测llama.cpp、SGLang推理速度编程效果 | 是 |
| BV1dbCczWEC9 | #17、#19 | PyCharm 2026.3 内置 JetBrains Air：多智能体并行编码，人来把关 | 是 |
| BV1reCnzQEEN | #18 | [Agent自进化] ICML26-OPPO-MemEvolve：让智能体从失败轨迹中诊断并改写记忆系统架构 | 是 |

W3 测试意见是 B站接入前的快照，不覆盖 B站；B站抓取、清洗、入口与 CLI 测试见 `tests/test_bilibili.py` 和 `tests/test_main.py`。

### 后续代码复核修复（2026-12-29）

- **游客会话结构校验：** 响应 JSON 必须是对象，`data` 也必须是含 `b_3`、`b_4` 的对象；`[]`、非空列表或 `data=[]` 等异常结构统一转为 `BilibiliAPIError`。失败路径都会关闭 `Session`，不会再漏出未包装的 `AttributeError`。
- **单页分页上限：** `search_bilibili_page` 与批量入口共用 50 页上限，`page=51` 在发请求前被拒绝；单页和批量入口都有边界测试。
- **CLI 参数：** 在 argparse 阶段校验 GitHub/HN 的每页条数、总条数（最多 1000）和 B站 1–50 页；B站显式传 `--per-page` 会直接友好报错，不再静默忽略。入口还把下层 `ValueError` 转为 `SystemExit`，避免命令行输出堆栈。

## 3. 同源去重 v1

v1 只保证**同一来源内**按稳定 ID 不重复，不做跨源合并：

1. 抓取层在内存中按来源稳定 ID 去重：GitHub 用数字 `id`，HN 用 `objectID`，B站用 `bvid`。
2. 数据库用 `UNIQUE (source, source_id)` 兜底；`UPSERT` 命中同一来源和 ID 时更新标题、热度、抓取时间等字段，不新增行。
3. 每条记录的 `dedupe_key` 统一为 `<source>:<source_id>`；实际唯一性由 `(source, source_id)` 约束保证，而不是单独依赖字符串格式。

验收方式：

- `tests/test_dedupe.py`：三个来源各标准化并连续 upsert 两次，仍各只有 1 行，分数和 `fetched_at` 会更新；同一批中重复的同源键最后只留 1 行。
- 抓取层的重复用例：GitHub 多关键词/多页、HN 多查询、B站同页重复和跨查询重复都会只保留一次。
- 只读检查当前库：`items` 共 1259 行，重复组 0，`dedupe_key <> source || ':' || source_id` 的行 0，越窗行 0，`PRAGMA integrity_check` 为 `ok`。

```sql
SELECT source, source_id, COUNT(*) AS n
FROM items
GROUP BY source, source_id
HAVING n > 1;  -- 当前返回空

SELECT COUNT(*) FROM items
WHERE dedupe_key <> source || ':' || source_id;  -- 当前返回 0
```

最终全量回归 **77 条测试通过**，B站接入后尚未做跨源去重。

## 4. 当前限制

- 目前只做了 HN 第 1 页高相关结果，每个关键词最多 100 条，不是 HN 全量。
- B站每个关键词只取第 1 页、按播放量排序的前约 20 条，不是 B站全量；匿名游客会话和搜索排序会变化，重跑结果不一定与 221 条完全相同。
- B站 `score` 是抓取时的播放量快照；没有存点赞、投币、收藏等指标。
- `score` 是抓取时的 points 快照，会随时间变化；没有存 `num_comments`，后续热度排序需要时再加。
- 搜索是 Algolia 的相关性排序，不等于“全站最热”；它只是基线语料的来源。
- 同源去重 v1 已完成，但跨源去重、BM25 检索和 W4 评测尚未开始。
