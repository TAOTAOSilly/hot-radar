# schema 初稿（W1，手写）

W1 只定字段，**先不建库**。下面只是候选，删改后形成你自己的版本。

## items

| 字段 | 类型 | 含义 | 备注 |
|---|---|---|---|
|  |  |  |  |

## source_metrics

| 字段 | 类型 | 含义 | 备注 |
|---|---|---|---|
|  |  |  |  |

## eval_queries

| 字段 | 类型 | 含义 | 备注 |
|---|---|---|---|
|  |  |  |  |

## 先想清楚的 3 个问题

1. 跨源怎么算「同一条」？URL 归一化 / 标题相似 / 什么程度才合并？
2. GitHub stars 和 HN points 能直接比吗？不能比的话，分源排序还是归一化？
3. 时间窗怎么存？用 UTC 时间戳还是 ISO 字符串？

## 候选字段（来自计划，待你删改）

`id`、`source`、`title`、`url`、`author`、`published_at`、`fetched_at`、`score`、`comments`、`raw_meta`、`dedupe_key`
