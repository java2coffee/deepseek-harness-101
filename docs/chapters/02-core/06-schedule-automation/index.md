---
layout: tutorial
title: "DSH-206 · Schedule 自动化：把提醒和重复任务交给 DSH"
description: "DeepSeek Harness 101 教程：Schedule 自动化：把提醒和重复任务交给 DSH"
---

# DSH-206 · Schedule 自动化：把提醒和重复任务交给 DSH

> **文章状态：READY**  
> 任务编号：`DSH-206`｜所属模块：模块二 DSH 核心功能｜最后更新：2026-12-28  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

Schedule 让 DSH 在宿主运行时按规则把一条指令投递到会话。它不是在后台替你执行外部通知，也不是“任务已完成”的记录系统。理解任务的规则、目标、下一次运行时间和投递记录，才能判断提醒是否真的生效；理解宿主关闭、归档和保留规则，才能设计不留下垃圾任务的演示。

## 学习目标

读完本章，你应当能够：

- 理解 Schedule 是宿主调度服务：按规则投递指令，不保证模型完成工作，也不提供外部通知渠道。
- 会用模型工具或自动化任务页面创建、查看、立即执行和删除提醒，并了解修改入口。
- 区分计划时间、投递记录和模型执行结果，不把“已投递”当成“已完成”。
- 知道宿主停止、会话归档、最小投递间隔与保留规则等边界，并清理测试任务。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；系统与浏览器时区 `Asia/Shanghai`；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：受控模型实际调用 `schedule_create` 创建每天 09:00（Asia/Shanghai）的提醒，并用 `schedule_list` 核对；在真实 Web 任务页打开详情、查看规则、点击 Run now，验证首次投递创建新会话并产生一条记录；通过菜单删除并确认，隔离存储中的任务为空。未验证真实到期触发、暂停/恢复/修改、一次性规则、时区与 DST 边界、宿主重启后的补投及保留窗口；其余边界见公开证据。模型侧为脚本化受控测试模型 |
| 最后验证日期 | 2026-12-28 |

受控测试模型只按脚本发出 `schedule_create` 与 `schedule_list` 调用，不执行推理。调度存储、任务页、立即执行与会话创建由 DSH 实际处理。投递到新会话后，受控模型只回复确认，没有执行提醒中要求的测试检查。界面里的 `Usage 0 tok` 不代表真实 token 消耗。

## 核心内容

### Schedule 投递的是指令，不是完成结果

Schedule 服务按规则把 `prompt` 作为定时消息投递到目标会话。任务有名称、指令、时间规则、目标和状态；宿主负责持久化与下一次发生时间。任务运行记录确认消息已持久化到会话收件箱，**不表示模型完成了所请求的工作**。即使记录显示已投递，模型可能还在等待、失败、被中断，或者根本没有开始。

同样，记录不是外部通知渠道。它不会替你发邮件或聊天消息，也不保证恰好投递一次：官方明确说明，收件箱持久化后崩溃或任务写入失败可能留下已投递但未记录的消息，从而重复投递。宿主关闭时会丢弃仍在收件箱中等待的消息，已保存的记录仍保留。

### 两种入口，一套任务

在对话中，`standard`、`cordis`、`ptc` 等 preset 提供 `schedule_create`、`schedule_list`、`schedule_view` 与 `schedule_edit`。模型创建任务必须得到用户的明确请求；创建或修改工具的共享提示要求只在用户授权时操作。子代理虽然可能看到工具，但每个调用都会被拒绝。

另一条路径是侧栏的 **Automation tasks** 页面：可以手动创建、编辑、暂停、恢复、查看和删除，浏览或这些修改不会选择、激活相应会话，也不会发送指令；**Run now** 才会按目标投递一次。页面按任务名称、指令或关联会话搜索，用 Enabled、Paused、Ended、All 过滤；每行显示频率、下次计划时间或暂停/结束状态。本次使用模型创建任务，再用任务页验证详情与操作。

### 规则、目标与工作区

`schedule_create` 的四个必填参数是 `title`、`prompt`、`rrule` 与 `target`。`rrule` 必须恰好包含一行 `DTSTART` 和一行 `RRULE`，例如：

```text
DTSTART;TZID=Asia/Shanghai:20261229T090000
RRULE:FREQ=DAILY
```

`DTSTART` 必须是真实存在的本地时间，并带 UTC `Z` 或 IANA `TZID`；不能使用浮动本地时间、数字偏移或仅日期。重复时遵循 IANA 时区的本地钟点，跳过不存在的本地时间，重复出现的时间取较早者。

`target` 有三种：`this_session` 投递到当前会话；`new_once` 在首次投递时创建一个新会话并在之后复用；`new` 每次投递创建一个新会话。任务还可以关联 Workspace，使新建会话进入该工作区。本次选择 `new_once`，并关联临时工作区。手动创建页初始为 Create and reuse，还显示 Workspace 与 Run time；UI 的小时、分钟控件生成 RRULE，自定义规则还支持带显式时区的 Cron。

### 生命周期与清理

任务是持久记录。一次性任务在投递后仍保留到显式删除；重复任务在规则的最后发生时点后结束。暂停和结束的任务不参与调度，但仍能在过滤器中找到。立即执行会现在投递一次并保留下次计划运行；它可能因最小投递间隔、会话归档或已有投递正在执行而暂时不可用。

删除会同时移除任务及其已保存的投递记录，但**不会删除关联会话和已进入收件箱的消息**。本次删除后隔离存储的 `tasks` 为空，但由立即执行创建的新会话仍留在侧栏，用于说明这一区别。

## 操作步骤

### 前置条件

- 已完成 [DSH-103](../../01-quick-start/03-dsh-desktop-usage/)，了解会话与工作区。
- 使用带 Schedule 服务的 Web profile，并确认当前 preset 提供提醒工具。
- 只在隔离环境做实验；不要向真实用户环境创建忘记删除的定时任务。

### 1. 明确请求创建提醒

在 Standard mode 会话中发送：

```text
请在隔离环境中创建一个每天 09:00 的提醒，帮我们核对示例仓库的 slugify 测试状态；
目标为首次运行时新建对话并在之后复用。
只记录任务并读取任务列表，不要等待真实到期投递。
```

模型实际调用 `schedule_create` 后，工具返回：

```text
scheduledAt: 2026-12-29T01:00:00.000Z
scheduledAtLocal: 2026-12-29T09:00:00+08:00
status: active
target.kind: new_once
```

随后 `schedule_list` 返回 total=1。界面任务卡片显示“每天核对 slugify 测试 / Daily at 09:00 (UTC+08:00 · China Standard Time) / Open”。

### 2. 在任务页核对规则

点击侧栏 **Automation tasks**，在 Enabled 中打开任务。详情应显示下次运行时间、Session=Create and reuse、Workspace、Repeat=Every day、Interval=1、Time=09:00、Time zone，以及 Linked session=Pending creation。这里的 Next scheduled time 是浏览器时区的钟点；若规则使用其他时区，页面会标出规则时区。

### 3. 立即执行并区分投递与完成

从右侧“…”菜单选择 **Run now**。本次新会话被创建，任务标题用作会话名，详情中的会话变为 Current linked session，Linked session 出现可打开的同名会话；下次计划时间保持不变。切换到 Records，看到一条记录：时间为 2026-12-28 23:02（界面显示 11:02 PM），带保存的指令与 Linked session 按钮。

注意这条记录只说明指令已投递到新会话的收件箱。受控模型并没有执行 slugify 检查；记录仍然存在。不要把“有记录”或“已经打开会话”误读为“任务完成”。

### 4. 删除并验证清理

通过同一菜单选择 **Delete task**，确认对话框会说明删除任务与记录、保留会话与消息、不撤回已排队消息。点击 Confirm deletion 后界面显示 `Task deleted.`。在隔离存储中核对任务列表已为空。若任务页仍短暂显示已删除的行，按官方说明它会在成功查询确认剩余任务后消失。

### 常见失败与清理

如果任务没有按预期触发，先确认宿主仍在运行、下一次计划时间在未来、任务未暂停/结束、关联会话未归档。若 Run now 不可用，检查是否刚投递过、是否正在执行或会话已归档；不要重复创建同名任务绕过限制。测试结束后删除任务，并决定是否保留关联会话；删除任务不会自动删除会话。

## 技术原理

Schedule 将任务保存在宿主的隔离存储中，按 RRULE、Cron 或引导式时间类型计算下一次发生时间。下一次运行时间是计划时间与宿主最早允许投递时间中较晚的一项；复用会话或每次新建目标有最小投递间隔，默认一分钟。投递需把消息持久化到目标会话收件箱后才追加记录，因此历史只证明投递，不证明执行。

重复规则遵循 IANA 时区；本地钟表时间在夏令时缺口处跳过，在重叠处取较早时刻。宿主重启后只补发逾期的一次性提醒或每条重复任务最近错过的一次；停机期间不会调度。记录保留受天数与条数限制，分页只限制每次返回数量，不限制保留历史或指令字节数。删除与关联会话解耦，归档会话也会拒绝投递。

## 技术图表

![自动化任务页](images/01-schedule-task-list.png)

*图 1：真实的 Automation tasks 页面。Enabled 过滤下显示任务“每天核对 slugify 测试”、频率 Daily at 09:00 与下次计划时间 Dec 29, 2026, 09:00。*

![任务规则与操作菜单](images/02-schedule-rule-and-actions.png)

*图 2：同一任务在隔离会话中的详情。可见 Create and reuse、Workspace、Every day、Interval、09:00、Time zone=UTC+08:00 · China Standard Time，以及 Run now / Delete task 菜单。规则时区 Asia/Shanghai 与 Linked session：Pending creation 见正文和公开证据，未出现在这张裁切内。*

![投递记录与关联会话](images/03-delivery-record.png)

*图 3：点击 Run now 后的 Records。记录时间为 2026-12-28 23:02（界面显示 11:02 PM），包含任务标题、保存的指令与 Linked session 按钮。它确认投递，不确认模型完成工作；完整实测见 [公开证据](../../../evidence/dsh206-schedule.txt)。*

## 实际案例

案例在隔离环境中创建了一个每天 09:00 的提醒，目标为首次投递创建并复用会话；实际调用 Run now，观察到新会话、Current linked session 与一条记录；随后确认删除，并核对隔离任务存储为空。任务没有按真实时钟到期触发，而是通过立即执行验证了投递路径。

这次案例能证明的是：任务创建、列表、详情渲染、立即执行、新会话创建、记录显示与删除可以在同一隔离环境中完成，且删除确实从存储移除了任务。不能证明的是：暂停与恢复、手动编辑、一次性规则、重复投递的会话复用、真实时间到达、宿主重启补投、时区与 DST、会话归档或通知外部渠道。实际任务若要在生产使用，应先在小范围测试规则与保留策略，并明确“投递成功”不是“工作成功”。

## 常见问题

### Records 里有记录，为什么不能说任务完成了？

Records 保存的是指令写入会话收件箱的回执，不是模型执行历史。本次受控模型只回复确认，没有执行检查，记录仍然存在。要判断工作完成，应打开关联会话，查看模型工具执行结果与验收证据。

### 删除任务会删除会话或撤回队列里的消息吗？

不会。删除只移除任务及其已保存的投递记录；关联会话和已进入收件箱的消息保留，已经排队的消息也不会撤回。若需取消会话中的后续工作，要在会话里处理。

### 宿主关闭后会补发吗？

宿主关闭期间不会调度；重启后会检查存储的任务，补发逾期的一次性提醒，或每条重复任务最近错过的一次。不会补发所有历史错过时点，也不保证恰好一次投递。

## 本章小结

- Schedule 是宿主调度：按规则把指令投递到会话；投递记录不等于执行结果。
- 模型工具与 Automation tasks 页面管理同一套任务；创建或修改要有用户明确授权。
- 规则要使用真实存在的时间与时区；目标是 this_session、new_once 或 new。
- 删除任务不删除会话或撤回队列消息；宿主停止、归档与最小间隔都会影响投递。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-28。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 用户指南：[docs/user/guide/schedule.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/schedule.zh.md)。
3. 调度服务：[packages/schedule/schedule/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/schedule/schedule/README.zh.md)、[docs/subsystems/schedule.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/schedule.zh.md)。
4. 工具与页面：[packages/schedule/tool-schedule/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/schedule/tool-schedule/README.zh.md)、[packages/client/ui-schedule/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-schedule/README.zh.md)。
5. 工具清单：[docs/tool-catalog.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md) 中的 `schedule_create`、`schedule_list`、`schedule_view` 与 `schedule_edit`。
6. 本文实测：[dsh206-schedule.txt](../../../evidence/dsh206-schedule.txt)。

## 章节导航

[← 上一篇](../05-web-image-office/) ｜ [返回目录](../../../) ｜ [下一篇 →](../../03-extension/01-profiles-and-plugin-management/)
