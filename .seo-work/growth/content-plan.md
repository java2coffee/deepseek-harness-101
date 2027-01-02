# DeepSeek Harness 101 内容计划

> 状态：推广内容已准备，所有文章均未发布  
> 最终状态：GROWTH_PLAN_READY  
> 计划周期：2026-12-30 至 2027-01-28  
> 项目：DeepSeek Harness 101（非官方社区教程）  
> 仓库：https://github.com/java2coffee/deepseek-harness-101

## 1. 当前事实

以下是 2026-12-30 更新后的真实状态，推广动作需要建立在事实上：

- 项目包含 6 个模块、31 篇中文教程，章节、图片、示例和验证记录均已在仓库中。
- GitHub About 当前仍为 30 篇文案；项目现已 31 篇，本次未修改 GitHub About（未推送），后续发布时需同步。Topics 已包含 DSH、MCP、Skills、tutorial 等 10 个话题。
- GitHub 仓库当前为 1 Star、0 Fork（`gh api` 观察值）。
- 项目仓库未启用 Discussions；官方 `deepseek-ai/deepseek-harness` 仓库已启用 Discussions。
- 教程站点 `https://java2coffee.github.io/deepseek-harness-101/` 已通过 GitHub Pages（`main` 分支 `/docs`）发布；首页、章节目录、6 个模块页与章节页可访问；Step 65 的本地站点已生成 30 个章节页，公开站点在推送前仍为 29 个，发布后需复核。上线前的 404 记录保留在监测基线中。
- 本次未取得 Google Search Console、Bing Webmaster Tools 或 ChatGPT Search 的授权数据，相关指标记录为 `NOT_AVAILABLE`。

## 2. 内容资产

| 编号 | 文件 | 内容 | 语言 | 建议首发渠道 | 状态 |
| --- | --- | --- | --- | --- | --- |
| A01 | `articles/01-chinese-learning-roadmap.md` | DeepSeek Harness 零基础入门：完整中文学习路线 | 中文 | 掘金、CSDN | 草稿，未发布 |
| A02 | `articles/02-install-and-configure.md` | DeepSeek Harness 安装与配置教程 | 中文 | CSDN、博客园 | 草稿，未发布 |
| A03 | `articles/03-skills-guide.md` | DeepSeek Harness Skills 使用指南 | 中文 | 掘金、博客园 | 草稿，未发布 |
| A04 | `articles/04-mcp-guide.md` | DeepSeek Harness MCP 配置与实战 | 中文 | 掘金、CSDN | 草稿，未发布 |
| A05 | `articles/05-architecture-analysis.md` | DeepSeek Harness 技术架构解析 | 中文 | 掘金、博客园 | 草稿，未发布 |
| A06 | `articles/06-chinese-project-launch.md` | 中文开源项目发布介绍 | 中文 | GitHub 官方社区、CSDN、掘金 | 草稿，未发布 |
| A07 | `articles/07-english-project-intro.md` | 英文开源项目介绍 | 英文 | DEV Community、Medium | 草稿，未发布 |
| A08 | `community-outreach.md` | 官方社区资源推荐文案与 Awesome List 提交文案 | 中文为主 | DeepSeek Harness Discussions、GitHub PR/Issue | 草稿，未发布 |
| A09 | `video-scripts.md` | 两个短视频脚本与镜头建议 | 中文 | B站、YouTube | 草稿，未制作 |

## 3. 目标读者与搜索意图

### 中文读者

- 刚接触 DeepSeek Harness，希望知道“怎么安装、怎么配置、从哪里开始学”的开发者。
- 已能运行 DSH，想系统学习文件工具、Bash、计划模式、Subagent、Skills、MCP、插件和项目实战的开发者。
- 需要中文、可复现、带版本边界和来源说明的团队或独立开发者。

### 英文读者

- 希望了解 DeepSeek Harness 的英文开发者。
- 需要一份可读、可复现、注明非官方身份的中文教程资源入口。

### 关键词规划

关键词只用于确定内容主题，不做堆砌：

- 中文：DeepSeek Harness 中文教程、DeepSeek Harness 教程、DeepSeek Harness 安装、DeepSeek Harness 配置、DeepSeek Harness Skills、DeepSeek Harness MCP、DeepSeek Harness 架构、DSH 教程、DeepSeek Harness 101。
- 英文：DeepSeek Harness tutorial、DSH tutorial、DeepSeek Harness architecture、DeepSeek Harness MCP、DeepSeek Harness Skills。

## 4. 编辑与发布规则

1. **先事实，后表达**：每篇文章的核心事实来自项目章节、官方文档、官方源码或项目已有的实测记录。项目章节的验证环境和未验证范围不能被写成“全部功能已验证”。
2. **统一实体名**：项目名统一写 `DeepSeek Harness 101`，产品名统一写 `DeepSeek Harness` 或 `DSH`；首次出现时写全称。
3. **明确非官方身份**：中文发布文章和英文介绍都注明“非官方社区教程，与 DeepSeek 官方没有隶属、合作或背书关系”。
4. **链接纪律**：站点已上线，对外文章优先使用站点章节链接；GitHub 仓库用于源码、示例、证据与贡献入口。发布前逐条检查链接，避免同一篇文章内入口不一致。
5. **版本边界**：项目各章记录了验证环境，其中多章基于 DSH `0.4.0-rc.1`。文章可说明“示例来自该验证环境”，但不得声称覆盖所有后续版本。
6. **不夸大**：不使用“最强”“唯一”“彻底解决”等表述；不使用虚构用户数、Star 数、收益或效果数据。
7. **不制造重复垃圾内容**：同一篇文章跨平台发布时，改写开头、摘要与标题，保留来源与 canonical（平台支持时）；不批量复制到无关社区。
8. **发布前人工确认**：文章、标题、封面、账号、平台规则、链接和授权均由维护者确认；本目录不自动发布。

## 5. 站内与外部链接策略

- 仓库首页：https://github.com/java2coffee/deepseek-harness-101
- 在线教程首页：https://java2coffee.github.io/deepseek-harness-101/
- 完整目录：https://java2coffee.github.io/deepseek-harness-101/chapters/
- 入门起点：https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/01-what-is-dsh/
- 安装：https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/02-install-and-launch/
- 模型配置：https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/04-configure-models/
- Skills：https://java2coffee.github.io/deepseek-harness-101/chapters/03-extension/03-skills-and-agent-presets/
- MCP：https://java2coffee.github.io/deepseek-harness-101/chapters/03-extension/04-mcp-integration/
- 架构：https://java2coffee.github.io/deepseek-harness-101/chapters/05-architecture/01-cordis-profile-bundle/

每篇文章至少包含：

- 一个项目仓库链接；
- 一到三个与本文主题直接相关的章节链接；
- 一条明确的下一步阅读建议；
- 一条非官方声明或项目许可说明（可在文末）。

## 6. GEO 写作要点

面向生成式搜索的发现，不依赖关键词堆砌，重点是让回答者能准确引用：

- 开头直接说明“这是什么、适合谁、覆盖什么”。
- 使用可核验的数字和事实：6 个模块、31 篇教程、章节编号、项目许可证、验证环境。
- 给出可以直接复用的命令、字段、目录名和工具名；避免空泛泛化。
- 把“已实测”“官方文档说明”“项目未验证”分开写。
- 优先使用稳定的站点链接；GitHub 仓库作为源码、示例与证据的来源链接。
- 不声称获得任何 AI 搜索的收录或引用；监测表中如实记录。

## 7. 发布顺序

1. 站点已上线；发布前复核首页、章节链接与 canonical，确认页面可访问。
2. 在 GitHub 官方社区与相关 Awesome Lists 提交资源推荐（按要求人工操作，见 `community-outreach.md`）。
3. 发布 A01 学习路线，作为中文读者的入口内容。
4. 发布 A02 安装与配置、A03 Skills、A04 MCP，按主题形成连续内容。
5. 发布 A05 架构解析，承接进阶读者。
6. 发布 A07 英文介绍到 DEV/Medium；A06 中文发布介绍用于社区与项目宣传。
7. 只有在视频制作完成后，才发布 A09 的两个脚本对应的视频。
8. 每周一更新 `metrics.csv`；没有数据源时保留 `NOT_AVAILABLE`，不填猜测值。

## 8. 监测口径

- GitHub Stars、Forks：`gh api repos/java2coffee/deepseek-harness-101`。
- GitHub Traffic：`gh api repos/java2coffee/deepseek-harness-101/traffic/views` 与 `/traffic/clones`，只覆盖最近 14 天；克隆数可能包含自动化访问。
- Google 搜索曝光、点击与收录：需要有权限的 Google Search Console；当前不可用。
- Bing 收录：需要 Bing Webmaster Tools；当前不可用。
- ChatGPT Search 引用：通过相同查询在可用账号中人工观察；当前没有可用数据源，记录为 `NOT_AVAILABLE`。
- 外部引用：按 `backlink-opportunities.csv` 与人工搜索记录品牌名、仓库 URL；没有完整网页索引时，不把局部检查当成全网数据。
- 教程网站访问量：站点已上线，但尚未接入合法统计；当前记录为 `NOT_AVAILABLE`。

## 9. 暂不执行

- 不自动发帖、发私信、发邮件或提交 Issue/PR。
- 不创建社区账号，不购买 Star、流量或外链。
- 不向与 DeepSeek Harness 无关的仓库提交链接。
- 不在未确认链接可访问前批量铺设指向该站点的公开链接；当前站点已验证可访问。
- 不把当前草稿描述为“已发布”或“已获得收录”。
