---
layout: tutorial
title: "DSH-102 · 安装与首次启动：桌面版、npm 与 Python SDK"
description: "DeepSeek Harness 101 教程：安装与首次启动：桌面版、npm 与 Python SDK"
---

# DSH-102 · 安装与首次启动：桌面版、npm 与 Python SDK

> **文章状态：READY**  
> 任务编号：`DSH-102`｜所属模块：模块一 DSH 快速入门｜最后更新：2026-12-30  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

DSH-101 说明了 DSH 适合放在什么位置；本章回到“第一次把它跑起来”。DSH 提供三种常用入口：官网桌面版适合直接在桌面使用；npm 发布的 `@deepseek-ai/dsh` 可以用一条命令启动本地 Web UI；Python SDK 适合把 Agent 接入 Python 程序或自动化流水线。三条路径最终都运行 DSH 的运行时与 Profile，差别在入口、依赖和交互方式。下文用“安装包能加载”“Web 服务已启动”“浏览器界面已打开”“模型能调用”四个层次核对，避免把其中一步当成全部成功。

## 学习目标

读完本章，你将能够：

- 根据使用场景选择官方桌面版、npm/Web UI 或 Python SDK，并说明各自的平台与依赖。
- 完成三条路径的安装与最小验证，理解不固定版本时 `npx` 的版本解析方式。
- 识别启动 URL 中的进程 token、默认回环监听、首次进入的工作区与模型状态。
- 读懂端口冲突、通配地址、版本解析与平台限制等报错，安全停止并清理本机实例。

## 核心内容

### 三种入口怎么选
![DeepSeek Harness 三种安装方式](imges/java2coffee-dsh-installation.png)

| 入口 | 适用平台 | 主要依赖 | 适合场景 |
| --- | --- | --- | --- |
| 官方桌面版 | macOS（Apple 芯片，macOS 13 或更高版本）、Windows（x64，Windows 10 或更高版本）、Linux（x64 AppImage） | 下载官方安装包，不需要先配置 npm | 直接在桌面使用、后台任务、本地文件读写 |
| npm / Web UI | Windows、macOS、Linux | Node.js 版本满足当前 `@deepseek-ai/dsh` 的 `engines` 声明；需要 npm/npx | 命令行启动本地 Web UI、查看终端日志、开发与调试 |
| Python SDK | Linux x64 / arm64、macOS 14 或更高版本（Apple 芯片）、Windows x64 | Python 3.10+、Git；SDK 自带匹配运行时，普通调用不需要系统 Node.js | 在 Python 程序、脚本或自动化流水线中调用 |

官方桌面版与 npm/Web UI 是同一个产品的不同入口，不是两个独立产品；模型配置是三者共同的前提：没有模型凭据仍可以完成安装、启动并打开界面，但不能发起模型任务，模型配置在 DSH-103 继续。

### 桌面版与 Web UI 有什么区别？

| 对比项 | 官方桌面版 | npm / Web UI |
| --- | --- | --- |
| 打开方式 | 本地应用窗口 | 在终端启动后使用浏览器 |
| Node.js | 不需要先配置 npm 或 Node.js | 需要 Node.js，版本满足当前 `@deepseek-ai/dsh` 的 `engines` 声明 |
| 使用门槛 | 适合普通用户直接使用 | 适合开发者、自动化或自定义部署 |
| 后台执行 | 官网强调支持后台任务 | 依赖 Web 服务进程；进程停止后服务也停止 |
| 插件与开发 | 界面内提供插件入口 | 更容易查看终端日志、项目文件与源码；插件通过 profile 管理 |

两者是同一个产品的不同入口，实际能力取决于安装版本、Profile 与已安装插件。

## 操作步骤

### 方式一：官方桌面版

1. 打开 [DeepSeek Harness 官网](https://www.deepseek.com/harness/) 或[官方下载页](https://www.deepseek.com/download/)，按当前平台选择安装包。官网当前列出 macOS（Apple 芯片）、Windows（x64）与 Linux（x64 AppImage），当前官方直链为 [macOS（Apple 芯片）](https://download.deepseek.com/desktop/dsh-latest-macos-arm64.dmg)、[Windows（x64）](https://download.deepseek.com/desktop/dsh-latest-windows-x64.exe) 与 [Linux（x64 AppImage）](https://download.deepseek.com/desktop/dsh-latest-linux-x64.AppImage)；文件名中的 `dsh-latest` 表示最新版，不固定版本。页面与下载链接会随版本更新，若直链失效，请回到官网重新获取。

![DeepSeek Harness 官网桌面端下载入口](imges/desktop-download-page.png)

*图 1：官网桌面端下载入口。页面内容与版本会随官网更新，请以实际下载页为准。*

2. macOS 打开 `.dmg`，把应用拖入“应用程序”后启动；Windows 运行 `.exe` 并按安装向导完成；Linux 下载 x64 AppImage，按官网当前说明运行。遇到系统安全提示时，先核对安装包来源与签名或系统提示，不要为了安装而关闭系统的全局安全防护。

3. 首次打开后，按界面提示配置模型，选择一个专门用于测试的工作区，再创建会话。先执行一个只读任务，确认模型能响应、也能看到工作区文件：

```text
请分析当前工作区的目录结构，列出主要文件及作用。
仅允许读取，不要修改、删除文件或运行安装命令。
```

确认模型能正常响应、能够看到工作区文件后，再尝试生成文档、整理表格或修改代码等任务。桌面版支持后台任务以及本地文件读写能力，但具体能力、审批行为和插件支持取决于安装版本与所安装的插件。

![DeepSeek Harness 桌面端界面示例](imges/desktop-app-interface.png)

*图 2：桌面端界面示例。左侧为工作区与会话，右侧为对话区；具体布局与可用插件会随版本变化。*

### 方式二：npm 安装并启动 Web UI

1. 检查 Node.js 与 npm/npx，并核对当前发布包声明的 Node.js 要求：

```sh
node --version
npm --version
npx --version
npm view @deepseek-ai/dsh engines --json
```

最后一条命令会打印当前 `engines` 字段，例如核验时为 `^24.22.3 || >=26.13.1`。该要求由发布包声明，可能随版本变化，不要把它当作永久门槛。如果 Node.js 版本不满足，先升级 Node.js 或切换版本，再继续。

2. 启动 Web UI。临时体验可以使用官方最小命令，或明确取 npm 当前的 `latest` 标签：

```sh
npx @deepseek-ai/dsh web
npx @deepseek-ai/dsh@latest web
```

也可以安装到全局后使用 `dsh` 命令：

```sh
npm install -g @deepseek-ai/dsh@latest
dsh web
```

首次运行需要下载包并初始化 `web` profile，耗时由网络决定；`npx` 可能询问是否安装，确认后输入 `y`。启动成功后终端会打印 `dsh web:` 开头的访问地址，等待出现该行再操作。

![dsh web 的终端输出](imges/npm-web-ui-terminal.png)

*图 3：`dsh web` 的终端输出示例。地址格式、是否自动打开浏览器等提示会随版本与启动参数变化；以本机实际输出为准。*

如果需要禁止自动打开浏览器，或在端口被占用时仍能启动，可使用：

```sh
npx --yes @deepseek-ai/dsh@latest web --no-open --port 0
```

`--yes` 让 `npx` 直接确认安装，适合脚本或非交互验证；`--port 0` 让系统选择空闲端口。未加 `--port` 时默认使用 `127.0.0.1:3080`。命令成功启动后，不要复制完整地址到任何公开场合。

3. 打开页面。使用 `--no-open` 时，把终端打印的地址手动粘贴到本机浏览器。页面先显示 `Preview Notice`，点击 `Continue`；随后出现 `Get started`，本次点击 `Close`，不输入凭据。完成后应看到 `Default workspace`、空白 `New Session` 和输入区。页面 URL 在 token 换取 cookie 后不再保留 `?token=`。

使用官方最短命令时，浏览器应由系统自动打开；这一自动动作本轮未验证。如果使用 `--no-open` 却期待浏览器自动出现，就是把两个开关的职责混在了一起。

4. 安全停止。回到运行该命令的终端，按 `Ctrl+C`。本次隔离运行的进程以退出码 `130` 结束，随后检查端口已不可连接。关闭浏览器标签页不会停止服务，不要把“页面关了”当作“服务已停”。如果启动时只用了默认数据目录，验证后不要为了清理而随意删除 `Documents/deepseek-harness/default-workspace`；其中可能是后续会话要用的真实项目目录。本文的截图只在临时 `DSH_HOME`、`DSH_AGENTS_HOME`、工作目录和临时 Documents 覆盖下采集。

### 方式三：Python SDK

1. 准备 Python 3.10 或更高版本、Git、一个一次性工作区，以及一个新的隔离 Harness home。SDK 安装包会带上与当前平台匹配的运行时 wheel 和 `dsh` 命令；普通 SDK 运行不需要系统提供 Node.js。

2. 创建虚拟环境并安装：

```sh
git clone https://github.com/deepseek-ai/deepseek-harness.git
cd deepseek-harness
python -m venv .venv
. .venv/bin/activate
python -m pip install deepseek-harness-sdk
```

Windows PowerShell 使用 `py -3.10 -m venv .venv` 和 `.venv\Scripts\Activate.ps1`，然后执行相同的 `python -m pip install deepseek-harness-sdk`。克隆仓库是为了取得随后的示例；只使用 SDK 时，也可以在任意虚拟环境中直接执行 `python -m pip install deepseek-harness-sdk`。

3. 验证包与随包命令：

```sh
python -c "from deepseek_harness import DeepSeekHarness; print('import ok')"
dsh --version
```

本次在隔离虚拟环境中实际完成安装，`import ok` 与随包 `dsh --version` 均成功；这里不需要系统全局 Node.js。

4. 设置凭据。只有调用模型时才需要；不要把 API Key 写进代码、教程或提交历史：

```sh
export DEEPSEEK_API_KEY=sk-your-key-here
# 使用兼容代理或自定义端点时再设置：
# export DEEPSEEK_BASE_URL=http://127.0.0.1:8000/v1
```

Windows PowerShell 使用 `$env:DEEPSEEK_API_KEY = "sk-your-key-here"` 设置同一变量。

5. 在 Python 程序中调用：

```python
from pathlib import Path

from deepseek_harness import DeepSeekHarness

workspace = Path("/absolute/path/to/disposable-workspace").resolve()
dsh_home = Path("/absolute/path/to/example-dsh-home").resolve()

with DeepSeekHarness(
    provider="deepseek-official",
    model="deepseek-v4-flash",
    max_tokens=49_152,
    cwd=str(workspace),
    dsh_home=str(dsh_home),
    profile="sdk-minimal",
) as harness:
    result = harness.run(
        "Inspect the repository and identify its main packages.",
        session_id="example-001",
    )

print(result.final_response)
```

每次启动都必须显式给出 `dsh_home`（或非空 `DSH_HOME`）；SDK 不会静默读取 `~/.dsh`。`cwd` 是 agent 工作区，`profile` 选择组合；上例使用 `sdk-minimal`。SDK 会延迟启动内置的 `dsh --profile sdk-minimal` 进程，并在上下文管理器退出前复用。`run()` 返回结果对象，`final_response` 是最终助手文本。自定义端点前先确认它与所装运行时的请求协议一致，完整流水线示例见 DSH-406。

### 首次配置与第一个任务

Web UI 与桌面版都按“配置模型 → 确认工作区 → 运行轻量任务”的顺序开始。桌面版按应用内引导完成类似步骤；Web UI 在浏览器中完成。

| 步骤 | 操作 | 说明 |
| --- | --- | --- |
| 1 配置模型 | 打开“设置 → 模型”，输入 DeepSeek API Key 并保存 | 模型路由立即可用，无需重启服务器；也支持其他提供方与自定义 OpenAI 兼容端点，详见 DSH-103 |
| 2 选择工作区 | 点击“选择工作区”，添加并选中启动 DSH 时所在的项目目录 | 页面尚未选中工作区时，请先完成这一步；官方指南说明选中前会话输入框不可用。本次空安装实测会自动出现 Default workspace，因此直接进入可编辑状态，但发送按钮仍受模型配置限制 |
| 3 运行任务 | 在会话中输入指令 | 在工具与权限允许时，Agent 可以读取和编辑工作区文件、运行命令、委派工作并维护计划；超出权限策略的操作会先征求审批 |

第一次任务建议从轻量指令开始，例如：

```text
Summarize this repository and identify its main packages.
```

先让 Agent 熟悉工作区，再逐步交付真实任务。只想验证安装时，可以改用桌面版步骤中的只读任务，不要一开始就让它修改或删除文件。

### 常用命令速查

| 命令 | 作用 |
| --- | --- |
| `npx @deepseek-ai/dsh web` | 启动 Web UI；等价于 `dsh --profile web` |
| `dsh --profile headless "任务描述"` | 一次性运行一个任务，打印最终答案后退出，适合脚本或 CI |
| `dsh plugin --profile <name> <pnpm 参数>` | 管理指定 profile 的插件；其余参数转发给 pnpm |
| `dsh --profile web --dump-config` | 查看实际启动的完整配置树，不启动服务器 |
| `dsh --profile web --dump-default-config` | 查看默认配置树，不包含用户 patch |
| `dsh --profile <name> --from-default-profile <模板>` | 用随附模板重建自定义 profile；会删除同名已有 profile 后重建 |
| `python -m pip install deepseek-harness-sdk` | 安装 Python SDK；随包提供匹配运行时 |

`web` 与 `headless` 等随附 profile 会在首次使用时从内置模板初始化；其他随附模板包括 `acp`、`sdk`、`sdk-minimal` 等，具体以当前版本官方说明为准。`--from-default-profile` 会替换同名 profile 的依赖、已安装插件和本地 patch，执行前应先备份；`dsh plugin` 的 `--profile` 要写在 pnpm 参数之前，例如 `dsh plugin --profile web add <包名>`。启动器自己的参数在前、应用参数在后，例如 `dsh --profile web --port 8080` 中的 `--port` 属于 Web 应用。

### 常见失败与清理

| 现象 | 本次观察或官方说明 | 建议处理 |
| --- | --- | --- |
| 桌面版无法安装或打开 | 官网当前要求 macOS Apple 芯片、macOS 13+，Windows x64、Windows 10+，Linux x64 AppImage；Intel Mac 不在官网桌面下载范围 | 核对系统架构与版本，回官网重新下载；不要关闭全局安全防护；Intel Mac 可改用 npm/Web UI |
| 桌面版启动后无法运行任务 | 模型未配置、未选择工作区或网络不可达都会影响任务 | 先配置模型、选择测试工作区，再执行只读任务验证 |
| 指定端口启动失败 | 占用 `127.0.0.1` 的一个端口后运行 `--port <该端口>`，进程退出码为 `1`，出现 `dsh: startup failed: 2 required plugins did not activate` 和 `EADDRINUSE`，没有打印启动地址 | 改用 `--port 0`，或换一个未占用端口；不要因为看不到页面就认定浏览器有问题 |
| 使用通配监听地址 | `--host 0.0.0.0` 以退出码 `1` 失败；报错说明绑定所有接口会把远程代码执行暴露给网络，只能绑定一个具体的 IPv4 或 IPv6 地址 | 保持默认 `127.0.0.1`，不要为“让别人也能访问”而绕过这项保护；公网部署是另一项需要专门配置和审查的工作 |
| `npx` 首次运行等待较久或版本不是最新 | 首次需要从 npm 取包；本机已有的安装或缓存可能让不带版本号的命令继续使用旧版本 | 等待出现带地址的 `dsh web:` 行；需要明确取 `latest` 时写 `@latest`，并可用 `npx @deepseek-ai/dsh@latest --version` 核对 |
| 使用 `--no-open` 后以为浏览器没有自动弹出是故障 | `--no-open` 按设计只运行服务器 | 手动打开打印出的地址；这与服务监听失败是两回事 |
| 浏览器打不开 `http://127.0.0.1:3080` | 进程可能未运行、端口被占用或防火墙拦截 | 确认终端进程仍在且无报错；用 `--port` 换端口；检查本机防火墙 |
| 浏览器打开 `http://127.0.0.1:3080` 白屏 | 页面未正常渲染；可能与浏览器缓存、扩展或本地地址解析有关 | 改用 `http://localhost:3080` 打开，或者以无痕方式打开浏览器；如果终端打印了带 token 的启动地址，先用该完整地址完成首次访问，并确认端口一致 |
| Python SDK 导入失败或找不到随包命令 | 虚拟环境未激活、Python 版本低于 3.10，或安装未完成 | 重新激活虚拟环境并确认 `python --version`；重新执行 `python -m pip install deepseek-harness-sdk`；核对平台是否在支持范围内 |
| Python SDK 报运行时缺失 | SDK 自带匹配运行时，正常不需要系统 Node.js | 确认安装的是完整的 `deepseek-harness-sdk` 包并查看安装日志；不要靠另装 Node.js 绕过平台或安装问题 |

本次验证启动的服务均已停止，未修改用户现有 Profile，未创建模型凭据。用于实验的临时目录不进入教程交付物。

**验证边界。** 本章以 `npx` 方式对 npm/Web UI 路径做了本机隔离实测，未单独重新安装全局 `dsh`（全局安装与 `npx` 使用同一个包的 `dsh` 命令）；在隔离虚拟环境中验证了 Python SDK 的安装、导入与随包 `dsh` 命令；桌面版核对了官网下载入口与本机应用的最低系统版本，未重新下载安装 macOS、Windows 或 Linux 安装包。自动打开浏览器、SSH、其他平台上的桌面版和真实模型调用未验证。

## 技术图表

![DSH Web UI 的本地启动与访问边界：npm registry 提供包，npx/CLI 启动 Web 服务，浏览器通过回环边界用 token 换取会话，服务读写本机数据目录](imges/java2coffee-local-startup-boundary.png)

*图 4：DSH Web UI 的本地启动与访问边界。实线为启动与访问主路径，虚线表示模型凭据或空安装初始化等条件路径；只描述 npm/Web UI 的本机回环使用，不覆盖桌面版、Python SDK 或公网部署。图表源：[JSON](imges/archify/local-startup-boundary.json)｜[Archify HTML 源（本地打开可交互）](imges/archify/local-startup-boundary.html)。*

图中上半部说明 npm registry 只负责取包，浏览器和 Web 服务之间用“带 token 的启动 URL”建立第一次访问；底部三个节点是本机持久状态。默认工作区位于 `Documents/deepseek-harness/default-workspace`，与默认的 `~/.dsh`、`~/.agents` 是不同位置。图只展开 npm/Web UI 的启动和认证主线，不重复 DSH-101 的通用功能架构；反向代理、TLS、`--host` 非回环绑定、SSH 转发、桌面版与 Python SDK 均不在本图范围内。


## 常见问题

### 这条启动 URL 可以直接发给同事吗？

不要。它携带本次进程的启动凭据，默认又只监听 `127.0.0.1`；它不是远程协作入口。截图、日志和问题报告应使用脱敏版本；浏览器地址在 token 换 cookie 后不再显示认证参数，这是正常流程，不意味着可以把初始地址当成公共链接。

### 页面打开了，但 `Send message` 为什么不可用？

当前只完成了 Web 服务和本地工作区启动，还没有模型凭据。首次界面会引导登录或添加 API Key；本次关闭了引导。这证明服务已监听、页面可打开，不证明模型路由可用。模型配置继续见 DSH-103。

### 桌面版、npm 与 Python SDK 应该怎么选？

想直接用桌面应用、不碰终端，选官方桌面版；想通过浏览器使用本地 Web UI、查看终端日志或调试，选 npm/Web UI；想把 DSH 接进 Python 程序或自动化流程，选 Python SDK。桌面版与 npm/Web UI 是同一产品的不同入口，Python SDK 则通过随包运行时驱动 DSH 进程；三者都需要按实际模型配置准备凭据。

### 为什么 `npx` 没有读到最新版本？

不带版本号的 `npx` 可能复用本机已有的安装或缓存，先取到之前解析过的版本。需要明确取 npm 当前的 `latest` 标签时，使用 `npx @deepseek-ai/dsh@latest ...`，并用 `npx @deepseek-ai/dsh@latest --version` 核对。`@latest` 仍会随发布移动，不能当作固定版本；如需完全复现，再在单次命令中临时指定版本。

### Python SDK 还需要系统 Node.js 吗？

不需要。官方 SDK 安装包会带上匹配的运行时 wheel 与 `dsh` 命令，普通 SDK 调用不需要系统 Node.js；但需要 Python 3.10+ 和支持的平台。自定义端点时仍要确认请求协议与所装运行时一致。

## 本章小结

- 官方桌面版、npm/Web UI 与 Python SDK 是三种入口：桌面版面向直接使用，npm/Web UI 面向浏览器与终端，Python SDK 面向程序集成。
- npm 发布的 `npx @deepseek-ai/dsh web` 是启动 Web UI 的官方最小路径；Web profile 默认只在 `127.0.0.1:3080` 提供本机服务。
- 启动 URL 中的 token 是本次进程的凭据，浏览器换取签名 cookie 后地址不再显示认证参数；不要传播带 token 的 URL。
- 空安装的 Web UI 会在页面加载后自动创建并选中 `Default workspace`；已有历史数据时仍应按实际页面选择工作区。Web 服务已启动不等于模型可用，关闭浏览器也不会停止终端中的服务。
- 不固定版本时，`npx` 可能复用本机已有的安装或缓存；需要明确取当前 `latest` 时写 `@latest`，不要把某个版本号写死为教程的长期前提。

## 参考资料

以下官方资料中，Web UI、CLI 与 Python SDK 的文档引用固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`（访问与核验日期 2026-12-28）；桌面版下载入口、npm 包元数据与 PyPI 包元数据于 2026-12-30 复核，Python SDK 的安装与导入也在当日做了隔离验证。正文不固定具体 DSH 版本，命令、界面与平台要求可能随发布变化；请以实际安装结果为准。

1. 官方仓库与 npm 运行入口：[README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/README.zh.md)，`npx @deepseek-ai/dsh web`、默认地址、自动打开浏览器与源码运行方式。
2. npm 包元数据：[`@deepseek-ai/dsh`](https://www.npmjs.com/package/@deepseek-ai/dsh)，当前 latest 标签、`bin.dsh` 与 `engines.node`；可用 `npm view @deepseek-ai/dsh version engines bin` 复核。
3. 桌面版下载入口：[DeepSeek Harness 官网](https://www.deepseek.com/harness/)、[官方下载页](https://www.deepseek.com/download/)，平台选项与系统要求；访问日期 2026-12-30。
4. CLI 发布契约：[apps/cli/package.json](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/apps/cli/package.json) 的版本、Node.js `engines` 与 `bin`；[apps/cli/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/apps/cli/README.zh.md) 的 profile 启动语义。
5. Web 服务行为：[packages/bundle/web-app/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/bundle/web-app/README.zh.md)，启动 URL、token 换 cookie、`--no-open`、`--port 0`、拒绝通配 `--host` 与浏览器失败时继续运行。
6. 用户指南与部署边界：[docs/user/guide/index.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/index.zh.md)、[docs/user/guide/public-deployments.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/public-deployments.zh.md)；后者说明 loopback 使用、可信主机与反向代理或公开部署不是同一件事。
7. 本机数据根与环境变量：[packages/util/home-paths/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/home-paths/README.zh.md)（`DSH_HOME`、`DSH_AGENTS_HOME` 的默认值与优先级）、[docs/user/guide/network-proxy.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/network-proxy.zh.md)（测试关闭遥测所用的环境变量）。
8. 默认工作区与首次使用：[packages/api/workspace-controller/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/api/workspace-controller/README.zh.md)、[packages/workspace/workspace/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/workspace/workspace/README.zh.md)、[packages/client/ui-workspace/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-workspace/README.zh.md)，分别说明目录位置、首次初始化资格与空安装自动选中流程。
9. Python SDK：[Python SDK 入门](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/python-sdk.zh.md)、[python/sdk/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/python/sdk/README.zh.md) 与 [PyPI 包页面](https://pypi.org/project/deepseek-harness-sdk/)；说明显式 `dsh_home`、随包运行时与 Python 版本要求。
10. Profile 模板与 CLI 参数：[official-bundles README](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/official-bundles/README.zh.md)、[apps/cli/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/apps/cli/README.zh.md)；对应 `headless`、`plugin`、`--dump-config`、`--dump-default-config`、`--from-default-profile` 与启动器/应用参数边界。
11. 本章实测与截图：[启动与停止记录](../../../evidence/dsh102-startup-redacted.txt)、[首次进入采集记录](../../../evidence/dsh102-first-run.txt)、[本章图表源 JSON](imges/archify/local-startup-boundary.json)。

## 章节导航

[← 上一篇](../01-what-is-dsh/) ｜ [返回目录](../../../) ｜ [下一篇 →](../03-configure-models/)
