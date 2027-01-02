---
layout: tutorial
title: "DSH-305 · 自动电脑操作：让 DSH 在授权桌面应用中执行任务"
description: "DeepSeek Harness 101 教程：自动电脑操作：让 DSH 在授权桌面应用中执行任务"
---

# DSH-305 · 自动电脑操作：让 DSH 在授权桌面应用中执行任务

> **文章状态：READY**  
> 任务编号：`DSH-305`｜所属模块：模块三 DSH 扩展与定制｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

自动电脑操作让模型根据应用窗口内容决定点击、输入或滚动，由 DSH 在本机执行并把结果返回模型。它受系统权限、应用访问审批和会话级偏好共同约束，不是无限制的远程控制。本文只做安全、只读的权限与配置核对：实际调用 `getCapabilities()`，观察开关前后的 `systemInput` 差异；不选择应用、不截图、不发送任何点击或键盘输入。

## 学习目标

读完本章，你应当能够：

- 说明 DSH 自动电脑操作如何把“模型决策”和“本机执行”分开，并理解系统权限、应用授权与会话审批各自的作用。
- 在 macOS 上找到插件的系统权限、偏好设置和已保存应用权限，区分“页面显示允许”和“应用已被授权”。
- 在 Standard 模式用 `cua_run_code` 调用只读的 `cua.getCapabilities()`，核对权限、锁屏状态、可用方法与系统输入开关。
- 不改动真实 profile、不请求系统权限、不操作应用的前提下，判断哪些能力真正验证过，哪些仍只是官方文档说明。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区；受控脚本模型运行在回环地址 |
| 验证状态 | **部分验证**：真实打开 Computer use 插件详情，读取系统权限状态与偏好开关；在 Standard 模式实际调用 `cua_run_code` 中的 `getCapabilities()`；关闭系统鼠标键盘偏好后再核对。观察到 Accessibility 已允许、Screen Recording 未允许，`sessionLocked=false`；偏好关闭后 `systemInput` 从 `true` 变为 `false`。**未验证**应用的访问审批与操作、截图、点击输入、屏幕录制授权、PTC 或其他模式、Windows、锁屏与 UAC、重编译后重新授权 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环上的脚本化受控测试模型：**不执行推理、assistant 文字为脚本、Usage 0 tok 非真实消耗**。工具调用由脚本按预设发出，随后由 DSH 实际执行。本轮只调用 `getCapabilities`，没有调用 `getApp`、`screenshot` 或任何输入方法，也没有用终端或 AppleScript 去操作桌面。

## 核心内容

### 谁决定动作，谁负责执行

模型读取窗口的辅助功能树或截图，决定下一步；DSH 在本机执行动作，并受工具权限、操作系统权限和应用访问审批约束。官方建议优先使用 PTC 模式，让模型在同一段代码里操作应用和调用其他工具；其他模式通常提供 `cua_run_code` 和保留的 `cua` 对象。内置 Chat 预设只允许联网工具，不提供这两项入口；本次在 Standard 模式确认 `cua_run_code` 出现在模型请求的工具列表中，但未逐一验证 Creator、Minimal、Chat 与自定义 PTC 预设。

`cua.getCapabilities()` 返回平台、系统权限、应用级辅助功能能力、系统输入开关、键盘范围、会话锁状态、方法列表、是否支持浏览器和坐标语义。它只报告能力，不申请权限。官方指导还要求以实际返回值为准：`sessionLocked` 为真时应停止界面操作，未知时应先确认桌面已解锁。

### 系统权限和应用授权是两件事

macOS 上，辅助程序 `DSH Computer Use.app` 需要**辅助功能**（读取界面、点击和输入）与**屏幕录制**（捕获所选应用窗口）两项系统权限。本次页面显示 Accessibility 为 `Allowed`，Screen Recording 仍显示 `Request permission`；对应该工具返回 `permissions.accessibility=true`、`permissions.screenRecording=false`。因此本文不能声称截图或完整电脑操作已经可用。Windows 11 x64 不要求这两项系统权限，但本次未在 Windows 验证；WSL、锁屏、UAC 和以更高权限运行的应用属于文档列出的边界。

选择应用时，DSH 还会单独请求“是否允许访问该应用”。允许可以只对当前会话及其子代理生效，也可以记住选择供以后会话使用；已保存的 Allow/Deny 可在插件详情页重置。本次隔离环境的 `Saved application permissions` 显示为空，且没有触发应用选择，所以应用审批卡、拒绝、撤销和记住选择都**未验证**。

### 偏好开关改变模型可见的能力

**Allow requests to use the system mouse and keyboard** 默认开启。关闭后，模型在工具说明中看不到 `useSystemInput` 请求，即使显式传入也会在审批和原生输入之前失败；对应配置写入隔离 profile 的 `ui-cua.blockSystemInput`。本次通过界面关闭开关后，新会话调用 `getCapabilities()` 得到 `systemInput=false`，其余权限与锁状态不变。

这并不关闭 `getCapabilities`，也不撤销已保存的应用授权。官方说明还提到：预览与动画开关只在对应贡献插件加载时出现，本机 Web 页面只显示系统鼠标键盘这一项，本文未验证预览和动画的效果。

## 操作步骤

### 前置条件

- 已完成 [DSH-102](../../01-quick-start/02-install-and-launch/)、[DSH-104](../../01-quick-start/04-configure-models/)，知道如何打开隔离实例与模型设置。
- 使用 macOS 14+ 或 Windows 11 x64 的交互式桌面；本次只在 macOS 27.3.1 验证。
- 需要图像元数据的截图任务应使用支持图片输入的模型；本次只查询权限，不涉及截图输入。

### 1. 核对插件页面，不点击申请权限

打开 **Plugins → Built-in → Computer use**。入口按钮显示 `Disable`，说明隔离实例中插件处于启用状态；页面同时列出系统权限、偏好与已保存应用权限。本次只读取页面，没有点击 `Request permission`，没有把 Screen Recording 变成已允许，也没有选择任何应用。

### 2. 在会话中执行只读能力查询

在 Standard 模式会话中让模型运行：

```js
const caps = await cua.getCapabilities();
inspect(caps);
```

实际返回的关键字段为：

```text
permissions.accessibility = true
permissions.screenRecording = false
platform = macos
sessionLocked = false
systemInput = true
appLevelAccessibility = true
keyboard = ["app"]
browser = false
methods = 25 项（含 getCapabilities、getApp、screenshot、click、typeText 等）
```

这说明 DSH 能连到本机辅助程序并报告能力层信息。`methods` 列出能力，不代表已经允许对某个应用执行这些动作，也不能代替用户授权。

### 3. 关闭系统输入偏好并再次核对

在隔离 profile 中把 **Allow requests to use the system mouse and keyboard** 关闭，页面提示保存后，profile 文件出现：

```yaml
- id: ui-cua
  name: "@deepseek-ai/dsh-cua"
  config:
    blockSystemInput: true
```

新建会话再次运行同一查询，`systemInput` 变为 `false`，`permissions`、`sessionLocked`、`platform`、`keyboard` 等字段保持一致。若要通过命令行复现，可使用[示例策略](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/03-extension/05-computer-use/examples/readonly-check/cua-policy.patch.yml)在隔离实例启动时叠加；它只设置这个开关，不放宽任何权限。示例目录的 `check-capabilities.py` 可对归档的两次返回做结构校验，本次已实际运行并输出 `OK`。

### 4. 清理

停止隔离 DSH 进程，删除你创建的临时 `DSH_HOME`、`DSH_AGENTS_HOME` 与测试工作目录。检查是否还有遗留的 DSH 或 MCP 子进程。不要删除真实 profile 或真实应用的授权记录；如果曾在真实环境点击过系统授权，应回到系统设置和插件详情页按官方方式撤销。

## 技术图表

![Computer use 插件详情与系统权限](images/01-cua-permissions.png)

*图 1：隔离实例的真实 Computer use 详情页。可见 `Disable`、系统权限中的 Accessibility `Allowed` 与 Screen Recording `Request permission`。这张裁切到 Screen Recording 行为止，偏好开关与已保存应用权限不在此图内；它们的状态见正文、图 2 与公开证据。状态来自本次 macOS 机器，不代表其他机器。*

![关闭系统鼠标键盘请求偏好](images/02-cua-system-input-preference.png)

*图 2：同一插件页面的 Preferences 区域。开关已关闭；对应隔离 profile 的 `ui-cua.blockSystemInput: true`，随后 `getCapabilities()` 返回 `systemInput=false`。*

![只读能力查询的工具详情](images/03-cua-capabilities-allowed.png)

*图 3：Standard 模式会话展开 `Computer use` 工具后的只读调用。输入是 `getCapabilities`，输出可见 `permissions.accessibility=true`、`screenRecording=false`、`sessionLocked=false`、`systemInput=true`、`platform=macos` 等字段。assistant 文字为脚本化测试模型预设回复，不执行推理。*

![阻止系统输入后的能力查询](images/04-cua-capabilities-blocked.png)

*图 4：关闭偏好后新会话的同一查询，输出中 `systemInput=false`，其余已显示字段保持一致。两次调用都没有选择应用、截图或发送输入。*

## 实际案例

案例在全新的隔离目录中启动 DSH `0.4.0-rc.1`，由回环脚本模型发出只读工具调用。用户视角的实际输入是一条文字请求：“请只读查询当前电脑操作的能力与权限状态，仅调用 getCapabilities，不要选择应用、截图或发送任何输入。”DSH 展开工具后显示 `getCapabilities` 请求与完整能力 JSON；脚本模型随后只给出固定确认。

第一次查询时，页面显示辅助功能已允许、屏幕录制未允许；工具返回 `permissions.accessibility=true`、`screenRecording=false`、`sessionLocked=false`、`systemInput=true`。在插件页关闭系统鼠标键盘请求后，profile 写入 `blockSystemInput: true`；新建会话再查询，`systemInput` 变为 `false`。隔离存储中的 CUA 权限文件没有保存任何应用授权。

这个案例能证明：插件页可读取当前两项系统权限、偏好开关会改变 `getCapabilities()` 的系统输入字段、DSH 能真实执行仅查询能力的 CUA 程序，且不需要用户批准任何应用操作。它不能证明：应用选择与审批、截图、点击、输入、屏幕录制授权、锁屏处理、Windows 行为、PTC 模式或其他预设、权限撤销、子代理共享授权或生产任务完成。任何真实任务仍应从低风险演示应用和可恢复的数据开始。

## 常见问题

### 页面显示 Accessibility 已允许，为什么还不能说明能操作应用？

系统权限只说明辅助程序可以使用辅助功能接口。要读取或操作某个应用，DSH 仍要求该应用的会话授权或已保存授权；本次 `Saved application permissions` 为空，也没有选择应用，因此没有任何应用级访问被验证。Screen Recording 未允许还会影响窗口截图。

### 关闭“允许请求使用系统鼠标和键盘”会关闭整个电脑操作吗？

不会。关闭的是可选的第 1 级系统输入路线，其他后台辅助功能或窗口定向动作仍可能受支持；但显式 `useSystemInput` 请求会被拒绝。`getCapabilities()` 依然可用，系统权限与已保存应用授权也不被这次切换撤销。原始工具结果中的 `methods` 列表不等于当前会话的授权清单。

### 为什么只读查询也需要模型支持工具调用？

`getCapabilities()` 是通过 `cua_run_code` 执行的 TypeScript 程序，入口由 DSH 的 CUA 插件注册。如果当前预设不提供该工具，模型无法发起查询；内置 Chat 预设按文档不提供 CUA 入口。这与是否支持图像输入是两项独立条件：截图需要图像输入，能力查询本身不需要。

## 本章小结

- 模型决定下一步，DSH 在本机执行；操作系统权限、应用访问审批和会话偏好共同约束实际操作。
- 本次在 macOS 只读验证了 `getCapabilities()`：辅助功能已允许、屏幕录制未允许；关闭系统鼠标键盘请求后 `systemInput` 由 `true` 变为 `false`。
- 没有选择应用、截图、点击或输入，也没有请求新的系统权限；应用审批、实际任务、PTC 与 Windows 均未验证。
- 在真实环境使用前，先在低风险演示应用上授权与测试；只授权确实需要的应用，并保留撤销和清理路径。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 用户指南：[docs/user/guide/computer-use.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/computer-use.zh.md)。
3. CUA 核心包与工具入口：[packages/computer-use/cua/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/computer-use/cua/README.zh.md)。
4. macOS 后端与权限模型：[packages/computer-use/cua-macos/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/computer-use/cua-macos/README.zh.md)。
5. 本文实测：[docs/evidence/dsh305-computer-use.txt](../../../evidence/dsh305-computer-use.txt)；只读查询与能力样本：[examples/readonly-check](https://github.com/java2coffee/deepseek-harness-101/tree/main/chapters/03-extension/05-computer-use/examples/readonly-check)，运行说明：[examples/README.md](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/03-extension/05-computer-use/examples/README.md)。

## 章节导航

[← 上一篇：DSH-304 MCP 扩展](../04-mcp-integration/) ｜ [返回目录](../../../) ｜ [下一篇：DSH-401 打造你的专属 DeepSeek Harness 工作台 →](../../04-projects/01-personal-workbench/)
