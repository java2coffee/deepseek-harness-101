# DSH-303 · Skills 与 Agent 预设：定制可复用流程和会话能力

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-303`｜所属模块：模块三 DSH 扩展与定制｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 理解 DSH 中 Skill 是按需加载的任务指令，Agent 预设是决定会话挂载哪些插件的声明；两者不是同一种扩展。
- 知道本地 Skill 的主要目录、优先级、名称规则和 `SKILL.md` 文件形态。
- 能编写一个项目级 Skill，并验证它只在需要时加载、其内容来自项目而非全局同名项。
- 能查看和选择 Agent 预设，理解修改预设只影响之后创建的 Agent，不改变运行中会话。

## 主要内容

1. Skill 的定位：可被模型或用户调用的任务专项指令；初始只列摘要，正文按需加载，避免把全部指令塞入每次请求。
2. 本地发现：项目 `.dsh/skills`、`.agents/skills` 优先于用户目录与内置来源；支持 `<name>/SKILL.md` 与 `<name>.md`，不支持递归 `**/SKILL.md`。
3. 名称/调用策略：kebab-case 名称；`disable-model-invocation` 与 `user-invocable` frontmatter 对模型/用户入口的控制。
4. 与内置 Skill 的边界：`dsh-doc`、`office` 等随 DSH 提供，项目同名 Skill 可覆盖相应来源；不得把教程写成通用“什么是 Skill”。
5. Agent 预设：YAML 中声明 `id`、`plugins` 等；随附 `standard`、`chat`、`ptc`、`minimal`、`cordis` 等预设示例；每个会话选择预设，修改后仅新 Agent 使用。
6. 在 Web UI 的预设设置中查看默认项与可选预设；自定义声明应先在隔离 Profile 验证，不从现有会话猜测生效范围。

## 前置条件

- 已完成 `DSH-301`，理解 Profile 和 Bundle 的作用。
- 能够在项目目录创建文件，并能在隔离测试环境启动一个会话。

## 实战案例

为示例仓库编写项目级 `release-note-helper` Skill：指导 DSH 根据实际差异生成带来源的变更说明草稿。验证项目 Skill 被目录列出、正文按需加载且不会自动修改文件；随后使用 Web 预设设置查看当前默认预设，并在隔离 Profile 中验证一个最小预设声明（后续编写时给出经实测的 YAML 与比较结果）。不把未经验证的预设加载结果写入教程。

## 技术依据

- `docs/subsystems/skills.zh.md`：来源优先级、名称规则、发现与加载。
- `@deepseek-ai/dsh-skill`、`@deepseek-ai/dsh-skill-filesystem` README：注册表、本地提供方、调用策略。
- `@deepseek-ai/dsh-agent-preset` README：预设声明、子插件、更新仅影响新 Agent。
- `@deepseek-ai/dsh-web-app` README：随附预设、预设设置入口与内置 `dsh-doc`。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-project-skill-load.png` | 展示项目 Skill 的目录/定义及会话中实际加载任务的证据，说明“摘要先出现、正文按需进入” | 隔离示例项目实际调用后截图并标注 | 待制作 |
| `imges/02-agent-preset-settings.png` | 展示预设选择/设置界面与当前默认项，帮助区分 Skill 指令扩展和 Preset 能力组合 | 隔离环境 Web UI 截图 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- `examples/`：当前仅含 `.gitkeep`，计划放入项目级 `SKILL.md` 示例、最小预设声明与验证说明。
