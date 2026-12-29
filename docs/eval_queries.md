# 20 条评测查询（W1 评测集）

> 状态：20 条已填满。gold 是 2026-12-24 通过各源公开接口查到的候选；W2 已核实 GitHub 7 条 gold，W3 已核实 HN、B站及跨源引用，**全部 20 条查询的 26 个 gold 引用（18 个唯一条目）均在库**（见 [W2 报告](w2_report.md)、[W3 报告](w3_report.md)）。若不在快照里，修订 gold 或查询并记录原因，不能硬算命中。

## 口径

- **来源是检索过滤条件**：`GitHub`、`Hacker News`、`B站` 只在该源检索；`不限来源` 允许三个源。
- **时间按发布时间过滤**：Unix 秒对应的 UTC，左闭右开；GitHub 的发布时间取 `created_at`。
- **全局时间窗**：`[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)`。
- 每行 gold 1–3 条，不是唯一正确答案，只作为事先标注的必命中条目；不把 stars / points / 播放量等易变热度写入 gold。

| # | 查询 | 期望命中（候选 gold） | 来源 | 时间范围 |
|---|---|---|---|---|
| 1 | MCP server | `wrong-nebula/sculta`（GitHub，created 2026-12-02T18:09:07Z；描述明确包含 MCP server） | GitHub | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 2 | AI memory | `Hanare – AI memory with no LLM on the server (90.8% on LoCoMo)`（HN objectID 50707775，2026-11-30T22:49:36Z） | Hacker News | `[2026-11-01T00:00:00Z, 2026-12-01T00:00:00Z)` |
| 3 | AI memory | `gh9ko8y/graphmemory`（GitHub，created 2026-10-30T12:53:31Z；Bitemporal AI memory system） | GitHub | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 4 | coding agent | `microsoft/TokenEconomizer`（GitHub，created 2026-10-13T04:16:50Z；Coding Agents 成本控制） | GitHub | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 5 | RAG | `jaikydota/BullFlow`（GitHub，created 2026-10-14T07:25:27Z；开源企业级 RAG 方案） | GitHub | `[2026-10-01T00:00:00Z, 2026-11-01T00:00:00Z)` |
| 6 | local LLM | `opensetlabs/openset-llm`（GitHub，created 2026-11-13T12:45:59Z；CPU 本地 LLM 推理） | GitHub | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 7 | personal agent | `n8n-io/nod`（GitHub，created 2026-09-25T13:46:42Z；个人 AI agent，自带 computer） | GitHub | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 8 | multi-agent | `mdiri-ai/SoduWork`（GitHub，created 2026-10-29T02:43:14Z；multi-agent、自托管） | GitHub | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 9 | MCP | `PaperPilot – Zero-Cloud, Pure-Rust PDF Engine with WASM and MCP`（HN objectID 50238739，2026-10-26T03:29:05Z） | Hacker News | `[2026-10-01T00:00:00Z, 2026-11-01T00:00:00Z)` |
| 10 | RAG | `Faster Retrieval for Better, More Efficient RAG`（HN objectID 50455633，2026-11-11T16:57:45Z） | Hacker News | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 11 | local LLM | `Local LLM development is here?`（HN objectID 50806994，2026-12-08T11:43:29Z） | Hacker News | `[2026-12-01T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 12 | coding agent | `Mistral Vibe: The coding agent for chonky codebases`（HN objectID 50774578，2026-12-05T15:38:36Z） | Hacker News | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 13 | AI MATH | BV17C4P6CE5f《【漫士】AI时代，数学该何去何从？还能学吗？》（B站，pubdate 2026-11-02T13:30:50Z；跨语言查询） | B站 | `[2026-11-01T00:00:00Z, 2026-12-01T00:00:00Z)` |
| 14 | MCP | BV1Jo1ezwEdM《【2027最新】MCP 模型上下文协议精讲｜AI Agent 通用工具标准，打通大模型与文件、数据库、第三方服务，一次开发多端复用！》（2026-12-01T09:23:19Z） | B站 | `[2026-12-01T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 15 | RAG | BV1iz4w6BEza《【2026版】一周搞定大模型私有化！RAG实战+DeepSeek本地部署+API调用，手把手带你从0搭建私有化LLM应用，全程干货无废话！！》（2026-11-02T09:07:59Z） | B站 | `[2026-11-01T00:00:00Z, 2026-12-01T00:00:00Z)` |
| 16 | 本地大模型 部署 | BV1pBCwzTE7Y《用5种消费级显卡本地部署Qwen4-35B-A3B！RTX 3060、3090、5060Ti、5090！实测llama.cpp、SGLang推理速度编程效果》（2026-12-05T13:46:09Z） | B站 | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 17 | 编码智能体 | BV1dbCczWEC9《PyCharm 2026.3 内置 JetBrains Air：多智能体并行编码，人来把关》（2026-12-08T08:35:04Z） | B站 | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 18 | AI memory | `gh9ko8y/graphmemory`（GitHub）<br>`Hanare – AI memory with no LLM on the server (90.8% on LoCoMo)`（Hacker News，objectID 50707775）<br>BV1reCnzQEEN（B站） | 不限来源 | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 19 | coding agent | `microsoft/TokenEconomizer`（GitHub）<br>`Mistral Vibe: The coding agent for chonky codebases`（Hacker News，objectID 50774578）<br>BV1dbCczWEC9（B站） | 不限来源 | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |
| 20 | MCP | `wrong-nebula/sculta`（GitHub）<br>`PaperPilot – Zero-Cloud, Pure-Rust PDF Engine with WASM and MCP`（Hacker News，objectID 50238739）<br>BV1Jo1ezwEdM（B站） | 不限来源 | `[2026-09-24T00:00:00Z, 2026-12-24T00:00:00Z)` |

## 覆盖自查

- **来源**：GitHub 7 条（#1、#3–#8）；Hacker News 5 条（#2、#9–#12）；B站 5 条（#13–#17）；不限来源 3 条（#18–#20）。
- **主题**：AI memory、MCP、coding agent、RAG、local LLM 都有多源覆盖；另有 AI MATH（跨语言查询）、personal agent 与 multi-agent。
- **窄时间窗**：#2、#5、#9、#11、#13、#14、#15，共 7 条；其余用全局窗。
- **W2/W3 核验结果**：对照入库快照确认每条候选在范围内、标题与 ID 一致；20/20 条查询的 26 个 gold 引用（18 个唯一条目）全部在库。#18–#20 的跨源 gold 也都齐全，但能否在 BM25 排序中排到前面，是 W4 baseline 要暴露的问题，不提前降低标注难度。

## 修订记录

- 2026-12-24：第 1 行 gold 从 `modelcontextprotocol/servers` 改为 `wrong-nebula/sculta`。前者 API 的 `created_at` 是 2024-11-19，不在本次“近三个月新建 repo”窗内；后者创建于 2026-12-02，且描述包含 MCP server。
- 2026-12-24：用户检验后提出 #13 换成 B站“AI 与数学”题；保留用户的英文查询词 `AI MATH` 作为跨语言难点。gold 的 BVID `BV17C4P6CE5f` 和 UTC 发布时间 `2026-11-02T13:30:50Z` 已用 B站 view 接口核对（北京时间 21:30:50，转换后仍在 11 月窗内）。
- 2026-12-29：W3 接入 HN 和 B站后复核全部 20 条查询的 gold；没有修改查询词或 gold。
