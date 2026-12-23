# Agent-Reach 速览（离线版）

> 2026-12-23 根据 GitHub 仓库 README / API 整理。网络不稳定时先看这份；原文以官方仓库为准。

- **仓库**：https://github.com/Panniantong/Agent-Reach
- **官网**：https://agent-reach.ai
- **语言 / License**：Python；MIT
- **Star**：约 12.3 万（2026-12-23 查看 API 时）
- **一句话**：Give your AI agent eyes to see the entire internet——让 AI Agent 用一个 CLI 搜和读多平台内容，主打零 API 费。

## 它做什么

它把多个平台的「搜索 / 读取」封装成 CLI 或 skill，让 Claude Code、Codex、Cursor、OpenClaw 等 Agent 调用。例如让 AI 搜小红书评价、拉 B 站 / YouTube 字幕、看 Reddit 讨论、读 GitHub Issue。

## 开源版支持的平台（README 的表格口径）

- **默认可用**：bilibili、v2ex、github、youtube、web
- **可选（可能要登录 / Key）**：xiaohongshu、xueqiu、boss、xiaoyuzhou、linkedin、reddit
- **实验**：twitter、facebook、instagram

它还有官方云端版（按量计费，额外覆盖 60+ 数据源）。本地开源版是免费、MIT；登录态只留本机。

## 两种用法

| | 开源本地版 | 官方云端版 |
|---|---|---|
| 适合谁 | 用本机 Agent、不介意自己登录平台账号 | 想免安装 / 不维护小号 / 用网页或手机 Agent |
| 怎么跑 | 装在你自己电脑上 | 作者团队托管 |
| 覆盖 | 14 个渠道 | 60+ 数据源 |
| 费用 | 免费（MIT） | 按量计费 |

## 安装提醒（README 特别强调）

- 唯一的官网是 `https://agent-reach.ai`；形似域名（如 agentreach.cfd、agentreach.net）与它无关。
- **PyPI 上同名包 `agent-reach` 是另一个无关项目**，不要通过 PyPI 安装它。
- 官方本地安装走 GitHub Release 的 `agent-reach.zip`，或把 `docs/install.md` 交给 Agent 安装。
- 它会装在 `~/.agent-reach/` 一个目录里，方便升级和卸载。

## 安全设计

- 只读：不主动发帖、评论、点赞、私信。
- 登录态只留在本机，不上传，不读密码库。
- 建议用小号登录需要登录的平台。
- Key 不写在聊天里，而是在终端里配置。

## 仓库目录（顶层）

```text
Agent-Reach/
  README.md
  CHANGELOG.md
  CONTRIBUTING.md
  LICENSE
  SECURITY.md
  llms.txt
  pyproject.toml
  agent_reach/      # 源码主目录
  docs/             # 安装、会话配置、troubleshooting 等
  scripts/
  tests/
  test.sh
```

## 我们可以看什么、不照搬什么

- 看它的 **问题定义**：多平台内容分散、登录限制、返回结构不统一。
- 看它怎么划分渠道模块、怎么封装统一的 CLI 入口。
- 看它的 **安全与边界**：只读、本地登录态、建议小号。
- 不照搬它的「大而全」：我们只做 3 个源（GitHub / Hacker News / Reddit），先把抓取 → 清洗 → 去重 → 检索 → 评测这条线做完。

## GitHub 打不开时的备用入口

- README 友情链接里提到的 AtomGit 镜像（国内访问可能好一些，未验证）：https://atomgit.com/qq_51337814/Agent-Reach
- 官网：https://agent-reach.ai
- 等网络稳定再看也可以；我们自己的代码不依赖 Agent-Reach。
