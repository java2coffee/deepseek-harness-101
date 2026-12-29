---
layout: tutorial
title: "DSH-102 · 安装与首次启动：运行 DSH Web UI"
description: "DeepSeek Harness 101 教程：安装与首次启动：运行 DSH Web UI"
---

# DSH-102 · 安装与首次启动：运行 DSH Web UI

> **文章状态：READY**  
> 任务编号：`DSH-102`｜所属模块：模块一 DSH 快速入门｜最后更新：2026-12-28  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

DSH-101 说明了 DSH 适合放在什么位置；现在回到终端，把它第一次跑起来。官方给出的最短命令是 `npx @deepseek-ai/dsh web`。但“命令没有报错”“浏览器出现了界面”“已经能够向模型发消息”是三个不同层次的状态。本章逐项核对 npm 取包、默认回环监听、启动 URL 中的 token 交换，以及空安装首次进入时的真实界面，并明确没有模型凭据时哪些操作还不能做。

## 学习目标

读完本章，你将能够：

- 使用发布到 npm 的 `@deepseek-ai/dsh` 启动 Web UI，区分它和从源码构建的运行方式。
- 识别启动 URL 中的进程 token，理解它如何换成浏览器会话，并避免把地址当作普通链接传播。
- 读懂首次进入时的 `Preview Notice`、`Get started`、`Default workspace` 与输入区状态，分清 Web 服务就绪和模型可用。
- 在端口冲突或错误绑定地址时读取报错，并用安全的方式停止本机实例。

## 环境及版本说明

| 项目 | 本次记录 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；`npx` 实际输出版本，官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；npm/npx `11.21.3`；Google Chrome `159.0.8154.113`（Playwright `1.55.0` 截屏）；干净 npm 缓存且 PATH 中没有全局 `dsh` |
| 验证状态 | **部分验证**：已实测干净 `npx` 取包与启动、默认回环端口、token 换 cookie、三种首次界面状态、通配 `--host` 拒绝、端口占用报错和 `Ctrl+C` 停止；未验证自动打开浏览器、SSH 转发、Windows/Linux 以及任何模型调用 |
| 最后验证日期 | 2026-12-28 |

表格中的系统与工具版本是本机实测值，不是 DSH 的最低要求。其中，干净的 `npx` 环境用于取包和 `web` 别名启动；截图采集由同一干净环境以等价的 `--profile web` 执行；默认端口、通配 `--host` 与端口占用探测使用同版本的本机已安装 `dsh` CLI。运行时 Node.js 要求由包声明，属于第三方环境依赖。

## 核心内容

### 一条命令在做什么

官方仓库的“运行 / 通过 npm 运行”一节给出的最小路径是 `npx @deepseek-ai/dsh web`。npm 包提供 `dsh` 命令，CLI 把 `web` 解释为随附的 Web profile；`dsh web --help` 显示的用法是 `dsh --profile web [options]`。因此这条命令不需要克隆官方仓库，也不需要执行 `pnpm install` 或 `pnpm run build`。后者是另一条[从源码运行](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/README.zh.md#run-from-source)的路径。

`0.4.0-rc.1` 的 CLI 包在 `engines.node` 中声明 `^24.22.3 || >=26.13.1`。本次使用 Node.js `v26.14.0`。如果启动前连发布包都没有加载成功，先核对 Node.js 与 npm 配置，而不是把问题归到 Web UI。

启动后，Web 服务默认监听 `127.0.0.1:3080`，并打印带 token 的访问地址。官方命令默认还会在启动时打开本机的默认浏览器；本次为了稳定截取首屏，所有运行都使用了 `--no-open`，所以“自动打开浏览器”这一动作只按官方文档记录，没有完成实测。`--no-open` 只关闭自动打开行为，不关闭服务；`--port 0` 让操作系统分配空闲端口。它们不改变“只在本机监听”的默认边界。

### 启动 URL、token 与会话

启动输出形如：

```text
dsh web: http://127.0.0.1:<端口>/?token=<已脱敏>
```

这里的 token 是本次进程的启动凭据。按 Web 应用包说明，浏览器访问根 URL 后，服务会验证 token、签发签名 cookie，再重定向到同一目录树下不带认证参数的地址。本次实测中，Playwright 打开带 token 的地址后，最终页面 URL 是不带 token 的 `http://127.0.0.1:<端口>/`；地址栏中移除凭据是预期的认证流程，不是启动失败。

这条 URL 不是可以随意转发的普通链接。它携带进程凭据，而且默认只在回环地址上服务；不应把它贴进聊天、Issue、文档或录屏。截图、排错记录和分享给别人的启动输出都应脱敏。

服务进程与浏览器是两件事。页面关闭以后，只要启动它的终端进程还在，Web 服务仍然监听本机端口；要停止服务必须在终端中结束该进程。这个结论在本次实测中通过“关闭浏览器后服务仍存活”和“`Ctrl+C` 后端口关闭”两项检查。

### 首次进入时，工作区先于模型

在全新的 `DSH_HOME`、`DSH_AGENTS_HOME` 和空的 Documents 覆盖目录中，服务刚启动时还没有默认工作区；页面加载后，才出现 `Documents/deepseek-harness/default-workspace`，界面显示 `Default workspace` 及其下的空白 `New Session`。随后浏览器弹出 `Preview Notice`，点击 `Continue` 后显示 `Get started`：

- 提示语要求登录 DeepSeek 账号或添加 API Key，并注明项目和文件保存于本地。
- 可见操作为 `Add API Key`、`Sign in` 和 `Close`。本次只关闭对话框，没有登录，也没有输入任何凭据。
- 关闭引导后，输入区已经可以编辑，工作区选择器显示 `Default workspace`，但 `Send message` 按钮处于禁用状态。

`Default workspace` 的自动出现有实现依据：`0.4.0-rc.1` 的 UI workspace 包说明写明，Workspace 与 Session 基线就绪后，空安装环境会调用 `workspaces.initializeDefault`，创建或复用空白 Session，并选中它；只有符合条件的空安装才自动创建。Host 将有资格创建的默认工作区放在账户的 `Documents/deepseek-harness/default-workspace`，且初始化不创建 Session。本次观察到的是“Web 客户端在页面加载后完成初始化”，不是“服务器一启动就有工作区”。

`DSH_HOME` 默认是 `~/.dsh`，保存 profile、会话、缓存等运行状态；共享 agent 配置根目录 `DSH_AGENTS_HOME` 默认是 `~/.agents`，两者都可用环境变量覆盖。启动成功只说明 Web 服务可用，不代表模型已配置。没有模型凭据时，输入框可以接收文字，但发送按钮禁用；模型配置在 DSH-103 继续。

### 与随包指南的一处差异

本机随包的 [Web UI 指南](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/index.zh.md) 仍写着“全新的 Web UI 则不会选中任何工作区，你需要添加一个工作区”，并称选中工作区前会话输入框不可用。本次在全新隔离环境中没有添加或选择工作区，页面却自动出现了 `Default workspace`，且输入框可编辑。实现包说明与实测一致；指南的这句概括与本版本的空安装实测不一致。

这个差异不等同于“所有首次启动都会自动建工作区”。首次创建要求 Workspace 注册表为空，且不存在运行时、持久化或已归档 Session；已有历史数据时仍可能需要自己选择文件夹。正文因此同时保留指南和实测两个事实，而不是只引用其中一边。

## 操作步骤

### 前置条件

- 已完成 DSH-101，能使用终端查看当前目录与版本。
- 已安装 Node.js 与 npm/npx，Node.js 版本符合 CLI 包的声明；本机有访问 npm registry 的网络。
- 本章不需要 API Key，也不需要登录 DeepSeek 账号。
- 不要求克隆 DSH 源码或执行构建；若只按官方最小命令启动，也不需要预先全局安装 DSH。

### 1. 检查 Node.js 与 DSH 版本

```sh
node --version
npm --version
npx --version
npx --yes @deepseek-ai/dsh@0.4.0-rc.1 --version
```

本次四条命令实际打印的版本号依次为 `v26.14.0`、`11.21.3`、`11.21.3`、`0.4.0-rc.1`。空缓存的干净 `npx` 首次检查还在版本号之前打印了一条 `node-domexception` 弃用警告；它没有阻止版本加载，重跑缓存后只剩版本号。最后一条命令首次运行需要 npm 下载发布包与依赖，耗时由网络决定；成功输出版本号只能证明 CLI 包可以加载，服务还没有启动。

### 2. 启动本地实例

官方最短命令是：

```sh
npx @deepseek-ai/dsh web
```

本文为了固定版本、避免自动开浏览器并在端口被占用时仍可执行，使用以下可复现命令：

```sh
npx --yes @deepseek-ai/dsh@0.4.0-rc.1 web --no-open --port 0
```

本次实际输出首行为（端口来自当次运行，token 已脱敏）：

```text
dsh web: http://127.0.0.1:63415/?token=<已脱敏>
```

`--yes` 让 `npx` 直接确认安装，适合脚本或非交互验证；`--port 0` 让系统选择空闲端口。未加 `--port` 的隔离运行打印并只监听了 `127.0.0.1:3080`。命令成功启动后，不要复制完整地址到任何公开场合。

### 3. 手动打开页面

使用 `--no-open` 时，把终端打印的地址手动粘贴到本机浏览器。页面先显示 `Preview Notice`，点击 `Continue`；随后出现 `Get started`，本次点击 `Close`，不输入凭据。完成后应看到 `Default workspace`、空白 `New Session` 和输入区。页面 URL 在 token 换取 cookie 后不再保留 `?token=`。

使用官方最短命令时，浏览器应由系统自动打开；这一自动动作本轮未验证。如果使用 `--no-open` 却期待浏览器自动出现，就是把两个开关的职责混在了一起。

### 4. 安全停止

回到运行该命令的终端，按 `Ctrl+C`。本次隔离运行的进程以退出码 `130` 结束，随后检查端口已不可连接。关闭浏览器标签页不会停止服务，不要把“页面关了”当作“服务已停”。如果启动时只用了默认数据目录，验证后不要为了清理而随意删除 `Documents/deepseek-harness/default-workspace`；其中可能是后续会话要用的真实项目目录。本文的截图只在临时 `DSH_HOME`、`DSH_AGENTS_HOME`、工作目录和临时 Documents 覆盖下采集。

### 常见失败与清理

| 现象 | 本次观察或官方说明 | 建议处理 |
| --- | --- | --- |
| 指定端口启动失败 | 占用 `127.0.0.1` 的一个端口后运行 `--port <该端口>`，进程退出码为 `1`，出现 `dsh: startup failed: 2 required plugins did not activate` 和 `EADDRINUSE`，没有打印启动地址 | 改用 `--port 0`，或换一个未占用端口；不要因为看不到页面就认定浏览器有问题 |
| 使用通配监听地址 | `--host 0.0.0.0` 以退出码 `1` 失败；报错说明绑定所有接口会把远程代码执行暴露给网络，只能绑定一个具体的 IPv4/IPv6 地址 | 保持默认 `127.0.0.1`，不要为“让别人也能访问”而绕过这项保护；公网部署是另一项需要专门配置和审查的工作 |
| `npx` 首次运行等待较久 | 首次需要从 npm 取包；本次只有成功打印 `dsh web:` 之后才开始监听 | 等到出现带 token 的地址再操作；同时核对 Node.js 版本与网络配置 |
| 使用 `--no-open` 后以为浏览器没有自动弹出是故障 | `--no-open` 按设计只运行服务器 | 手动打开打印出的地址；这与服务监听失败是两回事 |

本次验证启动的服务均已停止，未修改用户现有 Profile，未创建模型凭据。用于实验的临时目录不进入教程交付物。

## 技术图表

![DSH Web UI 的本地启动与访问边界：npm registry 提供包，npx/CLI 启动 Web 服务，浏览器通过回环边界用 token 换取会话，服务读写本机数据目录](imges/local-startup-boundary.svg)

*图 1：DSH Web UI 0.4.0-rc.1 的本地启动与访问边界。实线为启动与访问主路径，虚线表示模型凭据或空安装初始化等条件路径；只描述本机回环使用，不覆盖公网部署。图表源：[JSON](imges/archify/local-startup-boundary.json)｜[Archify HTML 源（本地打开可交互）](imges/archify/local-startup-boundary.html)。*

图中上半部说明 npm registry 只负责取包，浏览器和 Web 服务之间用“带 token 的启动 URL”建立第一次访问；底部三个节点是本机持久状态。默认工作区位于 `Documents/deepseek-harness/default-workspace`，与默认的 `~/.dsh`、`~/.agents` 是不同位置。图只展开启动和认证主线，不重复 DSH-101 的通用功能架构；反向代理、TLS、`--host` 非回环绑定和 SSH 转发均不在本图范围内。

## 实际案例

本案例只验证本机启动与首次界面，不配置模型、不发起模型任务。验证采用干净的 npm 缓存和 PATH（其中没有全局 `dsh`）、全新的 `DSH_HOME`、`DSH_AGENTS_HOME`、工作目录与空的临时 Documents。“没有全局 `dsh` 也能由 `npx` 下载并运行”是本案例的一个重要前提，它排除了“其实调用的是全局安装”的混淆。为保护已有数据，截图采集通过临时 `--patch` 把 `workspace-controller.documentsDirectory` 指向临时 Documents；这不是正常启动 Web UI 所需步骤。

**输入与步骤。** 截图采集的启动命令为 `npx --yes @deepseek-ai/dsh@0.4.0-rc.1 --profile web --patch <临时补丁> --no-open --port 0`；这里的 `--profile web` 与正文使用的 `web` 别名等价。服务打印 `http://127.0.0.1:63332/?token=[已脱敏]`，只监听 `127.0.0.1:63332`。Playwright 1.55.0 驱动 Chrome 159 打开这个地址；重定向后地址为 `http://127.0.0.1:63332/`，不含 token。页面进入 `Preview Notice`，点击 `Continue` 后出现 `Get started`，点击 `Close` 关闭引导，不登录、不添加凭据。

![首次打开 DSH Web UI 后的 Preview Notice 对话框](imges/first-run-preview.png)

*图 2：DSH 0.4.0-rc.1 空安装首次进入时的 `Preview Notice`。背景已能看到 `Default workspace` 和输入区；1440×900 真实截图，采集记录见 [dsh102-first-run.txt](../../../evidence/dsh102-first-run.txt)。*

![点击 Continue 后显示的 Get started 对话框，提供 Add API Key、Sign in 和 Close](imges/first-run-get-started.png)

*图 3：点击 `Continue` 后的 `Get started`。本次没有提供账号或 API Key，直接关闭；来源同图 2。*

**结果。** 页面加载后，本机生成了 `default-workspace` 目录，侧栏显示 `Default workspace` 和空白 `New Session`。关闭引导后，输入框可编辑，`Send message` 仍为禁用状态，`Select model` 可见；没有模型凭据，所以不能据此声称已经可以发送消息。浏览器关闭后服务仍存活；在终端发送 `SIGINT`（即 `Ctrl+C`）后以 `130` 退出，端口关闭。

完整脱敏记录见 [dsh102-startup-redacted.txt](../../../evidence/dsh102-startup-redacted.txt) 与 [dsh102-first-run.txt](../../../evidence/dsh102-first-run.txt)。这些观察只代表该版本、该机器和该空安装条件下的行为；未在 Windows、Linux 或 SSH 会话中验证，也不把“自动出现默认工作区”推广到已有数据的安装。

## 常见问题

### 这条启动 URL 可以直接发给同事吗？

不要。它携带本次进程的启动凭据，默认又只监听 `127.0.0.1`；它不是远程协作入口。截图、日志和问题报告应使用脱敏版本；浏览器地址在 token 换 cookie 后不再显示认证参数，这是正常流程，不意味着可以把初始地址当成公共链接。

### 页面打开了，但 `Send message` 为什么不可用？

当前只完成了 Web 服务和本地工作区启动，还没有模型凭据。首次界面会引导登录或添加 API Key；本次关闭了引导。这证明服务已监听、页面可打开，不证明模型路由可用。模型配置继续见 DSH-103。

### `npx @deepseek-ai/dsh web` 和本文固定版本命令有什么区别？

官方最小命令不固定版本、默认使用 `127.0.0.1:3080` 并尝试自动打开浏览器；本文的命令固定到 `0.4.0-rc.1`，用 `--no-open` 禁止自动打开，用 `--port 0` 避开端口冲突。两者启动的都是同一个 `web` profile；固定版本的额外参数是为了复现和排错。

## 本章小结

- npm 发布的 `npx @deepseek-ai/dsh web` 是启动 Web UI 的官方最小路径；Web profile 默认只在 `127.0.0.1:3080` 提供本机服务。
- 启动 URL 中的 token 是本次进程的凭据，浏览器换取签名 cookie 后地址不再显示认证参数；不要传播带 token 的 URL。
- 0.4.0-rc.1 的空安装在页面加载后会自动创建并选中 `Default workspace`；这与随包指南的概括不一致，已有历史数据时仍应按实际页面选择工作区。
- Web 服务已启动不等于模型可用。没有模型凭据时输入框可以编辑，但发送按钮禁用；关闭浏览器也不会停止终端中的服务。

## 参考资料

以下官方资料均固定到本次核验的 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-28。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc) 与标签 `dsh-v0.4.0-rc.1`。`npx` 实际输出 `0.4.0-rc.1`。
2. 启动入口：[README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/README.zh.md)，`npx @deepseek-ai/dsh web`、默认地址与源码运行方式。
3. CLI 发布契约：[apps/cli/package.json](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/apps/cli/package.json) 的版本、Node.js `engines` 与 `bin`；[apps/cli/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/apps/cli/README.zh.md) 的 profile 启动语义。
4. Web 服务行为：[packages/bundle/web-app/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/bundle/web-app/README.zh.md)，启动 URL、token 换 cookie、`--no-open`、`--port 0`、拒绝通配 `--host` 与浏览器失败时继续运行。
5. 用户指南与部署边界：[docs/user/guide/index.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/index.zh.md)、[docs/user/guide/public-deployments.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/public-deployments.zh.md)；后者说明 loopback 使用、可信主机与反向代理/公开部署不是同一件事。
6. 本机数据根与环境变量：[packages/util/home-paths/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/home-paths/README.zh.md)（`DSH_HOME`、`DSH_AGENTS_HOME` 的默认值与优先级）、[docs/user/guide/network-proxy.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/network-proxy.zh.md)（测试关闭遥测所用的环境变量）。
7. 默认工作区与首次使用：[packages/api/workspace-controller/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/api/workspace-controller/README.zh.md)、[packages/workspace/workspace/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/workspace/workspace/README.zh.md)、[packages/client/ui-workspace/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-workspace/README.zh.md)，分别说明目录位置、首次初始化资格与空安装自动选中流程。
8. 本章实测与截图：[启动与停止记录](../../../evidence/dsh102-startup-redacted.txt)、[首次进入采集记录](../../../evidence/dsh102-first-run.txt)、[本章图表源 JSON](imges/archify/local-startup-boundary.json)。

## 章节导航

[← 上一篇](../01-what-is-dsh/) ｜ [返回目录](../../../) ｜ [下一篇 →](../03-configure-models/)
