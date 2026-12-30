---
layout: tutorial
title: "DSH-201 · 代码上下文与文件工具：read、grep、glob、edit 与 apply_patch"
description: "DeepSeek Harness 101 教程：代码上下文与文件工具：read、grep、glob、edit 与 apply_patch"
---

# DSH-201 · 代码上下文与文件工具：read、grep、glob、edit 与 apply_patch

> **文章状态：READY**  
> 任务编号：`DSH-201`｜所属模块：模块二 DSH 核心功能｜最后更新：2026-12-28  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

DSH 并不是“看到整个仓库”后再回答。它要通过 `glob` 找文件、`grep` 查内容、`read` 精读相关范围，再决定是否用 `write`、`edit` 或 `apply_patch` 修改。理解这条链路，才能判断模型是在猜，还是已经拿到了可靠上下文。本章用一个有两个失败测试的 `slugify` 小仓库，走完“搜索—精读—最小修改—验收”。

## 学习目标

读完本章，你应当能够：

- 根据任务选择 `glob`、`grep`、`read`、`write`、`edit` 或 `apply_patch`，而不是笼统地要求模型“看看代码”。
- 用“先搜索、再精读、后最小修改”的方式减少无关上下文和误改。
- 读懂工具调用结果、Review 差异和测试输出，区分“已读取”“已修改”和“已验证”。
- 知道“先读后写”在 DSH 中由部署组合决定，本次随附组合默认没有强制开启。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：示例基线 7 个测试、2 个失败，参考实现后 8 个测试通过；受控运行实际执行 `glob`、`grep`、四次 `read`、`apply_patch`、测试与 `git diff`，得到 8 个通过、`exit=0`、2 个文件 `+6 -2`。未调用 `write`、`edit` 与 `read_image`，未验证超限分页、权限升级和其他平台；其余边界见公开证据。模型侧为脚本化受控测试模型 |
| 最后验证日期 | 2026-12-28 |

受控测试模型是本机回环上的脚本化 OpenAI Chat Completions 兼容端点，只按预设发出工具调用，不执行推理；助手文字由脚本产生。工具执行、文件修改、测试和差异均由 DSH 实际完成。界面里的 `Usage 0 tok` 表示端点没有返回 usage，不代表真实 token 消耗。

## 核心内容

### 先发现：glob 找路径，grep 找内容

`glob(pattern, path?)` 用来回答“有哪些文件”。它查找路径匹配模式的文件，包含隐藏文件和通常被忽略的文件，但排除版本控制元数据；结果按修改时间排序，默认内联最多 100 条。模式不含 `/` 时按任意深度的文件名匹配，所以 `*` 会匹配整棵树。`grep(pattern, path?, include?)` 用来回答“内容出现在哪里”。

`grep` 使用 ripgrep 正则，按文件分组返回 `Line N: <preview>`；省略 `include` 时不限制类型，否则它只能是一个正向 glob 过滤器。默认内联最多 250 条匹配，单条预览最多 2000 字节。两个工具可以在同一批里并发调度，但搜索有结果预算；达到上限时，应沿着返回的 spill 定位继续取结果，而不是要求模型“再猜一次”。

本次 `glob {"pattern":"**/*.js"}` 返回四个路径；`grep {"pattern":"slugify"}` 返回 17 处命中，覆盖实现、两个调用点、两份测试和 README。先用结果缩小范围，再读文件，比一次性读完整仓库更可控。

### 再精读：read 的窗口与边界

`read` 返回带行号的 UTF-8 内容。它支持 `offset` 与 `limit`，`readLimit` 默认为 2000 行，单行最多保留 2000 个字符，单次最多读取 51200 字节；达到上限会带分页提示。因此“模型说看过文件”并不等于它看过全部内容。

本章的读取顺序就是按意图安排的：先读实现，确认缺陷在两条正则；再读调用点，判断是否需要一起修改；最后读两份测试，找出缺口和可补充的断言。对不熟悉的仓库，先围绕符号、调用点和测试读取，而不是把搜索到的所有文件都塞进上下文。

### 后修改：write、edit 与 apply_patch

三者用途不同：

- `write` 创建或完整替换文件，适合生成新文件。
- `edit` 做字面量替换；默认要求 `old_string` 唯一匹配，适合语义集中的小改动。
- `apply_patch` 用一份补丁描述新增、更新、删除或移动，可在多个文件或不相邻区域之间保留完整意图。官方说明它先对整份补丁做预检，再顺序执行，并保留已知的部分效果。

本章的问题集中在两行正则和一段测试，因此用 `apply_patch` 一次提交两个文件的修改。工具返回明确的 `M`（modified）文件列表；Chat 的 `Edited 2 files` 汇总卡显示 `+6 -2`，Review 面板显示各文件的具体差异。这比“让模型顺便优化一下”更容易检查。

### 读后写是好习惯，但未必被强制

官方组合中，`fs-observation-policy` 插件负责要求修改前先读取、拒绝陈旧版本；但随发行版交付的 base 组合把这一行设为 `disabled: true`。也就是说，不能仅凭“这是 DSH”就假定每次写入都会被工具强制要求先读。

即使没有强制，**先读后写仍然是可靠的工作方式**：先读取实现和测试，才能知道改哪两行、为什么改，以及如何验收。若需要强制只读探索或限制修改范围，应使用沙箱与审批策略；不要依赖提示词或模型自觉。

## 操作步骤

### 前置条件

- 已完成 [DSH-106](../../01-quick-start/06-first-code-task/)，能在标准模式会话中发出任务并查看 Trajectory 与 Review。
- 本机有 Node.js；本章验证版本为 `v26.14.0`。
- 使用本章 [examples 目录](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/02-core/01-files-and-code-context/examples/README.md) 中的起始仓库。不要直接在教程仓库中让 DSH 修改，先复制到独立工作区。

### 1. 准备副本并确认起始失败

在教程仓库根目录进入本章目录，复制示例并在副本中初始化 Git：

```sh
cd chapters/02-core/01-files-and-code-context
mkdir -p "$HOME/DSH/dsh-201-demo"
cp -R examples/. "$HOME/DSH/dsh-201-demo/"
cd "$HOME/DSH/dsh-201-demo"
git init
git add .
git commit -m "chore: add failing slugify exercise"
```

先自行运行测试，确认起始状态确实失败：

```sh
node --test
```

本次在示例目录单独运行，实际观察到 7 个测试、2 个失败，退出码 1；失败断言是连续分隔符未折叠、首尾未完整修剪。若你的起始状态不同，先检查复制是否完整，再让 DSH 修改。

### 2. 发出明确任务

在 DSH 中把副本所在目录添加为工作区，打开 Standard mode 会话并发送：

```text
请修复这个仓库中的 slugify 缺陷：先搜索实现、调用点和测试，再核对相关文件；
只修改实现与必要的对应测试，并补充一个连续分隔符的回归测试。
不要引入外部依赖。
```

这条任务写明了范围（实现与对应测试）、约束（不加依赖）和验收（补充回归测试），因此比“修一下 bug”更容易检查。

### 3. 观察搜索与精读

切到 **Trajectory** 查看工具调用。本次的顺序是：

1. `glob {"pattern":"**/*.js"}` 找到四个 JavaScript 文件。
2. `grep {"pattern":"slugify"}` 找到 17 处内容命中。
3. `read` 读取实现、调用点和两份测试，共四次。
4. 之后才出现 `apply_patch`。

`Chat` 里的 `Completed in 1s` 只是折叠摘要；展开步骤或进入工具详情，才能看到真实参数和结果。

### 4. 核对修改、测试与差异

本次 `apply_patch` 只更新 `src/slugify.js` 和 `test/slugify.test.js`。随后实际执行：

```sh
node --test
```

工具详情显示 8 个测试全部通过，最后一个命令是 `node --test; echo "exit=$?"`，输出 `tests 8`、`pass 8`、`fail 0` 与 `exit=0`。再用 `git diff --stat` 核对范围，得到 `2 files changed, 6 insertions(+), 2 deletions(-)`。

本例的最小修复是把每个分隔字符替换改为连续段替换，并去掉全部首尾连字符：

```js
.replace(/[^a-z0-9]+/g, "-")
.replace(/^-+|-+$/g, "");
```

同时增加 `slugify("A__B")` 的回归断言。若模型改动了调用点、增加了依赖或没有让新测试失败后再通过，应要求它解释并重新验证，而不是直接接受。

## 技术原理

文件工具由 `dsh-tool-fs` 与 `dsh-tool-fs-search` 注册，调用同样经过工具执行流水线：记录 `tool/call`，执行前策略与沙箱检查，执行操作，记录 `tool/result`，再把结果交给模型。`read`、`write`、`edit`、`apply_patch` 声明绑定到执行主机；远端执行时由对应主机上的文件实现检查版本并施加约束。

搜索工具读取 Session 当前工作目录，不依赖宿主另装 `rg` 可执行文件；它的参数和结果由工具注册表呈现。`read` 只处理 UTF-8 文本，图像由 `read_image` 另行处理；后者还需要持久附件存储和执行时模型路由声明图片输入。本章没有验证图像读取，DSH-205 会继续讨论。

## 技术图表

![Trajectory 中的 glob、grep 与四次 read](imges/01-search-and-read-trace.png)

*图 1：受控运行的真实 Trajectory 局部。请求后先出现 `glob` 与 `grep` 的结果，再出现对实现、调用点和测试的四次 `read`；此时尚未修改文件。*

![bash 工具详情中的测试输出](imges/02-patch-and-test-evidence.png)

*图 2：工具详情抽屉中的真实 `bash` 结果。可见命令 `node --test; echo "exit=$?"`、8 个测试条目与 `tests 8`；抽屉高度使 `pass 8`、`fail 0` 与 `exit=0` 没有显示在裁切内，完整工具结果见公开证据。*

![Review 面板中的实现差异](imges/03-review-diff.png)

*图 3：Review 面板展示 `src/slugify.js` 的两行改动（`+2 -2`）。Chat 的 `Edited 2 files` 汇总卡显示两个文件共 `+6 -2`，其中 `test/slugify.test.js` 为 `+4 -0`；完整差异与测试输出见 [公开证据](../../../evidence/dsh201-file-tools.txt)。*

## 实际案例

案例目标是在不引入依赖的前提下，让 `slugify` 满足约定并补充回归测试。本次在示例目录单独运行时，起始状态为 7 个测试、2 个失败；DSH 运行后工具结果为 8 个通过、`exit=0`，最终差异为 `src/slugify.js +2 -2`、`test/slugify.test.js +4 -0`。

这次案例能证明的是：DSH 能按任务先搜索、读取相关文件，再用补丁修改两个文件，并在同一轮记录测试与差异；它不能证明真实模型一定理解仓库、不能证明所有写入都受“先读后写”强制，也没有覆盖 `write`、`edit`、图像读取和权限失败。验收时仍应查看工具输出与差异，而不要只看“已完成”；受控脚本给出的总结尤其不能作为唯一依据。

## 常见问题

### 为什么模型说“8 个测试通过”，还要看工具结果？

助手文字可能正确，也可能是总结或脚本内容。本次真正的测试条目、`pass 8` 和 `exit=0` 出现在 `bash` 的工具结果中；Review 与 `git diff` 另外证明改动范围。只有工具输出、差异和验收标准相互对上，才算完成。

### glob 或 grep 的结果被截断怎么办？

搜索有结果预算，超过内联上限时可能返回 spill 定位。沿着定位读取完整结果，或缩小 `pattern`、`path`、`include` 范围；需要上下文时再对命中文件执行 `read`。不要要求模型根据不完整的预览猜测剩余内容。

## 本章小结

- 先用 `glob` 找文件、`grep` 找位置，再用 `read` 读取与符号、调用点、测试相关的范围。
- `write` 适合创建或整体替换，`edit` 适合唯一字面量替换，`apply_patch` 适合多文件或分离区域。
- 先读后写是好习惯，但本次发行组合默认禁用了 `fs-observation-policy`，不能把它当作始终存在的强制。
- 验收要同时看变更范围、测试输出、退出状态和最终差异。

## 参考资料

以下官方资料均固定到本次核验的 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-28。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 工具清单：[docs/tool-catalog.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md) 中的 `read`、`write`、`edit`、`apply_patch`、`glob`、`grep` 与 `read_image`。
3. 工具流水线：[docs/tool-execution-pipeline.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-execution-pipeline.zh.md)。
4. 文件工具：[packages/fs/tool-fs/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/fs/tool-fs/README.zh.md)，说明读取窗口、字面量替换、补丁预检与策略插件。
5. 搜索工具：[packages/fs/tool-fs-search/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/fs/tool-fs-search/README.zh.md)，说明 glob/grep 参数、结果格式、预算与 spill。
6. 观察策略：[packages/fs/fs-observation-policy/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/fs/fs-observation-policy/README.zh.md)，说明先读后写的策略范围与默认禁用状态。
7. 本文示例与实测：[示例说明](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/02-core/01-files-and-code-context/examples/README.md)、[dsh201-file-tools.txt](../../../evidence/dsh201-file-tools.txt)。

## 章节导航

[← 上一篇](../../01-quick-start/06-first-code-task/) ｜ [返回目录](../../../) ｜ [下一篇 →](../02-shell-and-jobs/)
