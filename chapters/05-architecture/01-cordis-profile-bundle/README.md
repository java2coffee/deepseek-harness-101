# DSH-501 · 整体架构：Cordis 插件树、Profile 与 Bundle

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-501`｜所属模块：模块五 DSH 技术架构与源码分析｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 从源码架构理解“一切皆插件”：模型适配器、工具注册表、会话日志和 Agent Loop 都是可替换的插件。
- 理解 Profile、Bundle、patch 层与最终运行配置的关系。
- 能说出 DSH 核心包（Session、System Prompt、Tools、Agent、Agent Loop、LLM 等）的职责与对应 `ctx` 服务。
- 会通过实际配置导出核对“哪些插件/行最终生效”，而不是只读单个 YAML 文件。

## 主要内容

1. Cordis 作为底层框架：共享上下文、服务、事件和可逆副作用；插件卸载会撤销其注册。
2. 运行中的 DSH 是由 Profile 按层组合的插件树；Profile 放在 Harness Home，保存组合包清单与用户 patch；Bundle 是可分发配置层。
3. 分层与覆盖语义：先 Bundle 再 Profile 用户层，再 Home 层与命令 line overlay；后续行覆盖并替换整个 `config`。
4. 核心包地图：`core/session`、`session-store`、`system-prompt`、`core/tools`、`core/agent`、`agent-loop`、`core/scope`、`llm/llm` 的职责；如何从能力需求找到承载它的包。
5. 桌面端与 CLI 共用核心、各有入口和 Profile 载体；阅读源码时先确认版本、入口和实际组合。

## 前置条件

- 已完成 `DSH-301` 与 `DSH-302`，理解 Profile/Bundle 和插件 `apply`。
- 能阅读 TypeScript/JavaScript 和 YAML；使用冻结版本的官方源码检出只读分析。

## 实战案例

在隔离测试 Profile 中对比 `dsh --profile <test-profile> --dump-default-config` 与 `--dump-config`，选择一个实际插件行（例如工具相关条目）追到其所属 Bundle 与源码包；再用 `rg`/仪表化阅读核对它注册的 `ctx` 服务。输出一张“配置层 → 插件包 → 服务/工具”的映射图与真实命令输出，不修改用户正在使用的 Profile。

## 技术依据

- `docs/architecture.zh.md`：Cordis、Profile 与组合包、核心包、事件、能力 seam。
- `docs/cordis-primer.zh.md` 与 `docs/user/develop/framework/index.zh.md`：上下文、服务和生命周期。
- `docs/user/develop/basic/publish.zh.md`：层顺序、覆盖语义与 `--dump-config` 验证。
- `@deepseek-ai/dsh`、`@deepseek-ai/dsh-official-bundles`、`@deepseek-ai/dsh-web-app` README。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-layer-and-plugin-tree.png` | 以实际分层顺序展示 Profile、Bundle、用户 patch 与插件树的对应关系，并标注核心服务所在层 | 根据架构文档与真实导出的配置绘制，标注来源 | 待制作 |
| `imges/02-dump-config-annotation.png` | 展示真实 `--dump-config` 中某一插件行的来源、覆盖与生效位置，训练读者看最终组合 | 隔离 Profile 运行后截取并标注 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- 不设置独立 `examples/`：本章的验证材料是官方源码与配置文件导出，正文内展示可复现命令和源码定位，不维护额外示例程序。
