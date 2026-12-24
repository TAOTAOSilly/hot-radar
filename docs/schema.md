# schema 初稿（W1，手写）

W1 只定字段，**先不建库**。下面只是候选，删改后形成你自己的版本。

## items

| 字段 | 类型 | 含义 | 备注 |
|---|---|---|---|
|  id|  INTEGER|  每行的内部编号|  自增|
|  source  |   TEXT        |      信息的来源          | github/hackernews /bilibili     |
|  source_id  |    TEXT     |      信息源中的编号      |     GitHub 仓库名 / HN objectID / B站 BV号 |
| title   |   TEXT      |         标题       |      |
|  url       |     TEXT         |      原文链接               |      |
|  published_at       |      INTEGER         |       发布时间             |   Unix 时间戳（UTC 秒）   |
|      score               |      INTEGER                |       各源自己的热度值                     |   stars / points / 播放量                        |
|    dedupe_key                      |        TEXT                      |      去重用的键                                      |                                                  先留字段，规则后面定 |

## source_metrics

| 字段 | 类型 | 含义 | 备注 |
|---|---|---|---|
|  |  |  |  |

## eval_queries

| 字段 | 类型 | 含义 | 备注 |
|---|---|---|---|
|  |  |  |  |

## 三个问题的回答（W1）

1. **跨源去重**：W1 先不做跨源合并；先保证同一个源里不重复（`source` + `source_id`）。
2. **热度比较**：不能直接比较；`score` 先存各源原始热度，排序时先分源，后面再归一化。
3. **发布时间**：存 UTC 的 Unix 时间戳（秒，`INTEGER`）。整数方便程序比较，也能排除时区干扰；HN 的 `created_at_i`、B站的 `pubdate` 本来就是 UTC 秒，GitHub 的 ISO 时间抓回来时转一下。

## 候选字段（来自计划，待你删改）

`id`、`source`、`title`、`url`、`author`、`published_at`、`fetched_at`、`score`、`comments`、`raw_meta`、`dedupe_key`
