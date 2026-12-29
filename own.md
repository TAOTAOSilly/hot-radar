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

**记忆点**：学习和阅读了相关的语法。意识到Python,Github Search API及SQL语句都含有大量的知识需要学习。想到或者我们应该把关注点更多放在设计审美和目的上。

### 2026-12-25 · Python 语法速查

**工作进展**：新增 `docs/python_refresher.md`，按变量、字符串、list、dict、函数、导入、requests/JSON、异常、SQLite 的顺序复习，并附 Java 对照、脚本阅读和 7 条自测。

**记忆点**：继续学习，掌握语法知识。

### 2026-12-27 · W2 GitHub 抓取 → 入库 → 验收 → 推送

**工作进展**：完成 W2 GitHub 全链路：新增 `src/fetch/github.py` 的单页搜索、6 个关键词的收集与错误处理，`src/clean/github.py` 字段标准化和 `src/db.py` 的 SQLite upsert；补齐抓取、标准化和数据库单测（W2 时共 24 条）；用真实 API 回填 531 条，新增 `docs/w2_report.md`，固定种子抽 20 条回查 GitHub REST API（20/20 一致、7/7 GitHub gold 在库），并首次推送到公开仓库 https://github.com/TAOTAOSilly/hot-radar 。

**记忆点**：成功实现了单页搜索的功能

为了保障搜索函数可以正确的运行，思考了可能导致错误的情况，并制作了测试用例。个人认为可以从信息的获取（是否能抓取到真实有效的信息）、信息的处理（如何处理空串、如何防止同一个关键词重复、如何实现更新）以及外部的环境问题（网络不可达/超时）。

第一阶段任务的收尾。在这一阶段工作里我们实现了很多进步，完成了对第一个信息源github的信息的成功抓取。同时再一次思考我们的项目期望实现的目标与功能。

一个好的开始，第一次将项目的源文件推送到github上。

### 2026-12-28 · 调研相关产品 TrendRadar

**工作进展**：查看 [sansan0/TrendRadar](https://github.com/sansan0/TrendRadar) 的 README 与仓库信息，把定位、实现规模、GPL-3.0 许可证、可借鉴点和与 hot-radar 的区别补入 `docs/references.md`；明确先按原计划做基础检索与评测，之后有余力再学习它。

**记忆点**：发现这是一个规模非常大、非常成功的项目。并且发现其与本项目目标的异同。我们都希望抓住热点，但是hot radar更强调对小型数据库的维护，并以此实现对近三个月热点的数据的掌握。TrendRadar则更强调时效性和推送性，旨在帮助我们抓住每日的重点。二者有相同之处。在hot radar基础功能完成后我们可能会考虑加入每日抓取及更新、推送功能的实现。

### 2026-12-29 · W3 多来源接入：Hacker News、B站与同源去重

**工作进展**：新增 HN Algolia 抓取层、字段标准化和入库入口；5 个关键词各取前 100 条，按 objectID 去重后 495 条入库，全部在时间窗内，5 条 HN gold 全部在库。更新 `docs/w3_report.md`；随后按 W3 测试意见补强：修复 HN 单页的 1000 条分页上限，新增 `tests/test_main.py` 并扩展 HN 单测，全量 55 条测试通过，结论见 `docs/w3_test_review.md`。之后完成两个 P1：新增 `src/config.py` 统一时间窗、关键词和默认参数；逐条容错跳过坏记录并统计 `invalid`，`ingest_github_page` 也统一过滤；新增一致性/容错测试，全量 61 条通过。之后接入 B站公开视频搜索：12 个查询各取 1 页，使用匿名游客 Cookie、不登录，按 bvid 去重；本轮 221 条全部在窗内，库内 B站 233 条，6 个唯一 B站 gold 在本轮结果中均可复现。完成同源去重 v1 验收并新增 B站、去重测试，全量 73 条通过；20 条评测查询的 gold 全部在库。随后按代码审查修复：B站游客会话严格校验 JSON 结构并在失败时关闭 Session；单页入口限制 page 为 1–50；CLI 在 argparse 阶段校验分页范围、拒绝 B站的 `--per-page`，并兜底转换 `ValueError`；全量 77 条测试通过。

**记忆点**：
