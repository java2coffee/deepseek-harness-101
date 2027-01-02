---
layout: tutorial
title: "DSH-405 · 项目五：用 Schedule 搭建每日项目巡检"
description: "DeepSeek Harness 101 教程：项目五：用 Schedule 搭建每日项目巡检"
---

# DSH-405 · 项目五：用 Schedule 搭建每日项目巡检

> **文章状态：READY**  
> 任务编号：`DSH-405`｜所属模块：模块四 DSH 项目实战｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

项目巡检的难点不在“让 DSH 每天跑一次”，而在于把检查范围、命令、输出和判定标准固定下来，并且在任务运行后能分清“指令已经投递”与“检查真的完成”。本章用一个只读汇总脚本和隔离的 Schedule 任务串起这条链路，最后删除任务并核对隔离存储。

## 学习目标

- 把项目巡检拆成范围有限、命令固定、结果可核对的只读清单，不把“自动改仓库”当作巡检。
- 会用 `schedule_create` 创建每个工作日 09:00、每次新建会话并绑定工作区的巡检任务。
- 会在任务页区分 Rules、Records 和关联会话，并用工具详情确认真实命令输出。
- 会清理教学任务，理解删除任务不删除会话，以及定时投递不保证只读权限。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；系统与浏览器时区 `Asia/Shanghai`；全新的隔离 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：受控模型调用 `schedule_create` 创建每个工作日 09:00、目标 `new` 的巡检任务；在真实 Web 任务页查看规则与 Run now；立即执行创建新会话，会话中真实执行 `node scripts/audit.mjs`，Records 出现一条记录；删除任务后隔离 `storages/schedule.json` 的 `tasks` 为空。未验证真实时钟到期、宿主重启、暂停/编辑、失败处理和其他时区 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环 `127.0.0.1:8804` 上的脚本化受控测试模型：它不执行推理，只按脚本发出 `schedule_create`、`schedule_list` 和 `bash` 调用；界面中的 assistant 文字是脚本内容，`Usage 0 tok` 表示端点未返回真实用量。任务存储、Run now、会话创建、bash 工具执行与记录保存均由 DSH 实际处理。巡检结果数字来自真实运行的脚本输出，但“由脚本化助手组织这些数字”这一点必须在解读时记住。

## 核心内容

### 巡检是清单，不是模糊的“看一看”

巡检任务只携带一段指令，宿主不会替它定义检查范围。因此先把检查项写成可复现的清单：[示例清单](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/05-scheduled-project-audit/examples/audit-checklist.md) 固定了目标工作区、唯一命令 `node scripts/audit.mjs`、四项必需文件、待办标记统计和 `node --test` 的退出码。脚本本身只读取文件并把测试输出解析为 JSON；测试不写文件、不安装依赖、不访问网络。

清单还规定结论长度和失败时的行为：只报告现象与建议，不自动修改源码、不提交、不推送。把动作边界写进任务指令，比在事后追问“为什么它改了文件”更可靠。

### 任务四要素要固定

`schedule_create` 的四个必填参数是 `title`、`prompt`、`rrule` 和 `target`。本章把 `prompt` 写成一条带命令和限制的巡检指令；`target` 使用 `new`，使每次运行都创建独立会话，方便逐次对照；任务绑定 `project-audit-demo` 工作区，新建会话从该工作区开始，并沿用创建任务的会话所用的 `standard` preset。

时间规则使用两行文本：

```text
DTSTART;TZID=Asia/Shanghai:20261230T090000
RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR
```

`DTSTART` 必须是带 `TZID` 或 UTC `Z` 的真实本地时间；浏览器时区只用于解释自然语言请求。宿主关闭期间不调度，因此“工作日 09:00”只在宿主运行时生效。

### Records、会话与任务存储各管一件事

任务页的 Rules 保存名称、指令、目标、工作区和时间；点击 Run now 会按目标立即投递一次，同时保留原下一次计划时间。`new` 目标会在投递时创建名为“每个工作日项目巡检 · 时间”的新会话，详情中的“Latest run session”和 Records 里的同名按钮都能打开它。

Records 只证明指令被持久化到会话收件箱，不证明模型执行了巡检，也不记录执行结果。真正的工作证据在会话里：用户消息标记为 `Automation task`，模型调用 `bash`，工具结果给出 JSON 输出。判定巡检是否通过时，应核对必需文件、标记数量、测试退出码和通过数，而不是只看“有记录”。

删除任务会停止未来投递并删除任务及其已保存的投递记录，但不会删除关联会话或撤回已排队消息。本章删除后，任务页显示 `Task deleted.` 与空态，隔离存储里的 `tasks` 为空，而两个会话（创建任务的会话和巡检会话）仍然保留。

## 操作步骤

### 前置条件

- 使用带 Schedule 服务与 Web 界面的 profile，并确认当前 preset 提供 `schedule_create` 等工具。
- 在隔离的 `DSH_HOME` 中操作，准备 Node.js 和 [示例项目](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/05-scheduled-project-audit/examples/project-audit-demo/README.md) 的副本；不要在真实 profile 里留下巡检任务。
- 模型可以是已配置的真实 provider；本次验证使用受控测试模型，见“环境及版本说明”。

### 1. 先离线验证巡检脚本

```bash
cd examples/project-audit-demo
node --test --test-reporter=tap
node scripts/audit.mjs
```

实际运行的 TAP 摘要为 `# tests 3`、`# pass 3`、`# fail 0`，退出码 0；巡检 JSON 报告必需文件 4/4 存在、待办标记 2 个、测试退出码 0、通过 3、失败 0。先确认脚本可信，再让调度任务调用它；否则调度只会更规律地产生不可信结果。

### 2. 创建任务并核对规则

在隔离会话发送：

```text
在隔离环境中创建一个每个工作日 09:00 的只读项目巡检任务，
目标为每次运行都新建会话，工作区使用当前项目。
只创建并列出任务，不要等待真实到期投递。
```

受控模型实际调用 `schedule_create`，工具返回的核心字段为：

```text
id: schedule-edbb673e-fced-4571-a6a2-fd704ca9b030
rrule: DTSTART;TZID=Asia/Shanghai:20261230T090000
       RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR
scheduledAt: 2026-12-30T01:00:00.000Z
scheduledAtLocal: 2026-12-30T09:00:00+08:00
target.kind: new
status: active
```

随后 `schedule_list` 返回 total=1。点击侧栏 **Automation tasks**，打开任务：Session 为 `New for every run`，Workspace 为 `project-audit-demo`，Repeat 为 `Monday to Friday`，Time 为 `09:00`，Time zone 为 `UTC+08:00 · China Standard Time`，下次运行显示为 2026-12-30 09:00。

### 3. 立即执行并核对工作

打开右侧“…”菜单，选择 **Run now**。等待后详情出现“Latest run session：每个工作日项目巡检 · 2026-12-29 01:09”，侧栏出现未读会话。切换到 **Records**，可见一条 2026-12-29 01:09（界面显示 Dec 29, 1:09 AM）的记录，包含保存的指令与“Latest run session”按钮。

打开该会话：用户消息标记为 `Automation task`；模型调用 `bash` 执行 `node scripts/audit.mjs`；工具详情的 Result 显示项目名、4 个必需文件、`todoMarkers.count: 2`、`tests` 对象；最终脚本化摘要报告必需文件 4/4 存在、待办标记 2 个、测试退出码 0、3 个通过、0 个失败（原文见公开证据）。原始 Agent 仍具有 `Workspace Write` 文件策略，只读是脚本和指令层面的约束，不是调度服务强制授予的只读权限。`audit.mjs` 输出的 `readOnly: true` 是脚本常量，不是运行时写操作检测。

### 4. 删除并核对隔离存储

通过同一菜单选择 **Delete task**，确认框明确说明：会停止触发并删除任务及其保存的投递记录，原会话和消息保留，已排队消息不撤回。确认后界面显示 `Task deleted.`，Enabled 列表为空。核对隔离 `DSH_HOME` 下的 `storages/schedule.json`，`tables.tasks` 为空；由 Run now 创建的巡检会话仍在侧栏，需要的话单独清理。

### 常见失败与清理

如果找不到任务，先确认连接的是创建它的宿主与隔离 `DSH_HOME`；Automation tasks 是跨会话的宿主视图，不是按工作区过滤，工作区只影响新会话的默认目录。如果 Run now 不可用，先看界面提示；常见原因包括刚投递过（最小投递间隔默认一分钟），或已有/复用的目标会话已归档。本章的 `new` 目标每次创建新会话，不受复用运行中会话的限制；不要通过重复创建同名任务绕过限制。若巡检脚本报错或测试失败，回到会话工具详情读取真实输出，再修正脚本或项目，而不是让模型改测试来“变绿”。教学结束后删除任务；删除后决定是否保留会话，二者生命周期不同。

## 技术原理

Schedule 服务把任务持久化在宿主的隔离存储中，按 RRULE、Cron 或引导式时间计算下一次发生时间。投递时宿主恢复或创建目标会话，把指令写入会话收件箱，再追加保存的投递记录；这条路径不调用模型。`new` 目标每次投递创建新会话，创建项保存目标工作区与用于新会话的 preset。

模型真正执行时，仍走 DSH 的 Agent、工具管线与文件策略：`bash` 能运行什么命令取决于 profile、preset、权限预设和审批策略。因此本章的“只读巡检”由三部分共同保证：指令明确限制动作、脚本自身不写入、审核时以工具输出为准。按官方文档，宿主重启后只补发最近一次错过的重复任务；记录保留受天数与条数限制，不是执行历史；这些边界本次未实测。

## 技术图表

![任务规则与目标](images/01-schedule-rule-and-target.png)

*图 1：真实任务页的 Rules。任务“每个工作日项目巡检”的指令要求运行 `node scripts/audit.mjs` 并禁止修改和提交；Session 为 New for every run，Workspace 为 project-audit-demo，Repeat 为 Monday to Friday，Time 为 09:00，Time zone 为 UTC+08:00。*

![投递记录](images/02-delivery-record.png)

*图 2：Run now 后的 Records。只有一条 1:09 AM 的记录，保留指令快照。Latest run session 按钮在裁切下方；它已由任务详情与后续会话验证，记录本身只证明投递，不证明巡检结论。*

![定时投递会话](images/03-scheduled-audit-session.png)

*图 3：打开 Latest run session 后的会话。用户消息标记为 Automation task，脚本化助手给出基于工具输出的摘要：必需文件 4/4、待办标记 2 个、测试退出码 0、3 个通过、0 个失败；界面显示 Usage 0 tok。*

![巡检工具详情](images/04-audit-tool-detail.png)

*图 4：同一会话的 Trajectory 工具详情。左侧有 SCHEDULE REMINDER 上下文；右侧显示 bash 命令 `node scripts/audit.mjs`、JSON 结果中的 `todoMarkers.count: 2`、`tests` 与 bash Schema。*

![删除任务后](images/05-task-deleted.png)

*图 5：确认删除后的任务页。顶部提示 Task deleted.，Enabled 显示 No active automation tasks；左侧仍保留巡检会话与创建任务的会话，说明删除任务不删除会话。*

## 实际案例

本次在隔离 Home 中完成了“创建 → Run now → 核对 → 删除”的闭环：任务为每个工作日 09:00、目标 `new`、绑定 `project-audit-demo`；立即执行创建了新会话，真实 bash 工具执行了只读审计脚本，输出 4/4 文件存在、2 个待办标记、3 个测试通过；Records 显示一条投递记录；删除任务后隔离存储为空。

这个案例证明任务创建、目标绑定、立即执行、新会话、工具执行、记录显示和删除可以在同一环境中工作。它没有证明：真实时间到达、宿主重启后的补投、暂停与修改、审批交互、跨天重复会话、失败通知、外部渠道告警，或只读权限的强制隔离。生产使用时应先在一次性工作区观察若干次，并保守对待自动修改仓库的指令。

## 常见问题

### Records 有记录，为什么不能直接判定巡检通过？

Records 是投递回执，不包含测试退出码或模型结论。必须打开关联会话，查看工具详情中的真实输出与判定。

### 任务能保证巡检不改文件吗？

不能。本次会话仍运行在可写文件策略下，只读是脚本与指令的约定。若需要强制只读，应通过权限、审批或沙箱降低能力，并做独立校验。

## 本章小结

- 巡检先写清单：固定命令、预期字段、失败边界与允许动作，再创建调度任务。
- 用 `new` 目标与工作区绑定把每次巡检分开；Rules、Records 与会话分别回答不同问题。
- 记录只证明投递，工具详情才提供执行证据；只读不是 Schedule 自动保证的权限。
- 删除任务会移除任务与记录，但保留会话；验证清理要直接检查隔离存储。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`，访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 用户指南：[docs/user/guide/schedule.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/schedule.zh.md)。
3. 调度设计与工具：[docs/subsystems/schedule.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/schedule.zh.md)、[packages/schedule/tool-schedule/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/schedule/tool-schedule/README.zh.md)、[packages/client/ui-schedule/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-schedule/README.zh.md)。
4. 工具清单：[docs/tool-catalog.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md) 中的 `schedule_create`、`schedule_list` 与 `schedule_view`。
5. 本文公开证据：[dsh405-scheduled-project-audit.txt](../../../evidence/dsh405-scheduled-project-audit.txt)。
6. 本文示例：[巡检清单与示例项目](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/05-scheduled-project-audit/examples/README.md)、[只读审计脚本](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/05-scheduled-project-audit/examples/project-audit-demo/scripts/audit.mjs)。

## 章节导航

[← 上一篇](../04-office-weekly-report/) ｜ [返回目录](../../../) ｜ [下一篇 →](../06-plugin-package/)
