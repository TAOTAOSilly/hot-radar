# own.md

> 这是 hot-radar 的工作进展和我的参与记录。
> 每个节点分两栏：**工作进展**（这一步做了什么、结果怎样）和 **记忆点**（我自己的判断、疑惑、感受或取舍）。

## 记录

### 2026-12-23 · W1 仓库骨架

**工作进展**：创建了目录、README、.gitignore、docs 占位模板、空包 `__init__.py` 和 `src/main.py` 占位。

**记忆点**：读了参考项目的 README，了解了前辈的思路与功能，并对信息源进行了调整；完成了 GitHub 仓库的创建，完善了 README 的内容。

### 2026-12-24 · W1 评测集

**工作进展**：查 GitHub Search API、HN Algolia、B站 view 接口，填满 20 条评测查询及候选 gold，补覆盖自查与修订记录；把第 1 行原候选换成时间窗内的 `wrong-nebula/sculta`；按检验后的意见把 #13 换成 `AI MATH` → `BV17C4P6CE5f`。

**记忆点**：了解了 `eval_queries` 的作用，对查询词和 gold 给出了确认；也在各信息源的搜索栏里输入相应查询词，检验了 gold 是否合理。

### 2026-12-24 · W2 入门示范教程

**工作进展**：新增 `docs/w2_tutorial.md`，分四关示范 Python 基础、requests、GitHub Search API、字段映射、SQLite 建表/upsert、分页限流和抽查标准。

**记忆点**：

### 2026-12-25 · Python 语法速查

**工作进展**：新增 `docs/python_refresher.md`，按变量、字符串、list、dict、函数、导入、requests/JSON、异常、SQLite 的顺序复习，并附 Java 对照、脚本阅读和 7 条自测。

**记忆点**：

### 2026-12-27 · SQLite 语法速查 HTML

**工作进展**：新增 `docs/sqlite_syntax.html`，把建表、约束、Cursor、PRAGMA 与 INSERT 的语法总结做成可离线打开的响应式网页。

**记忆点**：

### 2026-12-27 · W2 GitHub 单页搜索函数

**工作进展**：新增 `src/fetch/github.py` 的 `build_search_query`、`search_github_page` 和错误类型；新增 6 条离线单测，更新 `requirements.txt` 和 README 状态；用真实 API 成功返回 3 条结果。

**记忆点**：

### 2026-12-27 · 补充 GitHub 抓取层单测

**工作进展**：把 `tests/test_github.py` 从 6 条扩展到 16 条；补充关键词与日期校验、默认请求参数和认证头、token 读取优先级、默认 `requests` 路径、网络异常包装、非 200 文本截断、非法 JSON / 响应结构、分页和超时边界等用例；全部使用 Mock，不访问真实网络。

**记忆点**：

### 2026-12-27 · W2 单页抓取 → 标准化 → SQLite 入库

**工作进展**：新增 `src/clean/github.py`、`src/db.py`；把 `src/main.py` 改为抓一页 GitHub 结果、转成 items 记录并 upsert；新增标准化和数据库单测。

**记忆点**：

### 2026-12-27 · W2 GitHub 多关键词回填

**工作进展**：在 `src/fetch/github.py` 增加 6 个关键词的多页收集与数字 id 去重；在 `src/main.py` 增加时间窗过滤、批量 upsert 和命令行参数；新增 3 条批量抓取单测。

**记忆点**：

### 2026-12-27 · W2 GitHub 抽查报告与收尾

**工作进展**：固定种子抽 20 条回查 GitHub REST API；新增 `docs/w2_report.md`，记录回填配置、531 条入库结果、7/7 GitHub gold 覆盖、20/20 字段与 stars 核对；更新 README 与评测集状态为 W2 完成。

**记忆点**：

### 2026-12-27 · 首次推送到 GitHub

**工作进展**：按新版协作口径对齐 `docs/w2_tutorial.md` 中 `own.md` 的记录方式；将 `main` 推送到公开仓库 https://github.com/TAOTAOSilly/hot-radar ，并设置为跟踪 `origin/main`。`data/`、`.venv/`、`.idea/` 未入库，token 未写入仓库或远程 URL。

**记忆点**：

### 2026-12-28 · 调研相关产品 TrendRadar

**工作进展**：查看 [sansan0/TrendRadar](https://github.com/sansan0/TrendRadar) 的 README 与仓库信息，把定位、实现规模、GPL-3.0 许可证、可借鉴点和与 hot-radar 的区别补入 `docs/references.md`；明确先按原计划做基础检索与评测，之后有余力再学习它。

**记忆点**：
