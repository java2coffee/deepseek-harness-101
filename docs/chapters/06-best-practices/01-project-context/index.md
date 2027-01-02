---
layout: tutorial
title: "DSH-601 · 项目上下文设计：用 AGENTS.md、工作区与 Skills 建立稳定协作边界"
description: "DeepSeek Harness 101 教程：项目上下文设计：用 AGENTS.md、工作区与 Skills 建立稳定协作边界"
---

# DSH-601 · 项目上下文设计：用 AGENTS.md、工作区与 Skills 建立稳定协作边界

> **文章状态：READY**  
> 任务编号：`DSH-601`｜所属模块：模块六 DSH 最佳实践｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

DSH 交给模型的“项目背景”并不是模型自己翻仓库得来的。指令插件按目录链收集 `AGENTS.md`，把基线或增量作为带来源的上下文消息注入请求；Skill 则先只给出名称和描述，等模型调用 `skill` 工具时才把正文放进工具结果。把这两条路径分清，才能让项目约定稳定生效，而不是靠每次提示词重复。

## 学习目标

读完本文后，你将能够：

- 说明 DSH 首轮请求的指令基线由用户全局链和项目链组成，并知道项目根如何被识别。
- 解释子目录指令在什么时机进入下一次请求，以及更新、移除通知如何观察和验证。
- 区分 `AGENTS.md`（持久约定）与 Skill（按需加载的任务方法），为仓库安排合适的边界。
- 识别指令文件的容量与安全限制，不把项目规则当作权限或沙箱的替代品。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：示例自测 3 项通过；受控运行验证首轮基线、读取子目录后新增、Skill 目录与 `skill` 工具加载；另一隔离运行验证 `Updated instructions` 与 `Instructions removed`。模型侧为脚本化受控测试模型，未验证真实模型、平台差异、预算截断与用户显式 `/name` 调用 |
| 最后验证日期 | 2026-12-29 |

本机回环上的受控测试模型只按预设发出工具调用，不执行推理；截图中的 assistant 文字由脚本产生，工具执行与上下文注入由 DSH 实际完成。界面中的 `Usage 0 tok` 表示端点没有返回 usage，不代表真实 token 消耗。

## 核心内容

### 首轮请求先得到有边界的指令基线

首次符合条件时，DSH 会向会话追加一条持久的用户角色上下文消息。它先放用户全局指令链：`$DSH_HOME/AGENTS.md`，然后是 `<agentsHome>/AGENTS.md`；再按从宽泛到具体的顺序放项目指令链：从项目根到会话工作目录，每个目录中的 `AGENTS.md`、`CLAUDE.md`，以及之后加载的 `AGENTS.local.md`、`CLAUDE.local.md`。同一候选组内去掉首尾空白后内容完全相同的文件只渲染一份；默认从会话工作目录向上寻找最近的 `.git` 祖先作为项目根，只有标记确认不存在时才继续上溯。

官方基础组合给每条链 65,536 字节预算；超出时先省略较宽泛的文件，最后才截断最具体的一份，并可能给出 `Workspace instruction budget` 通知。因此，不断膨胀的规则会让部分内容在模型看到之前就被舍去。

在本次运行中，隔离的 `DSH_AGENTS_HOME/AGENTS.md` 提供两条用户全局规则，示例仓库根目录再提供 `AGENTS.md`。首个任务请求里同时出现 `Instructions from: $DSH_AGENTS_HOME/AGENTS.md` 与 `Instructions from: AGENTS.md`，但没有 `packages/demo/AGENTS.md`。在 Trajectory 中打开对应的 CONTEXT 行，来源标为 `Agent-instructions`，可以看到完整基线。

### 子目录指令按文件操作逐步发现

DSH 不会在首轮请求里预加载所有子目录的规则。只有当成功的第一方 `read`、`write` 或 `edit` 调用到达更深目录，下一次请求才会追加一条带来源的消息，例如 `Additional instructions from: packages/demo/AGENTS.md`。它说明规则适用于哪个子树，并继续遵守更具体指令优先的顺序。

触发方式是有意的：DSH 跟随的是结构化文件系统操作，而不是 shell 导航。`bash` 里的 `cd` 不会触发同样的发现，因为每次 shell 调用都是新进程，DSH 不解析 shell 状态来发现目录。需要子目录规则时，应让会话通过 `read`、`write` 或 `edit` 真正接触该目录中的文件。

已加载的规则也会被对账：内容变化时追加 `Updated instructions from: <path>`，消失或成为较早候选重复项时给出 `Instructions removed: <path>`；恢复会话同样对账基线。本次在第二个隔离实例中先编辑子目录规则，下一次请求即出现带新规则标记的 `Updated instructions from: packages/demo/AGENTS.md`；再用 `bash` 删除该文件，并再次成功读取子目录文件，下一次请求出现 `Instructions removed: packages/demo/AGENTS.md`。删除由 `bash` 执行，让变化可见的是随后成功的 `read`。

### Skill：目录条目与按需加载的正文

Skill 与指令文件分工不同。指令文件适合放“在这个仓库里始终成立的约定”，例如测试命令、修改范围和审核要求；Skill 适合放“需要时再执行的完整方法”，例如发布说明的写作步骤。项目 Skill 默认从项目根的 `.dsh/skills`（rank 100）和 `.agents/skills`（rank 200）发现，用户根是 `$DSH_HOME/skills`（400）与 `<agentsHome>/skills`（500）；同层同名条目按 rank 裁决。Skill 可以是 `<name>/SKILL.md` 目录包或顶层 `<name>.md`，不会递归扫描；frontmatter 必须有 kebab-case 的 `name` 与 `description`。

发现阶段只把名称与描述放进会话目录。模型在首次请求的 `<available_skills>` 中看到摘要，但摘要不是正文；调用 `skill` 后，完整指令才以 `<skill_content>` 返回，并附带资源基址。用户也可用 `/name` 显式调用用户可调用的 Skill，此时正文直接作为指令上下文注入。

本次示例把 Skill 放在仓库的 `.agents/skills/release-note-helper/SKILL.md`。首个任务请求的 `<available_skills>` 已列出它的名称与描述；在输入框中键入 `/release` 时，补全列表只显示这一条项目 Skill。受控模型随后调用 `skill {"name":"release-note-helper"}`，工具结果包含 `<skill_content name="release-note-helper">`、技能目录和四步正文。这说明“目录可见”与“正文已加载”是两个状态。

### 把规则写在正确的地方

根目录的 `AGENTS.md` 写全仓库都成立的约束：常用命令、依赖限制、变更范围和审核方式；子目录文件只写该子树额外需要的内容。不要逐层复制同一段规则，也不要写无法检查的口号，改用真实脚本命令和明确验收条件。个人路径、临时偏好与凭据不放入共享规则，可放在不入库的本地 overlay。

规则文本只是指导，不是执行机制：它不能覆盖更高优先级的系统、开发者或用户直接指令，也不能阻止已获允许的工具调用。官方限制还说明，作为符号链接的指令文件会跟随目标；限制文件访问应使用文件策略、沙箱和审批，见 [DSH-603](../03-security-and-reproducibility/)。

## 操作步骤

### 前置条件

- 已完成 [DSH-103](../../01-quick-start/03-dsh-desktop-usage/) 与 [DSH-303](../../03-extension/03-skills-and-agent-presets/)，了解工作区、标准模式与项目 Skill。
- 本机有 Node.js；本次验证版本为 `v26.14.0`。
- 全程使用临时目录与全新的 `DSH_HOME`、`DSH_AGENTS_HOME`，不要指向真实的 `~/.dsh` 或 `~/.agents`，也不要在示例中放入真实凭据。

### 1. 准备示例仓库

从教程仓库复制本章示例，在副本中初始化 Git 并运行自测：

```sh
cd chapters/06-best-practices/01-project-context
cp -R examples /tmp/dsh601-demo
cd /tmp/dsh601-demo
git init
git config user.name "DSH Tutorial Test"
git config user.email "test@example.invalid"
git add .
git commit -m "chore: add project context fixture"
node --test
```

本次实际输出为 `tests 3`、`pass 3`、`fail 0`，进程退出码 0。仓库根有 `AGENTS.md`，`packages/demo/AGENTS.md` 只作用于子目录，项目 Skill 位于 `.agents/skills/release-note-helper/SKILL.md`。

### 2. 准备隔离的指令目录并启动 DSH

把用户全局夹具复制到隔离的共享 agents 根目录，然后把 `HOME`、`DSH_HOME`、`DSH_AGENTS_HOME` 全部指向临时目录：

```sh
export HOME=/tmp/dsh601-home
export DSH_HOME=/tmp/dsh601-dsh-home
export DSH_AGENTS_HOME=/tmp/dsh601-agents
export DSH_TELEMETRY_DISABLED=1
mkdir -p "$HOME" "$DSH_HOME" "$DSH_AGENTS_HOME"
cp /tmp/dsh601-demo/user-global-AGENTS.md "$DSH_AGENTS_HOME/AGENTS.md"
dsh --profile web --no-open
```

隔离的 `DSH_HOME` 不包含本机模型配置；请按 DSH-104 配置模型，或像本次验证一样使用受控测试提供方。

### 3. 发送任务并核对三层上下文

在工作区中加入 `/tmp/dsh601-demo`，选择标准模式，使用默认 `Workspace Write`，发送：

```text
读取 packages/demo/src/demo.js，列出当前适用的 AGENTS.md，然后按 release-note-helper Skill 的步骤起草一条发布说明，只描述仓库中真实存在的内容。
```

在 Trajectory 依次检查首轮基线的用户全局与项目根规则、读取子目录文件后新增的指令，以及 `skill` 结果是否包含正文；在 Chat 输入框键入 `/release`，检查补全列表是否只列出项目 Skill。本次主运行显示 `1 turns 3 steps`，没有修改文件或审批。

### 4. 可选：验证更新与移除通知

在另一个全新会话中，先读取子目录文件，再用 `edit` 修改 `packages/demo/AGENTS.md`；下一次请求应出现 Updated 通知。然后用 `bash` 删除该文件，并再次成功读取子目录中的文件；下一次请求应出现 Removed 通知。本次刷新运行显示 `1 turns 4 steps`。不要把这条路径当成单靠 `bash cd` 或 `bash rm` 就能触发的机制。

### 常见失败与清理

- 首轮看不到用户全局规则：确认 `DSH_AGENTS_HOME` 指向包含 `AGENTS.md` 的目录，且启动进程使用的就是这些环境变量。
- 子目录规则不出现：确认仓库根有 `.git`，会话工作目录在根下方，并有一次成功触达该子目录文件的 `read`、`write` 或 `edit`。
- Skill 不在列表中：检查 `SKILL.md` 的 frontmatter、kebab-case 名称和文件位置；它必须直接位于 `.dsh/skills` 或 `.agents/skills` 下，不能嵌套。
- 清理时先退出 DSH，再删除 `/tmp/dsh601-*` 临时目录；不要在真实 profile 上重复本章实验。

## 技术图表

![Trajectory 中显示的用户全局与项目根指令基线](images/01-instruction-baseline.png)

*图 1：Trajectory 的 CONTEXT 详情，来源为 `Agent-instructions`。首轮基线包含 `$DSH_AGENTS_HOME/AGENTS.md` 的用户全局规则与项目根 `AGENTS.md`；左列可见后续 read 和 `skill` 调用。*

![读取子目录文件后新增的 packages/demo/AGENTS.md 指令](images/02-nested-instruction.png)

*图 2：成功读取 `packages/demo/src/demo.js` 后，下一次请求出现 `Additional instructions from: packages/demo/AGENTS.md`；右侧详情展示该文件的完整规则。*

![输入 /release 后只列出项目 Skill release-note-helper](images/03-project-skill-menu.png)

*图 3：输入 `/release` 后的补全列表，只显示项目级 Skill `release-note-helper` 及其描述；界面同时显示当前权限 Workspace Write 与 Controlled Test Model。*

![skill 工具详情中的 payload 与结果](images/04-skill-tool-detail.png)

*图 4：`skill` 工具详情显示 payload `{"name":"release-note-helper"}` 与 `<skill_content>` 结果。正文后半段因抽屉高度未在裁切内完整显示，完整工具结果见公开证据。*

## 实际案例

本章夹具是一个可运行的 Node.js 小仓库：根 `AGENTS.md` 要求运行 `node --test`、不加第三方依赖、只在 `packages/demo` 内修改；`packages/demo/AGENTS.md` 进一步要求源码不依赖、只导出命名函数，并使用 `release-note-helper`。Skill 正文要求阅读变更记录与源码、只列用户可见变化、按 Added/Changed/Fixed 三段输出并引用文件路径。

主运行与刷新运行共同给出下面的请求级证据：

| 时点 | 下一次模型请求中的相关上下文 |
| --- | --- |
| 首次任务请求 | 用户全局 `AGENTS.md` 与项目根 `AGENTS.md`；无子目录指令 |
| 首次成功读取 `packages/demo/src/demo.js` 后 | 新增 `Additional instructions from: packages/demo/AGENTS.md` |
| 运行 `edit` 修改子目录 `AGENTS.md` 后 | `Updated instructions from: packages/demo/AGENTS.md`，含规则标记 v2 |
| `bash rm` 删除文件并再次成功 `read` 子目录文件后 | `Instructions removed: packages/demo/AGENTS.md` |

受控运行中没有出现审批；`read`、`edit`、`bash` 与 `skill` 都由 DSH 实际执行。主任务结束时对话历史包含 4 次模型请求（其中一次为标题请求），工具定义 32 个；界面显示 `1 turns 3 steps`。这只是 DSH 加载与刷新机制的证据，不是真实模型理解能力的评测。受控脚本给出的总结不作为规则遵循程度的证明。

未验证包括真实模型是否遵守规则、更深嵌套、内容去重、`CLAUDE.md` 与本地 overlay、预算截断、符号链接、切换工作目录或执行宿主、恢复会话、`/name` 调用以及同名 Skill 冲突。

## 常见问题

### 首轮请求没有出现读取 AGENTS.md 的工具调用，模型为什么仍拿到了规则？

指令是作为用户角色的上下文消息注入的，不是 `read` 工具的结果。Trajectory 里的 CONTEXT 行会标明来源 `Agent-instructions`；打开详情即可看到实际文本。不要把“工具调用列表里没有读取该文件”误判为“上下文里没有”。

### 修改 AGENTS.md 后需要重启 DSH 吗？

不需要。官方实现没有持续监视外部编辑，而是在之后成功的文件操作或恢复会话时对账；本次编辑后未重启就看到了 Updated 通知。没有后续文件操作时不要期待立即生效。

### 能用 AGENTS.md 禁止危险命令或限制文件访问吗？

不能。规则文本不覆盖系统、开发者或用户直接指令，也不能撤销工具已获得的权限；可靠边界应来自沙箱、文件策略与审批。

## 本章小结

- 首轮请求的基线由用户全局链与项目链组成；项目链从项目根到会话工作目录，按具体程度保留预算内的文件。
- 子目录指令在成功的第一方文件操作触达该目录后，于下一次请求成为增量上下文；编辑与删除会产生 Updated、Removed 通知，shell 导航本身不触发。
- Skill 的目录只提供名称和描述，调用 `skill` 工具才会把正文放进工具结果；稳定约定放 `AGENTS.md`，可复用流程放 Skill。
- 指令文件有预算且不是安全边界。写可检查的短规则，并用 Trajectory 的 CONTEXT 详情和请求记录核对实际加载了什么。

## 参考资料

以下官方资料均固定到本次核验的 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 指令加载与刷新：[packages/context/agent-instructions/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/context/agent-instructions/README.zh.md)。
3. 项目指令文件编写约定：[docs/AGENTS.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/AGENTS.md)。
4. Skill 注册表与分层优先级：[docs/subsystems/skills.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/skills.zh.md)。
5. 本地 Skill 发现根与格式：[packages/skill/skill-filesystem/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/skill/skill-filesystem/README.zh.md)。
6. 会话目录与 `skill` 工具：[packages/skill/tool-skill/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/skill/tool-skill/README.zh.md)。
7. 本文示例与实测：[示例说明](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/06-best-practices/01-project-context/examples/README.md)、[dsh601-project-context.txt](../../../evidence/dsh601-project-context.txt)。

## 章节导航

[← 上一篇](../../05-architecture/05-multi-agent-runtime/) ｜ [返回目录](../../../) ｜ [下一篇 →](../02-models-and-cost/)
