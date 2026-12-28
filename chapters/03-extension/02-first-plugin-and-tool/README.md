# DSH-302 · 插件开发入门：编写并挂载一个自定义工具插件

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-302`｜所属模块：模块三 DSH 扩展与定制｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 理解 DSH/Cordis 插件的基本形态：导出 `apply(ctx)`，通过 `ctx` 注册服务、工具、事件，卸载时自动清理。
- 会用 `inject` 声明依赖，用 `ctx.effect()` 管理需要手工释放的资源。
- 会用 `defineTool` 注册一个带描述、参数、输出 schema 与渲染逻辑的模型可调用工具。
- 理解本地 `--patch` 开发挂载与正式可安装 Bundle 的区别，以及源码运行前置条件。

## 主要内容

1. 插件最小结构：`name` 与 `apply`，函数、对象、类三种形态的初级选择；服务依赖通过 `inject` 就绪。
2. 生命周期与清理：`ctx.on`、`ctx.tools.register`、`ctx.effect` 随插件卸载撤销；异步清理的顺序边界。
3. 工具开发：用 `defineTool` 声明名称、描述、必填参数、输出 schema 与 `output.render`；`execute` 返回规范值。
4. 配置与校验：导出 `Config` schema 及默认值；无效配置应在加载时报错，调参走配置而非硬编码。
5. 权限与安全：工具运行在 DSH 宿主中，不代表绕过审批、沙箱或用户授权；不要在日志/错误中泄漏敏感信息。
6. 挂载与调试：官方开发教程以源码 checkout 的 `pnpm dsh web --patch <overlay>` 为标准路径；工具是否进入模型目录须用实际会话验证。

## 前置条件

- 已完成 `DSH-201` 与 `DSH-301`。
- 按官方文档准备好能够从源码运行 DSH 的检出与依赖（后续冻结 commit 并实测命令）；仅安装 npm 包不视为已满足源码开发前置。
- 能读写 TypeScript/JavaScript，理解基本模块导入和 Node.js 项目。

## 实战案例

依照官方开发指南构建一个 `greet` 工具插件：本地 TypeScript 模块通过 `defineTool` 注册，先用静态问候验证调用链，再加入 `greeting` 配置并重新加载测试。检查工具出现在真实会话中、调用返回符合输出 schema，并记录卸载或移除 overlay 后注册消失的证据。

## 技术依据

- `docs/user/develop/basic/index.zh.md`：最小插件、`apply`、`inject`、自动清理和三种形态。
- `docs/user/develop/basic/tool.zh.md`：`defineTool` 参数、输出 schema 与真实叫用。
- `docs/user/develop/basic/config.zh.md` 与 `docs/user/develop/framework/index.zh.md`：配置 schema、生命周期、HMR 边界。
- `@deepseek-ai/dsh-tools`、`@deepseek-ai/dsh-tool-fs`、`@deepseek-ai/dsh-tool-bash` 等工具包 README 与 `docs/tool-catalog.zh.md`。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-plugin-files-and-registration.png` | 展示示例插件文件、`inject`/`defineTool` 关键段落和 overlay 注册位置，说明代码如何进入组合 | 对最终验证过的示例代码和目录截图/标注 | 待制作 |
| `imges/02-tool-call-result.png` | 展示测试会话中模型实际调用 `greet` 的工具结果，确认扩展不只“加载成功”而是可调用 | 从冻结源码检出启动并实际操作后截图 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- `examples/`：当前仅含 `.gitkeep`，计划放入可运行的 `greet` 插件源码、配置 schema、overlay 和验证步骤。
