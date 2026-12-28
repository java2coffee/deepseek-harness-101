# DSH-405 · 项目五：开发并验证一个可安装的插件包

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-405`｜所属模块：模块四 DSH 项目实战｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 把本地插件整理成可安装的 DSH Bundle：清单、配置层、模块入口和版本兼容声明齐备。
- 会用本地路径把 Bundle 安装到隔离 Profile，并通过 `--dump-config` 和真实工具调用验证。
- 能为配置、工具 schema 和错误路径编写基本测试或可复现验证步骤。
- 会验证移除操作，理解“可安装”必须包含升级/回退/兼容性说明，而不只是能加载一次。

## 主要内容

1. 项目定义：将入门示例扩展成 `dsh-greeting-bundle`：提供带配置项的 `greet` 工具，声明最小 DSH 版本范围。
2. 打包：`package.json` 中声明 `main`、`files`、`type`、`dsh.bundle.patch` 和 `engines.dsh`；patch 按包名引用入口。
3. 配置：`Config` schema 与默认值；错误配置应在加载时失败并给出可定位信息；不把密钥写入默认值。
4. 安装验证：在隔离 Profile 使用 `dsh plugin --profile <name> add ./dsh-greeting-bundle`，验证 `--dump-config` 层、工具调用和输出。
5. 版本与兼容：如何确定 `engines.dsh` 的有效范围；不要用强制豁免掩盖不兼容；记录验证过的 DSH 版本。
6. 清理与发布边界：`remove` 验证回退；本教程不发布到 npm、不创建 GitHub 仓库、不提交远程推送。

## 前置条件

- 已完成 `DSH-301` 与 `DSH-302`，能在隔离环境管理 Profile 并加载本地插件。
- 已准备 pnpm、Node.js 以及官方源码/构建环境（以 `DSH-302` 最终验证的路径为准）。

## 实战案例

把问候工具封装为 `dsh-greeting-bundle` 本地包：通过配置 `greeting` 改变输出，用静态检查/测试验证参数与输出 schema；安装到全新测试 Profile，运行工具得到预期结果并检查 `--dump-config` 的层；最后移除并确认配置层消失。保留包内 README 说明支持的 DSH 范围、安装方法和已知限制，不发布到任何远程。

## 技术依据

- `docs/user/develop/basic/publish.zh.md`：Bundle/Profile 清单、安装、分层顺序、版本范围与卸载。
- `docs/user/develop/basic/tool.zh.md`、`config.zh.md`：工具与配置 schema。
- `@deepseek-ai/dsh` README：`dsh plugin`、Profile 与版本兼容性。
- `@deepseek-ai/dsh-official-bundles`、`@deepseek-ai/dsh-plugin-manager` README：Bundle 安装和管理边界。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-bundle-package-structure.png` | 展示最终包目录与关键 manifest/patch 字段，说明一个 Bundle 的三类必要组成 | 对验证过的最终文件截图/标注 | 待制作 |
| `imges/02-install-call-remove.png` | 展示隔离 Profile 的 `--dump-config`、实际工具调用结果以及移除后的配置差异，证明全生命周期 | 按安装→验证→移除顺序实际运行后截图 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- `examples/`：当前仅含 `.gitkeep`，计划放入完整 `dsh-greeting-bundle` 源码/清单、测试、安装验证与卸载说明；不包含发布凭据。
