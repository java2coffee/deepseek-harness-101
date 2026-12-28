# DSH-202 · 命令执行与后台任务：Bash、job_* 与终端工具

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-202`｜所属模块：模块二 DSH 核心功能｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 理解 DSH 中一次命令执行、后台 Job 和持久终端三种能力的区别与联系。
- 会使用 `bash` 的前台/后台模式，以及 `job_list`、`job_output`、`job_kill` 收集和终止任务。
- 知道 `terminal_*` 工具属于可选终端扩展，具体能力以当前 profile 的实际工具列表为准。
- 用日志、退出状态和资源清理结果验收命令任务，不依据“看起来在运行”判断成功。

## 主要内容

1. 一次性命令工具：前台 `bash` 的标准输出、错误输出、退出状态；Windows 上对应的 `pwsh` 方言及平台差异。
2. 后台任务：通过 `run_in_background` 启动长任务，用 `job_list` 查看状态、`job_output` 分页读取、`job_kill` 停止；说明 Job 注册需要当前组合提供 jobs 能力。
3. 持久终端工具：`terminal_open`、`terminal_send`、`terminal_read`、`terminal_signal`、`terminal_close` 等补充交互式场景，属于可选组合，不等同于一次 `bash` 调用。
4. 权限和沙箱：命令在会话工作目录和有效权限模式下执行；提权/审批不是绕过安全边界的默认路径。
5. 失败处理：超时、取消、后台完成通知和输出截断的核对方式；避免重复启动与遗留后台进程。

## 前置条件

- 已完成 `DSH-105`，能在工作区运行测试类命令。
- 可用 Bash 环境或 Windows PowerShell；本章示例脚本以具体验证平台标注为准。

## 实战案例

在示例仓库中让 DSH 前台运行一次短测试，再启动一个持续输出进度的心跳脚本：确认返回 Job id，使用 `job_list`/`job_output` 检查进展，在任务未结束时用 `job_kill` 停止，并记录停止后的状态。正文同时展示取消前后输出，不把“已发送终止请求”误写成“已确认清理”。

## 技术依据

- `docs/tool-catalog.zh.md`：`bash`、`pwsh`、`job_list`、`job_output`、`job_kill` 与 `terminal_*` 工具的差异和条件。
- `@deepseek-ai/dsh-tool-bash`、`@deepseek-ai/dsh-tool-pwsh`、`@deepseek-ai/dsh-tool-jobs`、`@deepseek-ai/dsh-tool-terminal`、`@deepseek-ai/dsh-terminal`、`@deepseek-ai/dsh-terminal-panel` README。
- `@deepseek-ai/dsh-bash-sandbox`、`@deepseek-ai/dsh-sandbox-policy` README：命令执行与沙箱策略关系。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-background-job-start.png` | 展示后台任务启动返回的 Job 标识及 `job_list`/`job_output` 的实时状态，解释如何确认任务正在运行 | 实际执行示例脚本并截图 | 待制作 |
| `imges/02-job-output-and-stop.png` | 展示结束后台任务的调用及随后 Job 结果，说明如何确认停止和收集剩余证据 | 同一测试会话实际捕获后截图 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- `examples/`：当前仅含 `.gitkeep`，计划放入可安全启动和终止的进度脚本、测试与运行说明。
