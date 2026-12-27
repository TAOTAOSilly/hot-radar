# hot-radarT

> 近三个月热点检索 · Agent-Reach mini（学习 / 复试项目）

**状态：W2 完成——GitHub 近三个月回填 531 条入库，7/7 GitHub gold 覆盖，20 条抽查一致；下一步 W3（HN、B站、去重）。**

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

W2 目前跑通了 GitHub 回填：6 个主题关键词 → 统一字段 → 写入 SQLite。运行：

```powershell
.\.venv\Scripts\python.exe -m src.main
```

默认每个关键词抓 1 页、每页 100 条，按 `stars` 降序；`--pages`、`--per-page` 可调。抓到的结果会标准化为 `items` 字段后 upsert 到 `data/hot_radar.db`，并再次按时间窗和 GitHub 数字 id 去重。不设置 token 也能匿名请求，但额度较低；设置 `GITHUB_TOKEN` 后会自动加入认证头。

单测：

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

本次回填得到 533 个去重 repo，其中 531 条在时间窗内，2 条因创建时间落在右边界之外被过滤。20 条 API 抽查与 7 条 GitHub gold 覆盖的结果见 [W2 回填与抽查报告](docs/w2_report.md)。

## 计划与清单

- [SQLite 最小语法速查（HTML）](docs/sqlite_syntax.html)
- [Python 语法速查（项目向）](docs/python_refresher.md)
- [W2 入门示范教程](docs/w2_tutorial.md)
- [W2 GitHub 回填与抽查报告](docs/w2_report.md)
- [复试总计划](../复试准备/复试总计划.md)
- [W1 每日清单（12/24–12/28）](../复试准备/W1-每日清单-1224-1228.md)
- [Agent-Reach mini 12 周计划](../复试准备/来自DSH-Go/Agent-Reach-12周计划.md)

## 协作规则

- AI 负责写实现和测试；用户负责运行、抽查结果、提出取舍并记录自己的理解。
- 每次 AI 改完，在 `own.md` 记 3 行：它做了什么 / 我改了什么 / 我怎么验证。
- `data/`、`.venv/`、`.idea/` 不入库。
