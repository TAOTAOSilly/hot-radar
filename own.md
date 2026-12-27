# own.md

每次 AI 写完 / 改完，记 3 行：

- 它做了什么：
- 我改了什么：
- 我怎么验证：

## 记录

### 2026-12-23 · W1 仓库骨架（AI 搭）

- 它做了什么：创建了目录、README、.gitignore、docs 占位模板、空包 `__init__.py` 和 `src/main.py` 占位。
- 我改了什么：阅读参考项目的 README 文件，了解了前辈的思路与功能，对信息源进行了调整。
- 我怎么验证：完成了github仓库的创建，完善了README的相关内容。

### 2026-12-24 · W1 评测集（AI 查证并填写，用户授权）

- 它做了什么：查 GitHub Search API、HN Algolia、B站 view 接口，填满 20 条评测查询及候选 gold，补覆盖自查与修订记录；把第 1 行原候选换成时间窗内的 `wrong-nebula/sculta`；按用户检验后的意见把 #13 换成 `AI MATH` → `BV17C4P6CE5f`；将 README 状态更新为 W1 文档阶段完成。
- 我改了什么：了解并学习的eval_queries的作用，对查询词和Gold给出确认。
- 我怎么验证：在各信息源的搜索栏中，输入了相应的查询词，检验了Gold是否合理。

### 2026-12-24 · W2 入门示范教程（AI 写）

- 它做了什么：新增 `docs/w2_tutorial.md`，分四关示范 Python 基础、requests、GitHub Search API、字段映射、SQLite 建表/upsert、分页限流和抽查标准。
- 我改了什么：待我补
- 我怎么验证：待我补

### 2026-12-25 · Python 语法速查（AI 写，应我要求）

- 它做了什么：新增 `docs/python_refresher.md`，按变量、字符串、list、dict、函数、导入、requests/JSON、异常、SQLite 的顺序复习，并附 Java 对照、脚本阅读和 7 条自测。
- 我改了什么：待我补
- 我怎么验证：待我补

### 2026-12-27 · SQLite 语法速查 HTML（AI 写）

- 它做了什么：新增 `docs/sqlite_syntax.html`，把建表、约束、Cursor、PRAGMA 与 INSERT 的语法总结做成可离线打开的响应式网页。
- 我改了什么：待我补
- 我怎么验证：待我补

### 2026-12-27 · W2 GitHub 单页搜索函数（AI 写）

- 它做了什么：新增 `src/fetch/github.py` 的 `build_search_query`、`search_github_page` 和错误类型；新增 6 条离线单测，更新 `requirements.txt` 和 README 状态；用真实 API 成功返回 3 条结果。
- 我改了什么：待我补
- 我怎么验证：待我补

### 2026-12-27 · 补充 GitHub 抓取层单测（AI 写）

- 它做了什么：把 `tests/test_github.py` 从 6 条扩展到 16 条；补充关键词与日期校验、默认请求参数和认证头、token 读取优先级、默认 `requests` 路径、网络异常包装、非 200 文本截断、非法 JSON / 响应结构、分页和超时边界等用例；全部使用 Mock，不访问真实网络。
- 我改了什么：待我补
- 我怎么验证：结合在 `hot-radar` 下运行 `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`，16 条测试全部通过。

### 2026-12-27 · W2 单页抓取 → 标准化 → SQLite 入库（AI 写）

- 它做了什么：新增 `src/clean/github.py`、`src/db.py`；把 `src/main.py` 改为抓一页 GitHub 结果、转成 items 记录并 upsert；新增标准化和数据库单测；更新 README 状态与协作规则。
- 我改了什么：待我补
- 我怎么验证：21 条单测通过；连续两次运行 `python -m src.main`，数据库 GitHub 行数保持 3，中文、URL、时间戳等字段可查。

### 2026-12-27 · W2 GitHub 多关键词回填（AI 写）

- 它做了什么：在 `src/fetch/github.py` 增加 6 个关键词的多页收集与数字 id 去重；在 `src/main.py` 增加时间窗过滤、批量 upsert 和命令行参数；新增 3 条批量抓取单测。
- 我改了什么：待我补
- 我怎么验证：24 条单测通过；`python -m src.main` 返回 raw_unique 533、in_window 531、out_of_window 2、github_rows 531；无重复 source_id，7 条 GitHub gold 全部在库。

### 2026-12-27 · W2 GitHub 抽查报告与收尾（AI 写）

- 它做了什么：固定种子抽 20 条回查 GitHub REST API；新增 `docs/w2_report.md`，记录回填配置、531 条入库结果、7/7 GitHub gold 覆盖、20/20 字段与 stars 核对；更新 README 与评测集状态为 W2 完成。
- 我改了什么：待我补
- 我怎么验证：20 条样本 HTTP 200 且 source_id、title、url、description、published_at、score 全一致；抽查时 GitHub 剩余额度足够，未超限。
