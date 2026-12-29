# hot-radarT

> 近三个月热点检索 · 一个学习与实践项目

## 目标

从 GitHub、Hacker News、B站三个来源，抓取近三个月内的热门条目，经过清洗、去重后存入 SQLite；再用自己实现的 BM25 提供关键词与时间窗检索。先做 CLI，之后再考虑日报、带链接的 RAG 回答和 MCP 工具。

## 数据源

- GitHub — 代码托管 / 开源项目社区
- Hacker News — 海外技术 / 创业社区
- B站（bilibili）— 中文视频社区

## 技术栈

- Python 3.11
- SQLite
- 手写 BM25（不依赖现成搜索库）
- 先 CLI；界面 / RAG / MCP 留到后面

## 灵感来源

本项目受 [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach)（MIT）启发：它让 AI Agent 能搜索和阅读多个平台的内容。hot-radarT 是一个独立的学习、实践项目，不是 Agent-Reach 的官方项目。

## 当前进度

GitHub 近三个月数据回填已经跑通：6 个关键词、531 条仓库入库。Hacker News 已接入：5 个关键词、495 条 story 入库，5 条 HN gold 全部在库。B站、去重 v1、BM25 检索与评测在后续阶段完成。数据与字段说明见 [docs/schema.md](docs/schema.md)，回填与核验记录见 [docs/w2_report.md](docs/w2_report.md) 和 [docs/w3_report.md](docs/w3_report.md)。
