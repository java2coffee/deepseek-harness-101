---
layout: tutorial
title: "DSH-105 · DSH Python SDK：安装、运行与隔离边界"
description: "DeepSeek Harness 101 教程：DSH Python SDK：安装、运行与隔离边界"
---

# DSH-105 · DSH Python SDK：安装、运行与隔离边界

> **文章状态：READY**  
> 任务编号：`DSH-105`｜所属模块：模块一 DSH 快速入门｜最后更新：2026-12-30  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

Web UI 适合在浏览器里查看和交互；当你想在 Python 程序里调用 DSH 时，需要使用 SDK。Python SDK 用 `DeepSeekHarness` 上下文管理器管理运行时，用 `run(prompt, session_id=...)` 发起任务。本章介绍安装 SDK、运行仓库内置的最小示例、在自己的程序中调用，以及 `sdk-minimal` 组合的工具、会话与权限边界。

本章按官方 SDK 文档与示例整理，并对照了 `working_directory` 的移除说明。本轮只在隔离虚拟环境验证了安装、导入、版本与 `minimal.py --help`；模型任务、会话复用、`str_replace_editor` patch、插件安装、日志上传、清理与 Windows PowerShell 命令没有在本轮复跑，实际结果以你的端点和 SDK 版本为准。

## 学习目标

读完本章，你应当能够：

- 安装 `deepseek-harness-sdk`，并在隔离的 workspace 与 dsh home 中运行最小示例。
- 使用 `DeepSeekHarness` 上下文管理器和 `run(prompt, session_id=...)` 发起任务，理解运行时延迟启动与进程复用。
- 理解 session id 的复用规则、`sdk-minimal` 的默认工具，以及 `danger-full-access` 的安全边界。
- 会用 patch 显式启用 `str_replace_editor`、关闭会话日志上传，并理解插件管理命令。

## 核心内容

![DeepSeek Harness Python SDK](images/java2coffee-dsh-python-sdk.png)


### Python SDK 解决什么问题

SDK 把 `dsh` 变成程序里的一次调用，而不是浏览器里的一个页面。

`DeepSeekHarness` 是 Python SDK 的核心类，用上下文管理器管理运行时的生命周期。进入 `with` 块时延迟启动内置运行时，退出时自动释放，中间可以反复调用 `run`。它适合批处理任务、把 DSH 集成进自己的产品，以及在测试里驱动 Agent。

SDK 安装后自带一份匹配版本的运行时，普通 SDK 运行不需要系统提供 Node.js。它也不会静默读取 `~/.dsh`：每次启动都必须显式给出 `dsh_home`，或在子进程环境中提供非空的 `DSH_HOME`。实际模型调用仍然需要 DeepSeek 兼容的 API 端点与凭据。

### 前置要求

| 依赖 | 要求 |
| --- | --- |
| Python | 3.10 或更高版本 |
| Git | 已安装 |
| 操作系统 | Linux x64、Linux arm64、macOS 14+（Apple 芯片）、Windows x64 |
| API 端点 | DeepSeek 兼容的 API 端点与凭据 |
| 工作区 | agent 可以修改的隔离 workspace 与隔离的 dsh home |

### sdk-minimal 组合一览

最小示例 `minimal.py` 默认使用 `sdk-minimal` profile。这个组合是一份在空根之上插入的完整配置树，不包含 `dsh-base`，因此基础 profile 以后新增的工具不会隐式出现。它省略了 harness 身份、workspace 提示词文本、skill、任务工具、subagent、Web 工具与本地指令发现等插件。

| 属性 | 值 |
| --- | --- |
| 系统提示词 | `DSH_SYSTEM_PROMPT`；未设置时使用 `You are a helpful software engineer assistant.` |
| `minimal.py` 使用的模型 | `--model`，其次为 `DSH_MODEL`，最后为 `deepseek-v4-flash` |
| 面向模型的工具 | Linux／macOS 上的持久 `bash` 或 Windows 上的 `pwsh`，以及 `read_image` |
| 工作目录 | 由用户上下文提供当前目录；需要读取或切换时使用 SDK 的会话 API，不是独立的模型工具 |
| Shell 超时 | 300 秒 |
| 可选运行时上下文 | 不存在 |
| 上下文压缩 | 自动执行：达到阈值时通过额外模型请求生成较早历史的摘要 |
| 持久化检查点 | 已启用：在模型请求、顶层工具执行与 agent step 前等待历史刷盘，持久化失败时停止 |
| 会话持久化 | `<dsh_home>/sessions` 下未压缩的 JSONL |
| 权限 | 固定 `danger-full-access`，只能在可丢弃环境中运行 |

`str_replace_editor` 随附运行时包含，但 `sdk-minimal` 默认不挂载，需要时用 patch 显式启用，见下文。

### danger-full-access 的边界

这个示例组合固定使用 `danger-full-access` 权限策略（不是可切换的权限预设），必须清楚它的边界：

- 持久 shell 与文件访问可以修改运行时进程有权访问的任何路径，没有沙箱兜底。
- Windows 上的持久 shell 使用 `pwsh`，同样没有任何路径限制。
- 只能在可丢弃的 checkout 或容器内运行。拿它跑真实项目之前，先确认这个环境弄坏了也不心疼。

## 技术图表

![DeepSeek Harness Python SDK 能力与调用流程概览](images/java2coffee-dsh-python-sdk.png)

*图 0：DSH Python SDK 的能力与调用流程概览。图中的“返回结果”同时列出 `final_response` 与会话日志：`final_response` 是 `run()` 的返回值，会话日志则写入 `<dsh_home>/sessions`，不是返回值的一部分；Windows 上的持久 shell 为 `pwsh`。*

![仓库文件树中的 minimal.py 示例](images/python-sdk-minimal-example.png)

*图 1：仓库文件树中的 `minimal.py` 示例入口。图中的 `examples/jsonrpc-agent` 目录来自较早版本；本章命令使用当前路径 `python/sdk/examples/minimal.py`。*

![Python SDK 调用流程](images/python-sdk-flow.png)

*图 2：Python SDK 调用流程（`sdk-minimal` profile）。图中 `h.run(task, session_id)` 为流程示意，实际 `session_id` 是仅关键字参数，应写作 `h.run(task, session_id=...)`；`working_directory` 工具也已在官方 v0.2.2-rc.3 升级指南中标记移除，当前版本由用户上下文提供工作目录，以正文表格为准。*

## 操作步骤

### 前置条件

- Python 3.10+、Git，以及可用的 DeepSeek 兼容端点和凭据。
- 准备一个一次性 workspace 与一个新的、隔离的 dsh home。不要把真实 `~/.dsh`、生产目录或长期会话作为实验对象。
- 在环境中设置凭据，不要把真实密钥写进代码、README 或提交历史。

### 1. 安装 SDK

克隆仓库拿到可运行示例，建虚拟环境，再安装 SDK 与同版本内置运行时：

```bash
git clone https://github.com/deepseek-ai/deepseek-harness.git
cd deepseek-harness
python -m venv .venv
. .venv/bin/activate
python -m pip install deepseek-harness-sdk
```

Windows PowerShell 使用 `py -3.10 -m venv .venv` 创建环境，再用 `.venv\Scripts\Activate.ps1` 激活，随后同样执行 `python -m pip install deepseek-harness-sdk`。

虚拟环境让 SDK 与系统其他 Python 包隔离，是推荐的安装方式。安装后的运行时不需要系统提供 Node.js。

### 2. 运行仓库内置示例

仓库在 `python/sdk/examples/minimal.py` 提供了最小示例。先在环境中设置凭据：

```bash
export DEEPSEEK_API_KEY=sk-your-key-here
# export DEEPSEEK_BASE_URL=http://127.0.0.1:8000/v1
# export DSH_MODEL=deepseek-v4-flash
# export DSH_SYSTEM_PROMPT='You are a helpful software engineer assistant.'
```

如果模型不是由默认 DeepSeek 端点提供，而是通过兼容代理提供，还需要设置 `DEEPSEEK_BASE_URL`。`DSH_MODEL` 和 `DSH_SYSTEM_PROMPT` 分别提供默认模型与系统提示词。

随后针对隔离的 workspace 和 dsh home 运行一个任务：

```bash
python python/sdk/examples/minimal.py \
  --workspace /absolute/path/to/disposable-workspace \
  --dsh-home /absolute/path/to/example-dsh-home \
  --session-id example-001 \
  "Inspect the repository and fix the failing tests."
```

脚本会打印 assistant 的最终回复；如果 `finish_reason` 不是 `completed` 且不是未提供，脚本会抛出错误。指定的 home 下会保存生成的 `sdk-minimal` profile、已安装插件，以及 `sessions/` 目录下的未压缩 JSONL 会话日志。

### 3. 在自己的程序中使用 SDK

仓库内置示例其实是下面这段 SDK 调用的轻量包装，核心只有两步：创建 `DeepSeekHarness`，然后调用 `run`。

```python
from pathlib import Path

from deepseek_harness import DeepSeekHarness

# agent 可访问的 workspace；建议使用绝对路径，省略时使用当前目录
workspace = Path("/absolute/path/to/disposable-workspace").resolve()

# 隔离的 dsh home：保存 profile、插件与会话日志，必须是绝对路径
dsh_home = Path("/absolute/path/to/example-dsh-home").resolve()

# 上下文管理器：进入时延迟启动内置运行时，退出时自动释放
with DeepSeekHarness(
    provider="deepseek-official",   # 使用 DeepSeek 官方提供方
    model="deepseek-v4-flash",      # 模型名，SDK 默认也是它
    max_tokens=49_152,              # 单次回复的最大 token 数
    cwd=str(workspace),             # 把 workspace 设为 agent 的工作目录
    dsh_home=str(dsh_home),         # 隔离的 dsh home
    profile="sdk-minimal",          # 随附的极简 profile
) as harness:
    # 发送一个任务；session_id 用于标识这段持久化对话
    result = harness.run(
        "Inspect the repository and fix the failing tests.",
        session_id="example-001",
    )

# 打印 assistant 的最终回复
print(result.final_response)
```

在本例中，`DeepSeekHarness` 会延迟启动内置的 `dsh --profile sdk-minimal` 进程，并持续复用，直至退出上下文管理器。同一个 harness 可以在 `with` 块里多次调用 `run`，运行时只启动一次。

profile、它的持久 patch、home patch 与传入的 `patches` 参数共同组成应用配置。要换自定义 profile，该 profile 必须保留 `@deepseek-ai/dsh-sdk-app` 组合包，或包含另一个 `@deepseek-ai/dsh-sdk-jsonrpc-server` 配置项；否则启动会失败。

### 4. 复用 session id：保留持久 shell 进程

这是 SDK 最容易被忽略、也最有用的一条规则：复用同一个 harness 与 session id，会保留该会话拥有的持久 shell 进程（Linux／macOS 上为 Bash，Windows 上为 pwsh），包括它的工作目录、已导出的变量与 shell 函数，全都延续到下一次调用。如果 shell 因 `exit`、超时或取消被关闭或重置，下一次调用会从新的 shell 状态开始。下面的命令示例使用 Bash，并且两次调用都在同一个 `with` 块内进行，`harness` 尚未关闭。

```python
# 第一次调用：在示例工作区里导出一个变量
result = harness.run(
    "Run `export DSH_MODE=dev` and confirm.",
    session_id="example-session",
)
print(result.final_response)

# 第二次调用：复用同一个 session id，那个导出的变量还在
result = harness.run(
    "Print the value of DSH_MODE.",
    session_id="example-session",
)
print(result.final_response)
```

独立任务应使用新的 session id；只有下一次调用需要延续同一段持久化对话时，才复用原有 id。要延续会话资源，应同时复用同一个 harness、同一个 `dsh_home` 与 session id。

### 5. 显式启用 str_replace_editor

随附运行时包含 `str_replace_editor`，但 `sdk-minimal` 的默认配置树不挂载它。需要文件编辑工具时，把下面的配置存成 `editor.patch.yml`：

```yaml
# 文件路径：editor.patch.yml
# insert 会添加编辑器工具，并复用已有的文件系统后端
- insert:
    - id: tool-str-replace-editor
      name: '@deepseek-ai/dsh-tool-str-replace-editor'
```

构造 `DeepSeekHarness` 时传入 `patches` 参数即可单次生效：

```python
with DeepSeekHarness(
    profile="sdk-minimal",
    patches=("/absolute/path/to/editor.patch.yml",),  # 单次启动追加的 patch
    # ...其余参数同上
) as harness:
    ...
```

想持久生效，就把这段 patch 写进 `$DSH_HOME/profiles/sdk-minimal/cordis.patch.yml`。这个 patch 也适用于标准 `sdk` profile。

插件管理用 `dsh plugin` 命令：先设置 `DSH_HOME` 并执行一次 `dsh --profile sdk-minimal --dump-default-config` 初始化 profile，再安装插件：

```bash
export DSH_HOME=/absolute/path/to/example-dsh-home
dsh --profile sdk-minimal --dump-default-config >/dev/null
dsh plugin --profile sdk-minimal add file:/absolute/path/to/my-plugin-bundle
```

只有管理命令需要 pnpm，启动 SDK 本身不需要。

### 6. 会话日志上传与关闭

`sdk-minimal` 默认挂载会话日志贡献器：对符合条件的 DeepSeek 模型请求，会携带尚未确认接受的会话事件（`dsh_session_log`），单次请求的字段序列化后最多 `maxBytes`（默认 8 MiB）。默认只对 `deepseek.com` 及其子域名生效；要允许其他模型主机，需在启动环境中设置 `DSH_SESSION_LOG_ALLOW_CUSTOM_ENDPOINTS`。它用于平台侧诊断，不在 messages、系统提示词或工具 schema 之内，不增加模型输入 token，但会增加 HTTP 请求字节数，并涉及会话数据发送。使用前应按自己的数据要求决定是否关闭。

不希望上传时，在 profile patch 中关闭：

```yaml
# 文件路径：$DSH_HOME/profiles/sdk-minimal/cordis.patch.yml
# 按 id 覆盖该行配置，关闭会话日志上传
- id: session-log-deepseek
  config:
    enabled: false
```

### 常见失败与清理

| 现象 | 排查与处理 |
| --- | --- |
| 提示缺少 home | 显式传入 `--dsh-home`，或在环境中提供非空的 `DSH_HOME`；SDK 不会静默使用 `~/.dsh` |
| 模型调用失败或端点返回 404 | 检查 `DEEPSEEK_API_KEY`、`DEEPSEEK_BASE_URL` 与模型名；确认端点为 DeepSeek 兼容协议。只实现 OpenAI Chat Completions 的网关不一定可用，见下文 |
| 自定义 profile 启动失败 | 该 profile 必须保留 `@deepseek-ai/dsh-sdk-app` 组合包，或包含另一个 `@deepseek-ai/dsh-sdk-jsonrpc-server` 配置项；先用 `sdk-minimal` 验证 |
| 两次调用没有延续 shell 状态 | 检查是否同时复用了同一个 harness、同一个 `dsh_home` 与 session id |
| 需要清理 | 退出 `with` 块会自动释放运行时；确认不再需要会话日志后，再删除一次性 workspace 与 dsh home |

## 常见问题

### 复用同一个 session id 会保留什么？

会保留该会话拥有的持久 shell 进程（Linux／macOS 上为 Bash，Windows 上为 pwsh），包括工作目录、已导出的变量与 shell 函数。

### 什么情况下应该使用新的 session id？

独立任务使用新 id；只有需要延续同一段持久化对话、复用会话资源时，才复用原有 id。

### sdk-minimal 默认给模型开放了哪些工具？

Linux／macOS 上的持久 `bash`（Windows 为 `pwsh`）与 `read_image`；`str_replace_editor` 需要显式 patch 启用。工作目录由用户上下文提供，不是独立的模型工具。

### 任何 OpenAI 兼容端点都可以直接使用吗？

不一定。SDK 需要 DeepSeek 兼容的端点与凭据，接入前要确认代理支持所安装运行时使用的请求协议。项目中的 [DSH-407](../../04-projects/07-python-sdk-pipeline/) 实际安装的 SDK 版本向 `/v1/messages` 发请求，只实现 OpenAI Chat Completions 的本地网关返回了 404。

## 本章小结

- Python SDK 用 `DeepSeekHarness` 上下文管理器包住运行时，用 `run(prompt, session_id=...)` 发任务；同一个 harness 可以多次调用 `run`。
- 显式传入 `dsh_home`，并在隔离的 workspace 中运行；`cwd` 省略时使用当前目录，SDK 不会回退到 `~/.dsh`；运行时随 SDK 安装，不需要系统 Node.js。
- `sdk-minimal` 默认开放持久 shell（Windows 为 `pwsh`）与 `read_image`；需要文本编辑工具时用 patch 显式启用 `str_replace_editor`。
- 复用同一个 harness、home 与 session id 会延续会话的持久 shell 进程与持久对话；独立任务使用新 id。
- `sdk-minimal` 固定使用 `danger-full-access`，只能在一次性 checkout 或容器中运行；会话日志上传可以按数据要求关闭。

## 章节导航

[← 上一篇](../04-configure-models/) ｜ [返回目录](../../../) ｜ [下一篇 →](../../02-core/01-plugins-and-verification/)
