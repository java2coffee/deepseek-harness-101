---
layout: tutorial
title: "DSH-407 · 项目七：用 Python SDK 将 DSH 接入自动化流水线"
description: "DeepSeek Harness 101 教程：项目七：用 Python SDK 将 DSH 接入自动化流水线"
---

# DSH-407 · 项目七：用 Python SDK 将 DSH 接入自动化流水线

> **文章状态：READY**  
> 任务编号：`DSH-407`｜所属模块：模块四 DSH 项目实战｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

流水线里需要的不是“模型说了什么”，而是一个可重复的调用边界：显式 Harness home、一次性工作区、进程复用、结构化的最终响应，以及模型之外独立运行的验收。本章用官方 Python SDK 在一个 Python 小项目上完成测试修复，再用宿主机测试和文件哈希核对结果。

## 学习目标

- 会安装官方 `deepseek-harness-sdk`，并在隔离的 `dsh_home` 与一次性工作区中启动 `DeepSeekHarness`。
- 理解 SDK 延迟启动并复用内置 DSH 进程，`run()` 返回 `final_response`、`finish_reason` 与 `session_id`。
- 会把模型结果交给独立测试与文件完整性检查，而不是把模型文本当作通过标准。
- 识别 `sdk-minimal` 的工具范围和权限差异，以及 SDK 会话日志与 Web profile 默认压缩方式不一致时的查看方法。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | 官方参考基线 `0.4.0-rc.1`（commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`）；实际安装的 Python SDK 为 PyPI 最新 `deepseek-harness-sdk 0.3.0rc2`，随附 runtime `deepseek-harness-runtime-bin 0.3.0rc2`，内置 `dsh --version` 为 `0.3.0-rc.2` |
| 验证环境 | macOS 27.3.1 arm64；Python `3.12` 虚拟环境（SDK 要求 Python 3.10+）；Google Chrome `159.0.8154.113`（仅用于在 Web 中查看会话）；全新隔离 `DSH_HOME`、独立 `HOME`、一次性工作区；本机回环脚本化模型端点 `127.0.0.1:8804` |
| 验证状态 | **部分验证**：安装并实际调用 SDK；`sdk-minimal` profile 以 `bash` 执行三次真实命令，修改一次性工作区中的 `ledger.py`，`finish_reason=completed`；宿主机测试 3 项通过，独立验收 `ok=true`；用 0.4.0-rc.1 Web profile 加 `compression: none` 覆盖后打开了 SDK 会话。未验证真实 DeepSeek 凭据与端点、其他平台、图片输入、Team/编辑器补丁与审批交互 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环上的脚本化 Messages API 端点：它不执行推理，只按脚本返回文本和 `bash` 工具调用；assistant 文字是脚本内容，`Usage 0 tok` 表示端点未返回用量。bash 命令执行、文件修改、测试运行、会话持久化与 Web 渲染均由真实 DSH 处理。官方 0.4.0-rc.1 文档与 PyPI 上实际可安装的 0.3.0rc2 存在版本差，本文把实际观察与文档按版本分开记录。

## 核心内容

### SDK 是一条受管进程，不是另一套 agent

`DeepSeekHarness` 延迟启动随包附带的 `dsh` 可执行程序，并以显式 profile 启动 JSON-RPC 服务；上下文管理器退出或调用 `close()` 前，它会复用同一进程处理多次 `run()`。每次启动都必须显式给出 `dsh_home`（或非空的 `DSH_HOME`），SDK 刻意不回退到 `~/.dsh`。`cwd` 指定 agent 工作区，`provider`、`model` 与 `max_tokens` 通过初始化请求传入，`profile` 选择组合；本次选择 `sdk-minimal`。

`run(input, session_id=...)` 返回 `RunResult`。本脚本读取 `result.final_response`、`result.finish_reason` 与 `result.session_id`，并在结束时要求结束原因为 `completed`。接入只实现 `/v1/chat/completions` 的本地端点时，实际安装的 runtime 向 `DEEPSEEK_BASE_URL` 发出的是 `POST /v1/messages`，请求返回 404，会话以 `finish_reason=error` 结束。接入前应确认自己的端点与所装 runtime 的请求协议一致；文档中的“DeepSeek 兼容端点”不等于任何 OpenAI 兼容端点。

### sdk-minimal 的边界

官方 0.4.0-rc.1 的 sdk-minimal 说明把该 profile 描述为完整的独立配置树，不继承 base：默认为模型公布持久的 `bash`（Windows 为 `pwsh`）与 `read_image`，使用未压缩 JSONL 会话存储，自动压缩上下文，不包含文本文件编辑工具、settings、托管凭据、Web、jobs 与 subagent。本次安装的 0.3.0rc2 实际请求头只有 `bash` 与 `read_image`，会话为未压缩 JSONL；其余排除项未逐项核对。修复 `ledger.py` 是通过 bash 内的 Python 脚本完成的，而不是编辑器工具。

权限需要按实际版本核对。官方 0.4.0-rc.1 的 `sdk-minimal` 说明写明它使用 `danger-full-access`。本次 0.3.0rc2 的原始 SDK 会话日志没有权限事件，不能据此确认它的权限；后来在 0.4.0-rc.1 Web profile 中查看该会话时，Web 查看器以 Standard mode 追加了 `permission/preset=workspace-write`、`sandbox/mode=workspace-write` 与 `approval/policy=ask` 事件。这是查看器的设置，不是 SDK 运行时的权限证据。因此应把 `bash` 视为能修改运行时可见路径的工具，使用一次性 checkout 或容器。本次没有测试越出工作区的写入，也没有测试审批交互。

### 用模型之外的验收兜底

小项目故意留下一个缺陷：`parse_amount` 没有移除千位分隔符，初始 `python3 -m unittest -q` 报告 `FAILED (errors=2)`。脚本化模型先运行测试，再用 bash 重写 `ledger.py` 的该行，最后重跑测试并打印 `exit=0`。这些命令真实执行，但指令与最终摘要来自脚本，不能拿来证明一般代码修复能力。

宿主机验收不依赖模型自述：流水线在 SDK 退出后再次运行测试，并生成 JSON 报告；`acceptance.py` 检查测试退出码为 0、`test_ledger.py` 的哈希与仓库夹具一致、`ledger.py` 的哈希与初始夹具不同。三项目标同时满足才返回 `ok: true`。这样既能发现“测试被改绿”，也能发现“模型只说完成却没有改实现”。

### 会话日志与 Web 查看

SDK 的 `sdk-minimal` 把会话保存为 `<dsh_home>/sessions/<工作区编码>/<session-id>/session.v4.jsonl`。本次日志含三条 `tool/call`、三条 `tool/result` 与一个 `turn/end: completed`。安装的 0.4.0-rc.1 CLI 的 Web profile 默认用 `zstd` 读取会话，直接指向同一个 home 时会报告“session artifact ... uses .jsonl, but this backend is configured for compression \"zstd\"”，并连带使工作区服务未激活。只查看时，可在隔离环境启动 Web profile 时用 `--patch` 把 `session-persistence-jsonl` 的 `compression` 设为 `none` 并指向同一会话根；这不是 SDK 运行所需步骤。加上后，隔离 `ledger-demo` 工作区下出现 SDK 会话，打开后显示 1 turns 4 steps 与真实工具调用。首次打开前侧栏曾把该会话显示为 Untitled，点击后显示真实标题。

## 操作步骤

### 前置条件

- Python 3.10+、Git、可用的 DeepSeek 兼容端点和凭据；准备一次性工作区与新的隔离 `dsh_home`。不要把真实 `~/.dsh`、生产目录或长期会话作为实验对象。
- 复制 [示例目录](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/07-python-sdk-pipeline/examples/README.md) 到本机。示例自带 `requirements.txt`，PIN 为本次验证的 `deepseek-harness-sdk==0.3.0rc2`。

### 1. 安装 SDK 并确认 runtime

```bash
python3.12 -m venv /tmp/dsh406-venv
/tmp/dsh406-venv/bin/python -m pip install deepseek-harness-sdk
/tmp/dsh406-venv/bin/dsh --version
```

实际安装输出显示 `deepseek-harness-sdk 0.3.0rc2` 与 `deepseek-harness-runtime-bin 0.3.0rc2`，`dsh --version` 为 `0.3.0-rc.2`。这是 2026-12-29 的 PyPI 最新版本；官方 0.4.0-rc.1 文档描述的更新行为可能尚未发布到 PyPI。

### 2. 运行流水线示例

设置 `DEEPSEEK_API_KEY` 与可选的 `DEEPSEEK_BASE_URL` 后运行。脚本会复制 `workspace/ledger-demo` 到临时目录；要求显式提供 `--dsh-home`（或设置 `DSH_HOME`），解析后为空且不能是 `~/.dsh`，相对路径会按当前目录解析；随后使用 `profile="sdk-minimal"`：

```bash
export DEEPSEEK_API_KEY=...       # 只放在环境变量
/tmp/dsh406-venv/bin/python run_pipeline.py \
  --dsh-home /absolute/path/to/new-dsh-home \
  --session-id sdk-pipeline-003 \
  --report /absolute/path/to/pipeline-report.json
```

本次验证为了不使用真实推理，将端点指向受控测试模型并把 `--model` 设为 `controlled-test-model`。实际结果为 `finish_reason=completed`、`session_id=sdk-pipeline-003`、耗时 `3.889s`、宿主机测试退出码 `0`。脚本打印的最终响应是：

```text
已完成：初始 unittest 运行报告 FAILED (errors=2)，原因都是 parse_amount 没有去掉千位分隔符；
只修改了 ledger.py 中 parse_amount 的实现，加入移除逗号的步骤；重新运行 python3 -m unittest -q 后测试全部通过并打印 exit=0，测试文件未改动。
受控测试模型以脚本发出命令，命令、文件修改与测试由 DSH 运行时真实执行。
```

### 3. 独立验收

```bash
/tmp/dsh406-venv/bin/python acceptance.py /tmp/dsh-sdk-pipeline-<run-id>/ledger-demo
python3 -m unittest test_pipeline -v
```

实际验收 JSON 为 `ok: true`、`test_exit_code: 0`、测试输出 `Ran 3 tests ... OK`、`test_file_unchanged: true`、`implementation_changed: true`；示例目录的三个离线测试也全部通过。验收不调用 SDK，因此即使模型端点失效，也能复核工作区结果。

### 4. 查看会话并可选在 Web 中打开

查看日志：

```bash
export DSH_HOME=/absolute/path/to/new-dsh-home
find "$DSH_HOME/sessions" -name session.v4.jsonl
grep -o '"type":"tool/call"' <path>/session.v4.jsonl | wc -l
```

本次该计数为 3。若要用 0.4.0-rc.1 的 Web 打开同一会话，保存以下只读用途的 patch：

```yaml
- id: session-persistence-jsonl
  config:
    root: /absolute/path/to/isolated-dsh-home/sessions
    compression: none
```

然后用 0.4.0-rc.1 的 `dsh` CLI（不要用 `/tmp/dsh406-venv/bin/dsh`，那是 SDK 自带的 0.3.0-rc.2 runtime）在隔离环境启动：

```bash
DSH_HOME="$DSH_HOME" dsh --profile web \
  --patch /absolute/path/to/read-sdk-sessions.patch.yml --no-open --port 0
```

在 Web 中加入一次性 `ledger-demo` 工作区，打开名为“运行 python3 -m unittest -q”的会话。该操作不修改真实 profile；覆盖仅作用于这次启动。

### 常见失败与清理

- 端点只接受 OpenAI chat completions 时可能得到 HTTP 404 并让 `finish_reason` 为 `error`；检查所装 runtime 的实际请求路径与鉴权方式，不要只看服务名。
- Web 报会话编码不匹配时，不要手工转换日志；按上面的 compression 覆盖在隔离副本中查看。随 SDK 附带的 0.3.0-rc.2 web profile 也使用 zstd，同样会报编码不匹配，不能指望“换同版本 Web”自动解决。
- 流水线的 `dsh_home` 非空时会拒绝运行，应新建隔离目录。结束后删除临时工作区、隔离 home、venv 与报告；报告里不应写入真实凭据或私有路径。

## 技术原理

SDK 不做自己的 agent 循环。它把输入、会话 id、时区与通知订阅交给 DSH 的 JSON-RPC 服务，由所选 profile 组装模型适配器、工具、文件策略、持久化与压缩。`sdk-minimal` 只插入一套完整配置树，因此工具面比 `sdk` 或 `web` 窄；需要编辑器、Team 或其它服务时，官方文档要求在 profile/patch 中显式加入，SDK 不会静默补全。`run()` 在输入被收件箱接受后开始观察，到 Agent 下一次空闲结束；`finish_reason` 表示结束类型，不是质量评分。

会话日志是持久化产物：SDK 退出后仍能读取工具调用与结果，这也让独立验收可以追溯到具体命令。日志压缩由持久化后端决定，与 profile 的模型/工具配置相互独立；0.3.0rc2 的 `sdk-minimal` 与 0.4.0-rc.1 Web profile 的编码差异正说明版本配对需要显式核对。

## 技术图表

![SDK 会话的对话视图](images/01-sdk-session-chat.png)

*图 1：由 SDK 写入并由隔离 Web profile 打开的会话。标题为“运行 python3 -m unittest -q”，用户消息要求修复一次性工作区；随后三条助手说明与最终响应可见，底部显示 Usage 0 tok。助手文字来自受控测试模型脚本，不是真实 DeepSeek 推理。*

![SDK 会话轨迹](images/02-sdk-trajectory.png)

*图 2：同一会话的 Trajectory。助手先运行测试，再用 bash 修改 `ledger.py`，最后重新运行并显示 `exit=0`；助手说明与三次 bash 调用的命令摘要、结果摘要可见。*

![SDK 会话的 bash 工具详情](images/03-sdk-bash-tool-detail.png)

*图 3：选中第一个 bash 工具后的详情。Payload 显示 `python3 -m unittest -q`，Result 是 `test_sign_and_spacing` 的失败回溯。*

## 实际案例

案例在一次性 `ledger-demo` 副本上运行：初始两个测试因千位分隔符无法解析而失败；SDK 使用 `sdk-minimal` 的 bash 执行测试、修改实现并重跑；SDK 报告的最终响应声称测试通过。宿主机随后独立运行测试并校验哈希，确认测试文件未改、实现已改、3 个测试通过。会话日志保留三次工具调用，隔离 Web profile 在设置 `compression: none` 后成功显示该会话。

这证明 SDK 调用、`sdk-minimal` 工具执行、隔离 home、报告生成、独立验收和会话查看可以组成一条可复核的流水线。它没有证明真实模型的修复质量（本次是脚本模型），也没有验证真实 DeepSeek 端点、Team/编辑器补丁、图片输入、审批、其它操作系统、长时间运行或并发会话。实际接入时应先用一次性仓库跑通协议与验收，再决定是否扩大权限或工具面。

## 本章小结

- SDK 通过显式 `dsh_home` 启动并复用内置 DSH 进程；`run()` 的结束原因与最终文本只是结果的一部分。
- `sdk-minimal` 只提供 shell 与图片读取等少量工具，权限行为要按实际版本核对，并始终使用一次性工作区。
- 流水线验收应独立于模型：重新运行测试、检查测试未被篡改、核对实现确实改变。
- SDK 的未压缩 JSONL 会话与 Web profile 的默认编码可能不一致；隔离查看时可用 compression 覆盖，不要修改真实环境。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`，访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. Python SDK 入门：[docs/user/guide/python-sdk.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/python-sdk.zh.md)。
3. SDK 参考与示例：[python/sdk/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/python/sdk/README.zh.md)、[python/sdk/examples/minimal.py](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/python/sdk/examples/minimal.py)。
4. 极简组合包：[packages/bundle/sdk-minimal/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/bundle/sdk-minimal/README.zh.md)；架构说明：[docs/architecture.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/architecture.zh.md)。
5. 会话存储：[packages/session/session-persistence-jsonl/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/session/session-persistence-jsonl/README.zh.md)。
6. 本文公开证据：[dsh407-python-sdk-pipeline.txt](../../../evidence/dsh407-python-sdk-pipeline.txt)。
7. 本文示例：[流水线示例与测试](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/07-python-sdk-pipeline/examples/README.md)。

## 章节导航

[← 上一篇](../06-plugin-package/) ｜ [返回目录](../../../) ｜ [下一篇 →](../../05-architecture/01-cordis-profile-bundle/)
