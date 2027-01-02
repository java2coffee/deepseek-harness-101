---
layout: tutorial
title: "DSH-303 · Skills 与 Agent 预设：定制可复用流程和会话能力"
description: "DeepSeek Harness 101 教程：Skills 与 Agent 预设：定制可复用流程和会话能力"
---

# DSH-303 · Skills 与 Agent 预设：定制可复用流程和会话能力

> **文章状态：READY**  
> 任务编号：`DSH-303`｜所属模块：模块三 DSH 扩展与定制｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

## 学习目标

读完本文后，你将能够：

- 区分 Skill（按需加载的任务指令）与 Agent 预设（决定会话挂载哪些插件的声明）。
- 说出 DSH 本地 Skill 的目录优先级、kebab-case 命名规则和 `SKILL.md` frontmatter 的作用。
- 编写并验证一个项目级 Skill，确认同名项目来源胜出、正文按需加载且模型不能调用被隐藏的 Skill。
- 在 Web 的 Agent 预设设置中查看默认项，并用隔离 overlay 注册一个最小自定义预设，知道它不会自动写回 Profile。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1` |
| 验证环境 | macOS 27.3.1 arm64；Node.js v26.14.0；pnpm 10.27.0；Google Chrome 159.0.8154.113；DSH Web UI 英文界面 |
| 验证状态 | 部分验证：项目 Skill 发现、来源优先级、目录与正文按需加载、模型调用策略、自定义预设注册与设置页展示已验证；用户侧入口、切换并执行自定义预设、预设编辑与持久化未验证 |
| 最后验证日期 | 2026-12-29 |

验证使用全新 `DSH_HOME`、`DSH_AGENTS_HOME` 和临时 `HOME`；示例工作区被复制到 `/tmp` 并单独 `git init`，没有读取本机 Profile。模型侧使用本机回环上的脚本化受控测试模型：它不执行推理，assistant 文字与工具调用由脚本产生，界面 Usage 0 tok 只说明端点未返回用量，不代表真实消耗。技能目录注入、`skill` 工具的读取与拒绝、预设注册表、设置页展示均由 DSH 实际处理。

## 核心内容

### Skill：先给摘要，再按需加载正文

在 DSH 中，Skill 是可被模型或用户调用的任务专项指令，不属于会话事件。会话开始时，`skill` 工具把当前模型可调用 Skill 的名称和描述写进一条持久的系统提醒；只有模型调用 `skill({ name })` 时，工具才重新读取并返回完整正文。DSH 源码说明目录消息不包含正文、路径、来源或提供方，正文只进入被保留的工具历史。这样既能让模型知道“有哪些流程可用”，又不会把全部指令塞进每次请求。

`dsh-doc` 就是随 Agent 预设提供的 Skill：`@deepseek-ai/dsh-agent-preset` 包内含 `skills/dsh-doc`，标准模式和创造模式通过 `skill-filesystem` 挂载其目录。本章示例是一个项目自己的 `release-note-helper`，用于说明项目 Skill 如何被发现和加载。

### 本地发现、优先级与调用策略

本地文件系统提供方按 rank 扫描：项目 `.dsh/skills` 为 100，`.agents/skills` 为 200，自定义目录为 300，用户 `~/.dsh/skills` 为 400，用户 `~/.agents/skills` 为 500，随包目录为 600。项目根是包含 `.git` 的最近祖先目录，找不到时使用当前工作目录。Skill 可以是顶层目录包 `<name>/SKILL.md` 或扁平文件 `<name>.md`，不支持递归发现嵌套的 `**/SKILL.md`。

名称必须是 kebab-case，frontmatter 必须有 `name` 和 `description`，可选 `whenToUse`、`metadata`、`disable-model-invocation`、`user-invocable`。两个调用控制字段省略时都默认为允许；`disable-model-invocation: true` 会把 Skill 从模型目录和模型加载器中排除，`user-invocable: false` 则排除用户入口。格式错误或 name 不合规的文件会带警告被跳过，模型目录不会得到逐项诊断；同一个注册层内重名时按 rank、提供方顺序和本地顺序决定胜者。

### Agent 预设：会话的插件组合

Agent 预设是普通 Cordis YAML 中的 `@deepseek-ai/dsh-agent-preset` 行，`config` 里声明稳定的 `id`、可选的 `name`、`description`、`order` 和必填的 `plugins` 子插件列表；`@deepseek-ai/dsh-agent-preset-registry` 负责注册与选择，Web bundle 用 `default` 指定默认预设。Web 内置 `standard`、`chat`、`ptc`、`minimal`、`cordis` 五种预设，它们由 `dsh-web-app` 的补丁文件声明。

注册表不扫描目录，也不接受预设路径。新建预设要在 Bundle patch 中**插入**一行 `@deepseek-ai/dsh-agent-preset`；若按已有行 id 写补丁则是覆盖，会替换完整 `config` 与其 `plugins`，重复 preset id 会加载失败。本章示例用 `--patch` overlay 注册，不安装到 Profile。`Settings → Agent presets` 只用于查看配置和设置默认项，不编辑预设子插件；创建或覆盖预设应走创造模式的 Bundle。官方 `web-app` README 中“可编辑子插件”的概括与 `ui-agent-preset` 说明不一致，本文以 UI 包、固定 commit 源码和本机 0.4.0-rc.1 界面为准，未在设置页编辑预设。修改预设定义会让旧代际退役，运行中的 Agent 保留已装配的组合，之后创建的 Agent 使用新定义；预设不是安全沙箱，YAML 和插件可以执行宿主代码。

### 两者的边界

Skill 改变的是“模型据以行动的指令”，Agent 预设改变的是“这个会话挂载哪些插件、工具、提示词和 Skill 来源”。标准预设包含 `tool-skill`，所以模型能调用 `skill`；如果把一个预设的 `plugins` 留空，它就没有这些工具和 Skill，只保留宿主共享的 Agent loop。本文的自定义预设正是空列表的最小声明，用来验证注册与展示，不是可直接投入使用的完整模式。

## 操作步骤

### 前置条件

- DSH `0.4.0-rc.1` 和可用的 Web UI；示例工作区从 `examples/release-notes-workspace` 复制。
- 临时工作区应执行 `git init`，使它成为项目根，避免教程仓库根目录被误判。
- 不使用真实凭据；预设验证只使用命令行 overlay。

### 步骤

1. 运行示例结构测试。

```bash
cd chapters/03-extension/03-skills-and-agent-presets/examples
node --test tests/example.test.mjs
```

实际 4 项测试通过，检查了项目 Skill 的 frontmatter 与唯一一级标题、`.agents` 同名副本、仅用户调用字段，以及 preset patch 的 `insert` 形状。

2. 复制工作区并初始化 Git，再打开 Web。

```bash
cp -R release-notes-workspace /tmp/dsh303-workspace
cd /tmp/dsh303-workspace && git init && git add . && git commit -m "chore: add release note examples"
dsh web
```

3. 新建标准模式会话，在未点名 Skill 的情况下发送“请按项目约定准备一次发布说明草稿。”。实际请求的会话上下文包含可用的 `release-note-helper`，不包含 `demo-user-only`；受控模型按脚本调用 `skill`。TOOL 详情的资源基目录指向 `/tmp/dsh303-skill-ui/demo-workspace/.dsh/skills/release-note-helper`，而不是 `.agents` 下的同名副本，说明项目 DSH 目录优先级生效。运行结束后工作区 `git status --short` 为空，加载 Skill 没有改动文件。

4. 由受控模型直接尝试加载 `demo-user-only`。`skill` 工具返回真实错误 `skill "demo-user-only" is not available for model invocation`，证明 `disable-model-invocation: true` 生效；该 Skill 对用户命令入口的可见性没有在本文验证。

5. 用 overlay 注册最小预设，再在 Web 设置页查看。`presets/` 位于本章的 `examples/` 目录，不在复制后的 `/tmp/dsh303-workspace` 内；请回到该示例目录执行，或改用该文件的绝对路径。

```bash
# 在 deepseek-harness-101 仓库根目录执行
cd chapters/03-extension/03-skills-and-agent-presets/examples
dsh web --patch "$PWD/presets/release-notes.patch.yml"
```

打开 `Settings → Agent presets`，Built-in 分组显示五种预设，Standard mode 带 `New task default` 标记；Custom 分组出现 `Release Notes`，id 为 `release`，描述为“Minimal DSH-303 preset with no child plugins.”。本文没有在界面选择该预设，也没有把它保存进 Profile。

### 常见失败与清理

- 直接写 `- id: preset-release-notes` 而不加 `- insert:` 会被当作覆盖已有行，实际报错 `patch: entry "preset-release-notes" not found`；加上 `insert` 后才成为新声明。这是本文实际遇到的失败。
- Skill 不出现在目录：检查 frontmatter 的 `name` 是否为 kebab-case、是否有 `description`，以及文件是否位于被扫描根的下一层。无效项会被静默跳过，只有宿主警告。
- 优先级不符合预期：项目根由最近 `.git` 祖先决定；同名副本放在 `.agents` 仍会输给 `.dsh`。若高优先级根读取失败，较低来源可能在恢复前短暂提供候选，这是源码文档说明的边界。
- 清理时停止 DSH、删除 `/tmp` 工作区；overlay 未持久化，重启不带该参数即恢复。不要修改真实 Profile 或提交临时路径。

## 技术原理

Skill 注册表按 scope 分层，提供方在 `apply` 时同步注册，`list()` 时才真正发现；本地提供方通过 Chokidar 监视现有根，文件变化会使目录缓存失效，但正文每次加载都会重新读取。`tool-skill` 在每一步前比较目录快照，变化时发布替换目录；它先按调用策略过滤，再在 `skill` 工具中按 cwd 重新读取正文，并在返回前再次检查 `isModelInvocable`。这也解释了为什么 `demo-user-only` 即使被模型点名也会被拒绝。

预设注册表为每个声明创建独立的 scope 和 Loader 树，并审计导入失败、缺失服务与向全局泄漏的服务。声明更新或移除时旧代际退役；运行中的 Agent、子 Agent 持有引用，最后一个引用释放后才销毁插件树，所以变更作用在新创建的 Agent 上。会话日志保存预设 ID 与切换记录，恢复时使用该 ID 当前的定义。

## 技术图表

![skill 工具详情显示项目 Skill 正文与资源基目录](images/01-skill-tool-detail.png)

*图 1：TOOL 详情中 `skill` 的 Payload 为 `name: "release-note-helper"`，Result 含 `<skill_content>`、`<skill_resources>`，资源基目录为 `/private/tmp/dsh303-skill-ui/demo-workspace/.dsh/skills/release-note-helper`，并显示指令正文。assistant 文字由受控测试模型脚本产生，工具读取由 DSH 完成。*

![Agent 预设设置中的内置预设与默认项](images/02-agent-preset-default.png)

*图 2：`Settings → Agent presets` 的内置预设列表。左侧默认卡片标题被界面省略为 `Standa...`，带 `New task default` 标记和 `standard` id；另有 Chat mode、PTC mode、Minimal mode、Creator mode。界面为英文。*

![自定义分组中的 Release Notes 预设](images/03-custom-agent-preset.png)

*图 3：设置页滚动到 Custom 分组后显示 `Release Notes` 卡片，带 `Custom` 标记，id 为 `release`，描述说明这是没有子插件的最小预设。该卡片来自本次 `--patch` overlay 注册，未保存到 Profile。*

## 实际案例

案例从一个带 `.dsh/skills` 与 `.agents/skills` 同名项的工作区开始，在不点名 Skill 的请求中观察模型上下文，随后让脚本模型调用 `skill`，再由 DSH 返回项目来源的正文与资源目录；工作区没有产生改动。第二个受控请求点名 `demo-user-only`，`skill` 工具按调用策略拒绝，请求上下文的目录中也没有它。预设部分在隔离 overlay 中加入一个空 `plugins` 的 `@deepseek-ai/dsh-agent-preset` 声明，设置页把它列在 Custom 分组，同时保留标准预设为默认项。

限制：模型没有执行 Skill 里的发布说明流程，只验证了目录、按需加载和调用策略；用户侧 Skill 入口和 `user-invocable: false` 未验证；没有选择、运行或编辑自定义预设，也没有验证“只影响新 Agent”的动态切换；没有覆盖内置 `dsh-doc`，没有测试符号链接、缺失根恢复、跨平台和真实模型。

## 本章小结

- Skill 是可复用的任务指令，目录只暴露名称与描述，正文由 `skill` 工具按需读取；本地优先级由最低 rank 决定，项目 `.dsh/skills` 高于 `.agents/skills`。
- frontmatter 决定名称、描述和两个调用入口；`disable-model-invocation: true` 会让模型目录与加载器排除该 Skill。
- Agent 预设是 Cordis 插件组合；注册表不扫描目录，声明通过 Bundle 补丁插入。Web 设置页能显示随附与自定义预设，运行中的 Agent 保留原组合。
- 验证应同时看模型请求上下文、工具结果与设置页，而不是只相信文件已存在或声明已写入。

## 参考资料

1. [docs/subsystems/skills.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/skills.zh.md)：本地发现优先级、身份规则、目录与工具约定。
2. [packages/skill/skill-filesystem/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/skill/skill-filesystem/README.zh.md) 与 [packages/skill/tool-skill/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/skill/tool-skill/README.zh.md)：文件格式、调用策略与模型侧加载。
3. [packages/preset/agent-preset/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/preset/agent-preset/README.zh.md) 与 [agent-preset-registry/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/preset/agent-preset-registry/README.zh.md)：预设声明字段、注册、代际与默认项。
4. [packages/bundle/web-app/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/bundle/web-app/README.zh.md) 与 [packages/client/ui-agent-preset/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-agent-preset/README.zh.md)：随附预设、设置页与 `dsh-doc` Skill；设置页只读与默认项行为以后者为准。
5. 本文公开证据：[dsh303-skills-and-agent-presets.txt](../../../evidence/dsh303-skills-and-agent-presets.txt)。
6. 本文示例：[Skill 与预设示例](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/03-extension/03-skills-and-agent-presets/examples/README.md)。

## 章节导航

[← 上一篇](../02-first-plugin-and-tool/) ｜ [返回目录](../../../) ｜ [下一篇 →](../04-mcp-integration/)
