# hot-radarT

> 近三个月热点检索 · Agent-Reach mini（学习 / 复试项目）

**状态：W1 文档阶段完成（数据源、schema 初稿、20 条评测查询）；W2 从 GitHub 抓取开始，目前代码还没开始。**

## 本项目的基本方向

从 GitHub、Hacker News、B站抓近三个月热门条目 → 清洗、去重 → SQLite → BM25 搜索 / 时间窗 / 排序 → CLI / 日报 →（可选）带链接的 RAG 回答 / MCP 工具。

参考项目：[Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach)（MIT）。本项目是受它启发的学习、实践项目，并非官方项目。

## 已定的规划

- **语言**：Python 3.11
- **存储**：SQLite（标准库 `sqlite3`）
- **数据源**：GitHub、Hacker News、B站（bilibili）
- **检索**：先手写 BM25（不用现成搜索库）
- **界面**：先 CLI；界面 / RAG / MCP 留到后面

## 目录

```text
hot-radar/
  README.md
  .gitignore
  own.md
  requirements.txt
  docs/
    sources.md
    schema.md
    eval_queries.md
    references.md
  src/
    main.py
    fetch/
    clean/
    search/
    eval/
  data/            # 不入库
```

## 实现情况

目前只有骨架，还没有可运行的功能。环境激活：

```powershell
.venv\Scripts\Activate.ps1
python -m src.main
```

## 计划与清单

- [SQLite 最小语法速查（HTML）](docs/sqlite_syntax.html)
- [Python 语法速查（项目向）](docs/python_refresher.md)
- [W2 入门示范教程](docs/w2_tutorial.md)
- [复试总计划](../复试准备/复试总计划.md)
- [W1 每日清单（12/24–12/28）](../复试准备/W1-每日清单-1224-1228.md)
- [Agent-Reach mini 12 周计划](../复试准备/来自DSH-Go/Agent-Reach-12周计划.md)

## 协作规则

- 核心代码（抓取 → 清洗 → 去重 → 排序 → 评测）自己先写；AI 负责脚手架、review、补样板。
- 每次 AI 改完，在 `own.md` 记 3 行：它做了什么 / 我改了什么 / 我怎么验证。
- `data/`、`.venv/`、`.idea/` 不入库。
