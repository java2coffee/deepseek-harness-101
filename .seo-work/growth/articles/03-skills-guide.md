# DeepSeek Harness Skills 使用指南

> 项目：DeepSeek Harness 101（非官方社区教程）  
> 仓库：https://github.com/java2coffee/deepseek-harness-101  
> 状态：草稿，未发布  
> 说明：以下目录、优先级和字段来自项目 DSH-303 章节的记录；DSH 版本更新后请以官方文档为准。

在 DeepSeek Harness（DSH）中，Skill 不是插件，也不是会话日志，而是一份可以按需加载的任务专项指令。它告诉模型“遇到这类任务应该按什么流程做”，但不必在每一次请求里都把所有指令塞进上下文。

理解这一点，能避免两个常见误区：把 Skill 当成普通插件去安装；或者以为把文件放进目录就一定会被模型调用。

## 一、Skill 与 Agent 预设的区别

| 概念 | 改变什么 | 典型用途 |
| --- | --- | --- |
| Skill | 模型据以行动的指令 | 项目发布说明流程、代码审查清单、文档写作规范 |
| Agent 预设 | 会话挂载哪些插件、工具、提示词和 Skill 来源 | 标准模式、聊天模式、自定义的工作流组合 |

Skill 通过目录把名称和描述提供给模型；Agent 预设决定一个会话具备哪些能力。两者都可以通过配置扩展，但作用点不同。

## 二、本地目录与加载顺序

项目 DSH-303 记录的本地 Skill 发现顺序，优先级由高到低为：

1. 项目 `.dsh/skills`（rank 100）
2. 项目 `.agents/skills`（rank 200）
3. 自定义目录（rank 300）
4. 用户 `~/.dsh/skills`（rank 400）
5. 用户 `~/.agents/skills`（rank 500）
6. 随包目录（rank 600）

项目根是包含 `.git` 的最近祖先目录；如果找不到，则使用当前工作目录。同一层出现重名时，会按提供方和本地顺序决定胜出项。

一个项目内可以有：

```text
my-project/
└── .dsh/
    └── skills/
        └── release-note-helper/
            └── SKILL.md
```

也可以用扁平的 `<name>.md` 文件。需要注意：本地文件系统发现只看被扫描根的下一层，**不支持递归发现嵌套的 `**/SKILL.md`**。

## 三、最小 SKILL.md 结构

文件名不决定 Skill 名称，frontmatter 中的 `name` 和 `description` 才是关键。下面是一个最小结构示例，用来说明字段：

```markdown
---
name: release-note-helper
description: 按项目约定生成发布说明草稿
---

## Release note helper

先读取本项目的变更记录和发布规则，再整理发布说明。
只依据已经确认的变更生成草稿，不编造用户数、性能或兼容性结论。
```

约束包括：

- `name` 使用 kebab-case；
- `description` 必须能说明这个 Skill 解决什么问题；
- 可选字段包括 `whenToUse`、`metadata`、`disable-model-invocation`、`user-invocable`；
- 名称或 frontmatter 不合规的条目会被跳过，模型目录不会为每个错误逐项解释。

## 四、Skill 是怎么被调用的

DSH 在会话开始时，会通过 `skill` 工具把当前模型可调用 Skill 的名称和描述写入系统提醒；模型调用 `skill({ name })` 时，才读取完整正文。

因此，在界面里能看到 Skill 名称，并不意味着正文已经进入当前请求。更可靠的验证方式是查看工具调用与结果：

- 工具详情中是否出现 `skill` 调用；
- 返回内容是否包含目标 Skill 的正文；
- 资源基目录是否来自预期的项目路径；
- 被隐藏的 Skill 是否确实无法由模型调用。

项目 DSH-303 还验证了一个重要细节：同一项目同时存在 `.dsh/skills` 和 `.agents/skills` 下的同名 Skill 时，模型拿到的是 `.dsh/skills` 的来源。

## 五、调用控制

两个常用字段控制 Skill 的可见入口：

- `disable-model-invocation: true`：从模型目录和模型加载器中排除，模型不能调用；
- `user-invocable: false`：排除用户入口。

如果希望某个流程只由用户显式触发，可以考虑 `disable-model-invocation: true`。如果希望它由模型自动选择，则应让 `description` 清楚、具体，并把适用范围写在正文里。

## 六、和 Agent 预设配合

Agent 预设是 Cordis 插件组合。DSH 的 Web 内置预设包括标准、聊天、PTC、Minimal 和 Creator 等；标准模式包含 `tool-skill`，所以模型能调用 `skill`。如果把一个自定义预设的 `plugins` 留空，它就不会拥有这些工具和 Skill，只能保留宿主共享的 Agent loop。

项目 DSH-303 用 `--patch` overlay 注册了一个最小自定义预设，在设置页看到了 Custom 分组，但没有把它写入真实 Profile。这说明：

- 设置页主要用于查看和设置默认项；
- 创建或覆盖预设应通过 Bundle 补丁或 overlay 进行；
- 修改预设会影响之后创建的 Agent，运行中的 Agent 保留已装配的组合。

## 七、常见问题

### Skill 没有出现在目录里

优先检查：

1. 名称是否为 kebab-case；
2. `SKILL.md` 的 frontmatter 是否包含 `name` 和 `description`；
3. 文件是否位于被扫描根的下一层；
4. 当前会话是否挂载了 `tool-skill`；
5. 是否有更高优先级的同名项覆盖。

### 模型没有调用 Skill

模型可能会按任务自主选择，但目录里有名称不等于一定会调用。可以在任务中明确要求使用某个 Skill，并检查工具结果；同时确保描述与任务匹配。

### Skill 能修改文件或执行命令吗

Skill 本身只提供指令；实际能做什么取决于当前预设挂载的工具、权限预设、审批和沙箱。不要把 Skill 当成安全沙箱，也不要把项目中的敏感凭据写进 Skill 正文。

## 八、继续阅读

- [DSH-303 Skills 与 Agent 预设：定制可复用流程和会话能力](https://java2coffee.github.io/deepseek-harness-101/chapters/03-extension/03-skills-and-agent-presets/)
- [DSH-301 Profile、Bundle 与插件管理](https://java2coffee.github.io/deepseek-harness-101/chapters/03-extension/01-profiles-and-plugin-management/)
- [项目首页](https://github.com/java2coffee/deepseek-harness-101)

下一篇建议读：《DeepSeek Harness MCP 配置与实战》。
