# 数据源（W1）

已定：**GitHub + Hacker News + Reddit**。

每个源请自己补 2 句「我为什么选它」——这也是复试可能问到的。

## 1. GitHub

- 是什么：代码托管 / 开源项目社区
- 可用信号：stars、forks、创建时间、更新时间、语言、topics、description
- 计划怎么拿：GitHub Search API（REST）
- 注意：Trending 页面没有官方历史 API；要回填过去 3 个月，用 Search API。token 和 rate limit 到 W2 再试。
- **我为什么选它**：
  - 
  - 

## 2. Hacker News

- 是什么：Y Combinator 的英文科技 / 创业社区
- 可用信号：points、评论数、时间、URL、标题
- 计划怎么拿：HN Algolia Search API（`search_by_date` / `numericFilters=created_at_i>...`）
- **我为什么选它**：
  - 
  - 

## 3. Reddit

- 是什么：英文论坛，按 subreddit 分社区（如 r/programming、r/MachineLearning）
- 可用信号：score、comments、created_utc、subreddit
- 计划怎么拿：Reddit API（OAuth）；W3 再试
- **我为什么选它**：
  - 
  - 

## 暂不做

- RSS：W6 以后有机会再加，作为中文来源的补充
- 小红书 / 抖音 / 微博 / B站 / 知乎：先不碰

## 到 W2/W3 待确认

- GitHub 要不要 token？
- Reddit 的 OAuth 怎么申请、限流多少？
- 每个源抓什么时间范围、多少个 subreddit / 查询词？
