# DeepSeek Harness 101 30 天推广计划

> 计划周期：2026-12-30 至 2027-01-28  
> 状态：方案已准备，未执行任何发布、私信或 Issue/PR 提交  
> 项目：DeepSeek Harness 101（非官方社区教程）  
> 仓库：https://github.com/java2coffee/deepseek-harness-101

## 1. 30 天目标

工作目标，不是结果保证：

- 让 Google 和 Bing 有机会发现项目 GitHub 页面、部分章节和外部引用；
- 让“DeepSeek Harness 中文教程”等查询出现可被引用的中文内容；
- 让 ChatGPT Search 等生成式搜索在回答相关问题时，能够找到一个事实清楚、来源可追溯的项目入口；
- 获得真实的外部技术文章引用或社区资源收录；
- 获得真实的 GitHub 访问与 Star 增长。

当前不具备：

- 教程站点已上线（`main` 分支 `/docs`，2026-12-29 验证），但尚未接入 Search Console、Bing 等统计；
- Google Search Console、Bing Webmaster Tools、ChatGPT Search 的可授权数据未取得；
- 除 GitHub 外的内容平台账号状态未确认；
- 视频尚未制作。

## 2. 先决条件

在对外发布前完成以下检查，任何一项不确定都不进入发布步骤。

| ID | 事项 | 负责人 | 完成标准 |
| --- | --- | --- | --- |
| P0-1 | 确认教程站点 | 维护者 | **已完成（2026-12-29）**：GitHub Pages（`main` 分支 `/docs`）已发布；删除 DSH-105/106 并重建后，首页与 29 个章节页已于 2026-12-30 更新；Step 65 的本地站点已生成 30 个章节页，公开站点待推送后复核 |
| P0-2 | 核对文章和链接 | 维护者 | 逐篇阅读 `articles/`，确认事实、版本边界、非官方声明、GitHub 链接和许可说明；确认没有虚假数据 |
| P0-3 | 确认平台账号 | 维护者 | 确认 CSDN、掘金、博客园、知乎、DEV、Medium 等账号可用；未确认的平台不列入本周发布 |
| P0-4 | 确认官方社区规则 | 维护者 | 重新阅读官方 CONTRIBUTING 与 Discussions 分类；确认教程资源使用 General，不使用 Show Your Plugins! |
| P0-5 | 确认引用机会 | 维护者 | 重新阅读各 Awesome List 的最新 CONTRIBUTING/README；确认项目未被收录、格式和星数无误 |
| P0-6 | 建立监测基线 | 维护者 | 保存 `metrics.csv` 基线；站点已启用，连接 Search Console/Bing Webmaster 并记录权限与数据口径 |

## 3. 第 1 周（2026-12-30 至 2027-01-05）：建立外部入口和基线

### 2026-12-30：站点链接审计与基线确认

- 站点已上线；直接使用站点链接，确认 README、About 和文章链接一致。
- 检查项目 README、About、Topics、许可证和贡献指南是否一致。
- 确认所有文章中的 GitHub 链接可用。

### 2026-12-31：官方社区资源推荐

- 由维护者发布 `community-outreach.md` 中的官方社区文案到 DeepSeek Harness Discussions 的 General 分类。
- 发布前确认：非官方身份、没有夸大、没有请求刷 Star。
- 发布后在 `metrics.csv` 备注记录链接和日期。

### 2027-01-02：提交两个高匹配资源列表

- 向 `awesome-deepseekharness/awesome-deepseek-harness` 提交 Learning & Guides PR，按规则同时更新英文和中文 README。
- 向 `justjavac/free-programming-books-zh_CN` 提交 AI 分类 PR，只添加一条教程入口。
- 两个 PR 都人工提交，不批量发送、不重复提交。

### 2027-01-03：建议 libukai 收录

- 按 `community-outreach.md` 中的 Issue 文案，向 `libukai/awesome-deepseek-harness` 提一条简短建议。
- 等待维护者判断，不在多个 Issue/PR 重复催促。

### 2027-01-04：发布第一篇文章

- 发布 A01《DeepSeek Harness 零基础入门：完整中文学习路线》到已确认账号的中文平台。
- 选择 `CSDN` 或 `掘金` 作为主发平台；另一平台做改写后跨发，不机械复制。
- 文内优先使用站点链接；GitHub 仓库作为源码、示例与证据来源链接。
- 发布后记录标题、URL、平台、时间和账号。

### 2027-01-05：第一周复盘

- 通过 `gh api` 采集 GitHub Stars、Forks、Traffic；更新 `metrics.csv`。
- 如果 Search Console/Bing 已连接，采集收录、曝光、点击；否则保留 `NOT_AVAILABLE`。
- 检查是否出现外部引用或评论；只记录真实数据。

## 4. 第 2 周（2027-01-06 至 2027-01-12）：安装、配置与 Skills

### 2027-01-06：发布 A02

- 发布《DeepSeek Harness 安装与配置教程》到 CSDN 或博客园。
- 标题与摘要按平台改写；保持同一事实口径。

### 2027-01-08：发布 A03

- 发布《DeepSeek Harness Skills 使用指南》到掘金或博客园。
- 确认示例中的目录名、frontmatter 和调用说明与 GitHub 章节一致。

### 2027-01-10：英文项目介绍

- 将 A07 英文介绍提交到 DEV Community；如果使用 Medium，按平台规则设置 canonical 或来源说明。
- 标题、摘要和封面避免与中文文章完全重复。

### 2027-01-12：第二周复盘

- 更新 `metrics.csv`。
- 查看评论与反馈；只回复真实问题，不删除负面但合规的反馈。
- 如果平台提示违规或移除，停止在该平台重复发布，记录原因。

## 5. 第 3 周（2027-01-13 至 2027-01-19）：MCP 与架构

### 2027-01-13：发布 A04

- 发布《DeepSeek Harness MCP 配置与实战》到掘金或 CSDN。
- 重点保留“DSH 是客户端”和“示例不等于真实记忆产品”的边界说明。

### 2027-01-15：发布 A05

- 发布《DeepSeek Harness 技术架构解析》到掘金或博客园。
- 如果使用项目架构图，在图片下方或正文中注明来源和非官方身份。

### 2027-01-17：评估视频制作

- 如果已有录屏与剪辑能力，按 `video-scripts.md` 制作视频一；否则不为了赶进度发布低完成度视频。
- B站/YouTube 仅在账号、录制、字幕和脱敏检查完成后发布。
- 视频简介优先使用站点链接，GitHub 仓库链接作为补充。

### 2027-01-19：第三周复盘

- 更新 `metrics.csv`。
- 检查 GitHub Actions、README 链接和文档检查状态。
- 如果外部收录或引用出现，记录来源 URL，不夸大数量。

## 6. 第 4 周（2027-01-20 至 2027-01-28）：复测与收口

### 2027-01-20：评估剩余资源列表

- 人工核对 `fendouai/awesome-deepseek-harness` 的 Tutorials & Learning 与提交格式；只有确认适用才提交。
- 不向 `wsxiaoys/awesome-ai-coding` 或无关 AI 工具列表强行提交。

### 2027-01-22：内容复用

- 如果已有真实读者问题，整理一篇“读者问题与补充说明”文章；问题必须真实出现，不编造。
- 没有真实问题时，不为了更新频率制造内容。

### 2027-01-26：第四周监测

- 采集 GitHub Stars、Forks、Traffic。
- 检查 Google/Bing 收录（如果已连接数据源）。
- 用固定查询人工检查 ChatGPT Search 是否提及项目；记录查询、日期和结果，不把模型回答当成权威数据。

### 2027-01-28：30 天复盘

- 对比基线：文章发布数、外部引用/收录数、Star、Fork、Traffic、外部引用链接和站点数据。
- 记录哪些渠道有效、哪些平台限制或拒绝、哪些数据仍然 `NOT_AVAILABLE`。
- 只保留有数据支持的下一步动作；没有效果的渠道不自动加大投入。

## 7. 任务分类

### 可以立即执行（已有 GitHub 账号，仍需人工操作）

- 官方社区 General 发布资源推荐文案。
- `awesome-deepseekharness/awesome-deepseek-harness` Learning & Guides PR。
- `justjavac/free-programming-books-zh_CN` AI 分类 PR。
- `libukai/awesome-deepseek-harness` Issue 建议。
- 复查 GitHub README、Topics、链接和 Actions。

### 需要人工授权或人工操作

- 在任何第三方平台创建账号、发布文章或评论；
- 向官方社区发帖或向 Awesome List 提交 PR/Issue；
- 购买域名或配置统计工具（教程站点已启用）；
- 使用维护者身份发布英文文章；
- 制作并发布 B站/YouTube 视频；
- 重新提交被平台退回或需要修改的内容。

### 暂时无法执行

- Google Search Console、Bing Webmaster、ChatGPT Search 的数据采集：当前没有可用授权；
- 教程网站访问量：站点已上线，但尚未接入合法统计，记录为 `NOT_AVAILABLE`；
- B站/YouTube 视频：脚本已准备，视频未制作；
- 未确认账号的平台发布：不能假设账号存在；
- 任何要求“保证收录”“保证引用”的任务：平台结果不可控，不承诺。

## 8. 风险与应对

| 风险 | 应对 |
| --- | --- |
| 站点已上线但尚未被搜索引擎收录 | 提交 sitemap、连接 Search Console/Bing Webmaster；保持站点更新与外部引用，不承诺收录时间 |
| 平台判定营销/导流 | 先发技术干货，项目链接只出现在必要位置；遵守各平台规则；被拒后不换号重复发 |
| 内容与其他平台重复 | 改写开头、摘要与标题；使用 canonical（平台支持时）；不做机械复制 |
| 外部列表拒绝 | 尊重维护者判断；不重复骚扰或换渠道刷存在感 |
| 数据无法取得 | 用 `NOT_AVAILABLE`；不填猜测值；先连接合法数据源 |
| 搜索排名变化 | 不承诺排名；按周记录，按内容质量迭代 |
| Star 增长缓慢 | 不用买量或互赞；优先改进内容、示例和外部引用 |

## 9. 每周固定检查

每周一或计划日期执行：

```bash
cd /Users/jackli/Workspaces/Projects/deepseek-harness-101
gh api repos/java2coffee/deepseek-harness-101 --jq '{stars:.stargazers_count,forks:.forks_count,has_discussions:.has_discussions}'
gh api repos/java2coffee/deepseek-harness-101/traffic/views
gh api repos/java2coffee/deepseek-harness-101/traffic/clones
python3 scripts/check_all.py
```

- 单次 GitHub Traffic 只代表最近 14 天，不能直接当作 30 天总量；
- 克隆数可能包含自动化访问，应与 Star、Fork、外部引用和网站访问一起看；
- 数据源未取得时记录 `NOT_AVAILABLE`，不填写估算值。
