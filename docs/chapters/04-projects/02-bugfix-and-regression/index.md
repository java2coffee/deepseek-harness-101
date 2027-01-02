---
layout: tutorial
title: "DSH-402 · 项目二：接手陌生仓库，完成可复现的缺陷修复"
description: "DeepSeek Harness 101 教程：项目二：接手陌生仓库，完成可复现的缺陷修复"
---

# DSH-402 · 项目二：接手陌生仓库，完成可复现的缺陷修复

> **文章状态：READY**  
> 任务编号：`DSH-402`｜所属模块：模块四 DSH 项目实战｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

接手陌生仓库时，最危险的不是代码看不懂，而是把“运行失败”直接当成“缺陷已复现”，或者只让现有测试变绿就宣布修好。本章用一个带真实失败断言的小型 Node.js 仓库，把修复拆成可检查的步骤：确认约定、复现基线、先写回归测试、最小修改、全量验证、复核差异。

## 学习目标

读完本文后，你将能够：

- 把模糊缺陷报告转成可复现步骤，并明确范围与验收标准。
- 在多文件示例仓库中组织“复现 → 定位 → 回归测试 → 修复 → 全量验证”的工作流。
- 使用计划模式组织修复，并理解待办与 Goal 的适用边界，不为普通单轮修复滥用 Goal。
- 用差异、测试输出和未解决风险形成可信的交付说明。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME`、隔离工作区与临时 Documents |
| 验证状态 | **部分验证**：实际在临时仓库运行了计划提交与批准、基线与回归测试、补丁、全量测试和差异复核。模型侧使用本机回环受控测试模型，不执行推理，assistant 文字为脚本；`node --test`、`apply_patch`、`git diff` 与测试退出码由 DSH 真实执行。未验证真实模型、其他语言仓库、Windows 或 Git 提交/推送。 |
| 最后验证日期 | 2026-12-29 |

受控测试模型只按预设脚本发出 `read`、`bash`、`apply_patch` 与 `exit_plan_mode` 调用；它的文字不是真实模型生成的建议。界面中的 `Usage 0 tok` 是因为端点未返回 usage，不代表真实 token 消耗。示例在临时副本中初始化 Git 并有一次基线提交，仅用于产生差异；修复过程没有创建提交，也没有推送。

## 核心内容

### 先确认约定，再确认失败

示例仓库 `examples/` 是一个不依赖第三方包的账本小程序。`summarizeLedger(entries)` 要把各分类的整数“分”相加，空账本返回 `{}`，缺少 `amount` 的记录忽略，分类缺失归入 `uncategorized`，负数金额表示退款并保留。起始实现先用解构取第一条记录，再对剩余记录累加，因此空数组会抛出“读取 `category`”的 `TypeError`，缺少 `amount` 的记录会把对应分类变成 `NaN`。

先读 README、实现与测试，再运行 `node --test; echo "exit=$?"`。本次实际得到：

```text
ℹ tests 6
ℹ pass 5
ℹ fail 1
ℹ duration_ms 43.764708

exit=1

test at test/ledger.test.js:26:1
✖ returns an empty summary for an empty ledger
  TypeError [Error]: Cannot read properties of undefined (reading 'category')
```

这里的失败是业务断言触发的真实异常，不是依赖缺失、路径错误或测试环境损坏。判断方法很简单：失败测试名与缺陷报告对得上，错误堆栈落在 `src/ledger.js` 的 `summarizeLedger`，其他 5 个测试仍正常执行。只有满足这些条件，才适合把失败保存为“修复前基线”。

### 计划评审与回归测试先行

本次会话先发送 `/plan` 请求，要求制定最小修复计划；受控模型调用 `exit_plan_mode`，提交包含目标、步骤与验收标准的 Markdown。Web UI 显示 `Plan review`、`Request changes` 与 `Approve`。点击 `Approve` 后，工具结果说明计划已批准、计划模式退出，模型随后才开始读文件。计划审批只决定“是否按这个方案继续”，不是一次永久写入授权；文件写入仍受当前会话权限和审批策略约束。本版 Web UI 的按钮名为 `Request changes`，对应官方包文档中的继续规划入口；本文按实测界面记录。

在修改实现之前，先补一条“缺少 amount 的记录被忽略”的测试。这样做不是为了把测试数量凑大，而是为了证明我们修的是第二个缺陷。新测试加入后再次运行，得到 7 个测试、2 个失败：既有空账本异常，也有 `{ food: NaN }` 与期望 `{ food: 1200, travel: 500 }` 的差异。若新测试在修复前就通过，说明测试没有覆盖缺陷，或实现早已被改过，不能继续按“先失败、后修复”的叙事交付。

### 最小修复与验收证据

示例的最小修改只发生在 `summarizeLedger`：用 `reduce` 从空对象开始汇总，遇到非有限数字的 `amount` 直接跳过，其余记录仍按分类累加。修复后的测试结果为 7 个通过、0 个失败，命令显式打印 `exit=0`。计划验收共有五项：7 个测试全部通过、退出码为 0 已由上一段结果确认；其余四项也都对应可观察结果：

- 空账本返回 `{}`；
- 缺少 `amount` 的记录不贡献 `NaN`，也不影响其他分类；
- 负数金额与缺失分类保持原行为；
- 不引入依赖，不改变函数签名与返回结构。

最后的 `git diff --stat` 显示只改动 `src/ledger.js` 与 `test/ledger.test.js`，2 个文件共 19 行新增、6 行删除。差异里没有依赖锁文件、配置或无关目录，这就是“修复范围可复核”的直接证据。需要说明的是，本次示例没有新增文件，所以 `git diff` 能看到全部改动；如果修复需要新建文件，还要用 `git status --short` 核对未跟踪文件，不能只看 diff。

### 何时使用计划、待办与 Goal

本章使用了计划模式，因为它要求先评审修复范围与验收条件；没有为这条单轮缺陷创建 Goal。Goal 适合会在多轮自动续行中持续推进的目标，并会受轮次上限约束；普通缺陷修复在测试与差异通过后就可以结束，额外创建 Goal 反而增加状态和清理成本。To-dos 适合记录“定位、修复、验证”这类跨工具步骤，但清单被勾选不等于测试通过，也不替代权限审批。

## 操作步骤

### 前置条件

- 已完成 `DSH-103`、`DSH-202` 与 `DSH-203`，知道如何选择工作区、查看工具结果以及使用 `/plan`。
- 本机有 Node.js 与 DSH；示例不依赖第三方 npm 包。若要观察差异，需要让临时副本处于 Git 管理下。
- 只在不含真实项目资料的隔离目录练习。示例数据是教学金额，不是账务数据。

### 步骤

1. 将本章 `examples/` 复制到临时工作区。若需要查看差异，可在副本中初始化 Git 并做一次基线提交；不要在工作副本之外执行写操作。确认起始状态：

```bash
node --test; echo "exit=$?"
```

2. 在 DSH 会话中发送计划请求，例如：

```text
/plan 请为这个仓库的 ledger-demo 缺陷制定最小修复计划：先复现失败基线，再补回归测试，最后修复并给出验收步骤。
```

审阅计划中的范围、步骤和验收，再点击 `Approve`。本次受控模型提交的计划包括“运行基线 → 补回归测试 → 只修改 `summarizeLedger` → 运行 7 个测试 → 核对 diff”。

3. 让 DSH 先运行现有测试并保存基线。基线应为 6 个测试、1 个失败。失败输出必须能对应缺陷，而不是环境问题。

4. 在修改实现前加入缺失金额的回归测试。本次新增的用例是：

```js
test("ignores entries with a missing amount", () => {
  assert.deepEqual(
    summarizeLedger([
      { category: "food", amount: 1200 },
      { category: "food" },
      { category: "travel", amount: 500 },
    ]),
    { food: 1200, travel: 500 },
  );
});
```

再次运行 `node --test; echo "exit=$?"`，预期 7 个测试中 2 个失败。受控模型只有在工具结果确认“2 个失败”后才继续修复。

5. 只修改 `summarizeLedger` 的汇总方式。本次修复后的核心逻辑是：

```js
return entries.reduce((totals, entry) => {
  const amount = entry.amount;
  if (typeof amount !== "number" || !Number.isFinite(amount)) {
    return totals;
  }
  const category = entry.category ?? "uncategorized";
  totals[category] = (totals[category] ?? 0) + amount;
  return totals;
}, {});
```

6. 重新运行 `node --test; echo "exit=$?"`，确认 7 个测试全部通过并打印 `exit=0`；再运行 `git diff --stat && git diff`，逐项核对改动文件。

### 常见失败与清理

- **基线与 README 不一致**：先确认 Node.js 版本、工作目录与是否复制了旧版本示例；不要用修改测试期望的方式让基线“符合预期”。
- **新增测试仍通过**：说明测试没有覆盖缺失金额路径，或实现已变化；先重新读取实现与测试，不要直接宣称修复完成。
- **补丁上下文不匹配**：`apply_patch` 需要精确上下文。重新用 `read` 读取当前文件后调整补丁，不要用大范围重写覆盖无关内容。
- **测试通过但退出码非零**：可能是命令组合或后续命令失败。让工具显式打印退出码，并检查最后一次完整输出。
- **清理**：确认 DSH 进程已结束；若按本章方式使用受控测试模型，一并结束其进程。删除临时工作副本；本次没有提交或推送，临时副本中的基线提交只存在于该副本。

## 技术原理

DSH 在这条流程里没有“自动修复”按钮。模型先通过 `read`、`glob`、`grep` 获取实现、调用点与测试，再通过 `bash` 执行测试，依据工具返回决定下一步；`apply_patch` 只接受匹配的上下文并报告修改后的文件，`exit_plan_mode` 把计划交给用户评审。官方工具目录与执行管线文档描述了工具声明、调用、结果记录与审批边界，计划模式的说明也明确区分“提交计划”和“执行计划”。

受控测试模型只是把上述调用提前写成脚本。它仍然要经过 DSH 的真实工具管线：读取结果会进入会话，`node --test` 在沙箱内实际运行，补丁真的写入文件，测试进程的退出码由 shell 返回，diff 来自真实工作树。也正因为模型不推理，本章不评价它“会不会诊断缺陷”，只验证这条可复现的工程流程：工具有没有按预期工作、测试是否真的从失败变成通过、差异是否受限。换成真实模型时，流程相同，但计划质量、定位速度和测试设计需要另行评审。

## 技术图表

![计划评审与完整修复计划](images/01-plan-review.png)

*图 1：真实的 Plan review 界面。左侧聊天区显示 `/plan` 请求、`exit_plan_mode` 调用与“Plan review”卡片；卡片底部有 `Request changes` 和 `Approve`。右侧为计划文档，包含目标、六个步骤与验收标准。计划文字由受控测试模型脚本提交；模型不执行推理。用量说明见环境表与正文，裁切不含状态栏。*

![修复前的失败基线](images/02-baseline-failure.png)

*图 2：最终会话中回看的 `Turn 1 · Step 3` 工具结果。Result 是修复前的 `node --test`：6 个测试、5 个通过、1 个失败，失败项是 `returns an empty summary for an empty ledger`，并给出读取 `category` 的 `TypeError`；左侧对话已滚动到后续步骤。*

![补充回归测试后出现两个失败](images/03-regression-test-fails-first.png)

*图 3：最终会话中回看的 `Turn 1 · Step 5` 工具结果。Result 是补充回归测试后、修改实现前的 `node --test`：7 个测试、5 个通过、2 个失败，新增失败项为 `ignores entries with a missing amount`，并显示 `AssertionError` 的 deep-equal 断言失败；断言详情后续被界面截断，实际值见正文。左侧对话已含后续步骤。*

![修复后全部测试通过](images/04-all-tests-pass.png)

*图 4：最小修复后的工具详情。Result 显示 7 个测试、7 个通过、0 个失败，最后打印 `exit=0`，并列出新增的缺失金额用例。*

![最终改动范围](images/05-final-diff.png)

*图 5：最终 `git diff` 的工具详情。差异统计为 `src/ledger.js` 与 `test/ledger.test.js` 两个文件、19 行新增、6 行删除；正文可见 `summarizeLedger` 改为 `reduce` 并跳过非有限 `amount`。*

## 实际案例

本次隔离验证从 `examples/` 的原始副本开始。受控模型先读取 `README.md`、`package.json`、`src/ledger.js` 与 `test/ledger.test.js`，再执行基线。计划评审通过后，它先新增缺失金额测试，再运行一次测试，确认 7 个测试中有 2 个失败，随后修改实现。最后一次测试为 7 个通过、0 个失败并打印 `exit=0`，差异只涉及实现与对应测试。

这个案例覆盖的是一条完整但很小的修复闭环。它证明了失败基线可复现、回归测试在修复前确实失败、修复后全量测试通过、改动范围可核对。它没有覆盖真实仓库的依赖安装、跨语言构建、并发写入、性能回归或超大输入；也没有验证模型面对模糊缺陷报告时的诊断能力。需要保留的风险是：示例的 `formatCents` 只负责展示，金额仍以整数分保存；修复没有增加输入校验层或持久化，不能直接当作生产账本组件。

公开的工具结果与隔离信息见 [dsh402 实测记录](../../../evidence/dsh402-bugfix-and-regression.txt)，可运行的起始仓库见 [ledger-demo 示例说明](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/02-bugfix-and-regression/examples/README.md)。

## 常见问题

### 计划批准后，为什么还需要关注写入权限？

计划批准只表示用户同意按该方案继续，不等于把后续所有工具的权限都放开。文件修改仍由会话当前权限、沙箱与审批策略决定。本次环境为 `workspace-write`，补丁落在隔离工作区内；如果工作区只读，模型可能会遇到拒绝并请求使用 `workspace-write` 写入当前工作区；该权限仍受沙箱约束，用户仍可拒绝。

## 本章小结

- 先把失败基线固定下来，并确认失败来自业务断言而不是环境。
- 用计划评审限定修复范围；计划批准不等于永久写入授权。
- 先让新增回归测试在修复前失败，再修改实现，最后用全量测试和差异共同验收。
- 工具结果是证据，模型文字只是执行说明；受控测试模型验证流程，不代表真实模型的诊断能力。

## 参考资料

1. [工具目录（中文）](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md)
2. [工具执行管线](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-execution-pipeline.zh.md)
3. [Plan Mode 包说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/plan/plan-mode/README.zh.md)
4. [文件工具说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/fs/tool-fs/README.zh.md)
5. [Bash 工具说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/shell/tool-bash/README.zh.md)
6. [公开实测记录 dsh402](../../../evidence/dsh402-bugfix-and-regression.txt)
7. [本章可运行示例 ledger-demo](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/02-bugfix-and-regression/examples/README.md)

## 章节导航

[← 上一篇：DSH-401 打造你的专属 DeepSeek Harness 工作台](../01-personal-workbench/) ｜ [返回目录](../../../) ｜ [下一篇：DSH-403 用 Agent Teams 完成跨模块重构 →](../03-team-refactor/)
