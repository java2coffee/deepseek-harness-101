# DSH-301 · Profile、Bundle 与插件管理：安装、启用和回退扩展

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-301`｜所属模块：模块三 DSH 扩展与定制｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 区分 Bundle（可安装的配置层）、Profile（由多个 Bundle 层和用户覆盖组成的启动组合）与插件模块。
- 能通过 `dsh plugin` 或 Web 插件页为隔离 Profile 安装、启用、禁用和移除扩展。
- 会使用 `--dump-config` 与版本兼容性信息判断扩展是否真正进入生效配置，而不是只看安装成功。
- 了解 `engines.dsh`、显式版本豁免的风险和回退顺序，不盲目绕过不兼容检查。

## 主要内容

1. Profile 目录的关键文件：带 `dsh.profile.bundles` 的 `package.json` 与用户 `cordis.patch.yml`；随附 profile 由官方模板初始化。
2. Bundle 的 `dsh.bundle` 清单与 patch 文件；Profile 和 Bundle 是不同角色，不能混为一谈。
3. 分层顺序：各 Bundle patch → Profile patch → Home patch → 命令行 `--patch`；后应用层按行覆盖且替换整个 `config`。
4. `dsh plugin --profile <name> ...` 转发给 pnpm；兼容性检查、版本豁免的安全含义，以及移除扩展的命令。
5. Web 插件页/“发现”页签与自定义插件索引的边界；本教程只在隔离测试 Profile 中验证，不推送、不发布索引。
6. 以 `--dump-config` 核对层是否出现、是否被后续层覆盖；记录安装前后差异和回退结果。

## 前置条件

- 已完成 `DSH-102`，能启动 Web UI。
- 管理命令需要可用的 pnpm；示例使用隔离的测试 Profile。
- 已完成或同步查阅 `DSH-101` 中 Profile/Bundle 的定义。

## 实战案例

在隔离测试 Profile 中安装本章 `examples/` 准备的本地 Bundle，先用 `--dump-config` 核对它贡献的层，再启动一个测试会话确认扩展进入运行组合；随后移除该 Bundle，验证层已消失、原有配置未被破坏。整个过程不操作本机已有用户 Profile，不启用版本不兼容的第三方插件。

## 技术依据

- 官方仓库根 `README.zh.md` 与 `@deepseek-ai/dsh` README：启动器、Profile、Bundle 与插件管理入口。
- `docs/user/develop/basic/publish.zh.md`：Bundle/Profile 清单、`dsh plugin add/remove`、分层顺序与验证。
- `@deepseek-ai/dsh-official-bundles` README：随附 profile、可选/实验 bundle 及版本兼容性。
- `docs/user/guide/plugin-market.zh.md` 与 `@deepseek-ai/dsh-plugin-manager` README：插件索引和安装边界。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-plugin-page-state.png` | 展示隔离 Profile 中扩展的启用状态、来源或兼容性提示，说明安装≠启用≠可运行 | 干净测试环境截图 | 待制作 |
| `imges/02-dump-config-layer.png` | 展示 `--dump-config` 中示例 Bundle 的层与相关行，核对配置实际进入启动组合 | 安装/移除前后分别运行命令并截图对比 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- `examples/`：当前仅含 `.gitkeep`，计划放入最小本地 Bundle、安装/验证/移除说明；不依赖任何真实凭据。
