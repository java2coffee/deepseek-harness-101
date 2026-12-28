# DSH-406 · 项目六：用 Python SDK 将 DSH 接入自动化流水线

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-406`｜所属模块：模块四 DSH 项目实战｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 安装官方 Python SDK，并在隔离 Workspace 与 Harness Home 中运行 `DeepSeekHarness`。
- 理解 SDK 延迟启动并复用 `dsh --profile sdk-minimal` 进程，支持显式 Profile 与 patch。
- 会调用 `run`、会话 ID、上下文中生命周期的基本用法，并读取最终响应。
- 识别 `sdk-minimal` 的能力精简与 `danger-full-access` 风险，用一次性工作区/容器降低影响。

## 主要内容

1. 安装与环境：官方列出的 Python 版本、平台和 Git 前置；安装 `deepseek-harness-sdk`，配置 DeepSeek 兼容 endpoint 凭据。
2. 隔离边界：每次独立任务使用新显式 `dsh_home` 与一次性 workspace；SDK 不会静默读取 `~/.dsh`。
3. 最小程序：导入 `DeepSeekHarness`，指定 provider/model、token 上限、cwd、dsh_home、profile，在上下文管理器中调用 `run(..., session_id=...)` 并读取 `final_response`。
4. `sdk-minimal` 的能力与限制：仅持久 shell/图片读取等精简工具，不含常规文本编辑/子代理/Team；需要扩展时通过受控 profile/patch。
5. 安全：官方文档注明 `sdk-minimal` 使用 `danger-full-access`，因此只能对受信任的隔离示例运行；不要对用户主目录或无备份项目运行。
6. 流水线验收：将 SDK 返回与独立测试/文件检查结合，不把模型文本作为唯一通过条件；记录最终响应、测试结果和会话文件位置。

## 前置条件

- 已完成 `DSH-102` 与 `DSH-301`，理解 Profile 和隔离 Home。
- Python 3.10+、Git、官方列出的受支持平台；可用 DeepSeek 兼容端点与测试凭据。
- 使用一次性示例仓库，不复用包含敏感数据的目录或 Home。

## 实战案例

编写一个 Python 脚本，调用官方 SDK 在一次性 `ledger-demo` 副本上完成一个小任务，打印 `final_response`，并把会话 ID、耗时/结果摘要与独立的测试输出保存为报告。示例以官方文档的用法为基线；若实际 SDK 返回形态或安装步骤与本地验证不一致，应在发布前修正并标注验证版本，不以模拟响应代替真实运行。

## 技术依据

- `docs/user/guide/python-sdk.zh.md`：安装、最小示例、SDK API、隔离 Home、`sdk-minimal` 限制及启用 Team/编辑器的 patch。
- 官方仓库 `python/sdk/README.zh.md` 与 `python/sdk/examples/`（以冻结 commit 为准）：生命周期、结果与示例。
- `docs/architecture.zh.md`：SDK profile 与进程模型。
- `@deepseek-ai/dsh-sdk-preset`、`@deepseek-ai/dsh-sdk-minimal`、`@deepseek-ai/dsh-sdk-app`、`@deepseek-ai/dsh-sdk-protocol`、`@deepseek-ai/dsh-sdk-jsonrpc-server` README：组合能力边界。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-sdk-run-output.png` | 展示真实 Python SDK 脚本调用、`final_response` 与后续独立测试输出，说明 SDK 结果如何验收 | 在隔离环境实际运行后截图，凭据脱敏 | 待制作 |
| `imges/02-sdk-isolated-home.png` | 展示显式 `dsh_home`、`workspace` 目录结构和生成/修改的文件，证明运行边界与可复现性 | 对实际运行后的目录/会话日志局部截图并标注 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- `examples/`：当前仅含 `.gitkeep`，计划放入 Python 调用脚本、隔离 Home/一次性仓库准备说明、结果验收脚本和示例输出说明。
