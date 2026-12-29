# DeepSeek Harness 技术架构解析

> 项目：DeepSeek Harness 101（非官方社区教程）  
> 仓库：https://github.com/java2coffee/deepseek-harness-101  
> 状态：草稿，未发布  
> 说明：本文依据 DeepSeek Harness 官方架构文档、项目 DSH-501 至 DSH-505 章节和官方源码说明整理；版本变化后请重新核对。

理解 DeepSeek Harness（DSH）的关键，是接受一个不太符合传统分层架构的设定：**没有需要打补丁的特权内核，产品的每一部分都是插件。**

官方架构文档把 Cordis 描述为 DSH 底层的插件框架。插件向共享上下文贡献服务、类型化事件和可逆副作用；模型适配器、工具注册表、会话日志，以及 Agent Loop 本身，都可以从配置替换。卸载插件时，它注册的服务与事件也会被撤销。

这并不意味着所有组件没有职责差异，而是说：**职责差异是通过 Profile、Bundle、Patch 和插件配置表达的，而不是通过一个不可替换的内核固化下来的。**

## 一、入口与组装

DSH 的实际入口包括 Web UI、Desktop、CLI、ACP 和 Python SDK 等。它们通过具名 Profile 启动，或者通过 Profile 选择组合包。

Profile、Bundle 和 Patch 的关系可以概括为：

- **Profile**：存放在 Harness home 中的具名组装，列出自己叠放的组合包，并保存用户自己的 `cordis.patch.yml`；
- **Bundle**：Cordis 配置项及其挂载代码的分发格式；
- **Patch**：对配置行进行覆盖或插入的层。

根据官方 `publish.zh.md`，生效配置在空根之上按以下顺序叠加：

1. Profile 的 `dsh.profile.bundles` 中列出的组合包 patch；
2. Profile 自己的 `cordis.patch.yml`；
3. home 级 `$DSH_HOME/cordis.patch.yml`；
4. 每个 `--patch` overlay，按参数顺序。

后应用的层按行胜出，而且 patch 会替换目标行的整个 `config`，不是深度合并每个键。要覆盖一行，必须重述该行需要的全部键。

检查最终配置，可以使用：

```bash
dsh --profile web --dump-config
```

输出中的 `# ==` 来源注释会标明每一行来自哪个组合包、被哪一层改写。

## 二、核心插件与服务

按照官方核心包表，可以从这些服务理解运行时：

| 服务 | 职责 | 相关上下文 |
| --- | --- | --- |
| Session / Session Store | 定义会话事件，提供追加日志和内存存储 | `ctx.sessions`、`ctx.sessionData` |
| System Prompt | 组装提示词片段与工具 schema | `ctx.systemPrompt` |
| Tools | 作用域化的工具注册表与执行流水线 | `ctx.tools` |
| Agent Registry | Agent 接口、活跃 Agent 注册表和 `agent/*` 事件 | `ctx.agents` |
| Agent Loop | 默认驱动器及其向注册表注册的工厂 | `ctx.agentLoop` |
| LLM Adapter | 消息与流式词汇，以及适配器 seam | `ctx.llm` |

这里最重要的对象是 **Agent Loop** 和 **Session**。Agent Loop 不是一个高高在上的独立“大脑”，它的输入、工具和模型都由插件提供；Session 也不只是界面历史，而是模型可见上下文的来源。

## 三、一次 Turn 的推进

官方文档把一个 **Step** 定义为一次模型请求加上它调用的工具；一个 **Turn** 包含零个或多个 Step，在领取首条输入之前打开，在不再欠下工作时关闭。

按 DSH-502 的实测与官方时序，一个 Turn 的主要环节包括：

1. 记录 `turn/start`，领取 next-step 输入与排队提示词；
2. 捕获该步骤的 `ToolStep`，组装 System Prompt；
3. 进入 `agent/pre-step`，允许、改写或拒绝输入；
4. 记录 `step/start`，按需记录系统消息、用户消息、请求头与上下文；
5. 从会话日志派生并冻结模型请求；
6. 通过 `llm/stream` 流式请求模型，结算 `assistant/message` 或 `assistant/attempt`；
7. 对每个工具调用记录 `tool/call`，执行工具批次，写入 `tool/result`；
8. 如果还有工具结果或新输入，继续下一步；否则记录 `turn/end`。

这里要区分：

- `turn/*`、`step/*`、`system/message`、`user/message`、`assistant/message`、`assistant/attempt`、`tool/*` 属于持久会话事件；
- `agent/request`、`agent/pre-step`、`tools/*` 等属于运行时扩展点，不会作为持久事件出现在日志中。

项目 DSH-502 的隔离实测观察到了 1 个 Turn、4 个 Step 和 36 个事件的有序记录；这验证的是事件顺序和工具循环，不是重试、取消或恢复路径。

## 四、工具执行与安全边界

工具在 DSH 中不是“模型点名就直接调用”的函数。它的执行路径大致是：

- 注册表按作用域组织工具；
- 每个步骤以 `ToolStep` 固定模型可见的工具；
- 执行经过 `tools/pre-execute`、单调守卫、`tools/execute`、工具主体、`tools/post-execute`；
- 最终形成一条 `tool/result`。

审批、沙箱和权限预设分别负责不同部分：

- **审批**：一次性决定；`ask` 请求应答者，`never` 直接拒绝；应答者缺失时按拒绝关闭；
- **沙箱**：文件与进程边界，例如 `read-only`、`workspace-write`、`danger-full-access`；无法强制执行时失败；
- **权限预设**：把沙箱模式与审批策略捆绑成具名选择，但执行服务仍保留自己的取值。

这些边界合在一起，决定一次工具调用是否能执行、在哪里执行、会留下什么结果。不要把审批存在理解为“工具一定会执行”，也不要把模型看到的结果理解成完整的执行审计记录。

## 五、能力插件

在上述核心服务之外，DSH 通过插件提供多种能力：

- **文件操作与 Bash**：读取、编辑、应用补丁、执行命令与后台任务；
- **Skills**：可复用的任务专项指令，按需加载正文；
- **MCP**：连接外部工具、资源与服务器；
- **Subagent 与 Agent Teams**：成员树、上下文继承与共享任务板；
- **Schedule**：按时间或重复规则把指令投递到会话。

这些能力并不是“核心之外的附加层”。它们和模型适配器、工具注册表、会话日志一样，都是插件树中的可替换部分。它们在空间上相邻，是责任和依赖关系的表达，不表示固定的调用顺序。

## 六、怎么读项目里的架构图

项目 README 中的《DeepSeek Harness 总体技术架构》把入口、Profile/Bundle/Patch、运行时的核心服务、能力插件和执行边界放在同一张图中。读图时需要注意：

- 分组表示职责和插件归属，不表示严格的源码调用顺序；
- 箭头只标注项目已经核对的装配或服务关系；
- “Cordis 插件框架”不是特权内核，而是插件框架；
- “一切皆插件”意味着模型适配器、工具注册表、会话日志和 Agent Loop 都可以替换。

## 七、源码阅读顺序

如果希望在源码层面继续，可以按项目模块五的顺序：

1. [DSH-501 整体架构：Cordis 插件树、Profile 与 Bundle](https://java2coffee.github.io/deepseek-harness-101/chapters/05-architecture/01-cordis-profile-bundle/)
2. [DSH-502 Agent Loop：一个轮次如何组装请求、调用工具并推进](https://java2coffee.github.io/deepseek-harness-101/chapters/05-architecture/02-agent-loop-turn/)
3. [DSH-503 工具系统：注册表、执行流水线、策略钩子与结果记录](https://java2coffee.github.io/deepseek-harness-101/chapters/05-architecture/03-tool-pipeline/)
4. [DSH-504 会话日志与持久化：模型可见即已记录](https://java2coffee.github.io/deepseek-harness-101/chapters/05-architecture/04-session-persistence/)
5. [DSH-505 多智能体运行时：Subagent、Agent Teams 与协作边界](https://java2coffee.github.io/deepseek-harness-101/chapters/05-architecture/05-multi-agent-runtime/)

项目首页：https://github.com/java2coffee/deepseek-harness-101

如果只想先了解整体，可以从 [DSH-501](https://java2coffee.github.io/deepseek-harness-101/chapters/05-architecture/01-cordis-profile-bundle/) 开始；如果关心插件开发，可先读模块三的 Profile/Bundle 和工具插件章节，再回到架构。
