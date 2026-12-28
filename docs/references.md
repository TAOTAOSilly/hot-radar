# 参考资料

## 主参考项目

- **仓库**：[Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach)
- **离线速览**：[reference-Agent-Reach-离线速览.md](reference-Agent-Reach-离线速览.md)（2026-12-23 根据 README 整理，断网也能看）
- **一句话**：给 AI Agent 装上「眼睛」，用一个 CLI 搜和读 Twitter / Reddit / YouTube / GitHub / Bilibili / 小红书等，目标是零 API 费。
- **语言 / License**：Python；MIT
- **官网**：https://agent-reach.ai

### 可以先看什么

1. README 里「开源版支持的平台」那张表：知道它覆盖了什么、哪些要登录。
2. 「为什么需要 Agent Reach」和「两种用法（开源本地 / 云端）」。
3. `agent_reach/` 目录的源码结构——尤其它怎么按渠道拆模块、怎么封装 CLI。
4. `docs/` 里的安装、会话配置、troubleshooting。

### 提醒

- 我们做的是 **hot-radar**，只是受 Agent-Reach 启发，不是复制它，也不是官方项目。README 开头写明了 inspired by。
- README 特别提醒：PyPI 上同名的 `agent-reach` 是另一个无关项目；不要按第三方教程乱装。
- 它做的平台远比我们多。我们只做 3 个源：GitHub、Hacker News、B站。

## 和我们的对应

| Agent-Reach | hot-radar |
|---|---|
| 多平台「搜索 / 读取」工具链 | 3 个源的「抓取 → 去重 → 检索 → 评测」 |
| 零 API 费、靠 CLI 与本地登录 | 先用公开接口（GitHub / HN Algolia / B站 Web API） |
| 面向 Agent 调用 | 先做能跑、能搜、能评测的小系统 |

## 相关产品：TrendRadar（先记录，后续再学）

- **仓库**：[sansan0/TrendRadar](https://github.com/sansan0/TrendRadar)
- **定位**：多平台热点监控与筛选工具，聚合热榜、RSS 和定时联网搜索，再用 AI 筛选、翻译、分析并推送到微信、飞书、钉钉、Telegram、邮件等渠道。
- **规模与实现**：2026-12-28 查看时约 6.5 万 stars、2.5 万 forks；主要语言为 TypeScript 和 Python；提供 Docker、GitHub Actions、本地部署、可视化配置、HTML 报告和 MCP 服务。
- **License**：GPL-3.0。可以参考功能和设计，但不要直接复制代码到 hot-radar，避免许可证和义务上的混淆。

### 它值得我们借鉴的地方

- 多源聚合之外，还追踪同一话题随时间的排名变化和新增/持续状态；
- 每条内容带来源、时间、原始热度和链接，报告可回溯；
- 面向中文内容，考虑中文分词和多语言；
- 检索做稳后，通过 MCP 给 Agent 当工具；
- README 把“问题、功能、部署、配置、限制”写得清楚。

### 和 hot-radar 的区别

| TrendRadar | hot-radar（当前） |
|---|---|
| 持续监控“现在最热”，强调推送和 AI 简报 | 回填近三个月，强调按来源/时间/关键词查询 |
| 默认 11 个平台的热榜聚合，来源经 newsnow API | GitHub、HN、B站三个公开源直接接入 |
| README 未见到 BM25 或固定评测集；偏关键词筛选、榜单重排与 AI 筛选 | 手写 BM25，20 条带来源、时间和 gold 的定量评测 |
| 功能完整、体量大 | 范围窄、可逐段解释，适合学习与复试 |

**当前决定：方向不变，W2 之后仍按计划推进 W3/HN → B站 → 去重 → W4 BM25 与评测。** TrendRadar 只作为相关产品与后续学习参考，不在现在引入它的 AI 分析、推送或大量平台，避免偏离主线和代码体量失控。
