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
- 它做的平台远比我们多。我们只做 3 个源：GitHub、Hacker News、Reddit。

## 和我们的对应

| Agent-Reach | hot-radar |
|---|---|
| 多平台「搜索 / 读取」工具链 | 3 个源的「抓取 → 去重 → 检索 → 评测」 |
| 零 API 费、靠 CLI 与本地登录 | 先用公开 API（GitHub / HN Algolia / Reddit OAuth） |
| 面向 Agent 调用 | 先做能跑、能搜、能评测的小系统 |
