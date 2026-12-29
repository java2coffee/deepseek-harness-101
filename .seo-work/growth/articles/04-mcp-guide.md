# DeepSeek Harness MCP 配置与实战

> 项目：DeepSeek Harness 101（非官方社区教程）  
> 仓库：https://github.com/java2coffee/deepseek-harness-101  
> 状态：草稿，未发布  
> 说明：示例和验证结果来自项目 DSH-304 章节；模型侧使用脚本化受控测试模型，不代表真实模型能力。DSH 版本更新后请以官方文档为准。

MCP（Model Context Protocol）让外部服务器把工具、资源或指令暴露给模型。在 DeepSeek Harness（DSH）中，DSH 扮演的是 MCP 客户端：它读取配置、连接或启动服务器、发现工具，再以 `mcp__<serverName>__<tool>` 的形式注册给模型。

DSH 不负责替你安装服务器、初始化数据库，也不替上游选择 embedding 提供方。理解这条责任边界，配置时就不会把服务器故障、存储问题或数据问题都归到 DSH 上。

## 一、先选传输方式

项目 DSH-304 覆盖了两种主要传输：

| 传输 | 谁负责进程 | 常见用途 | 注意点 |
| --- | --- | --- | --- |
| stdio | DSH 随插件生命周期启动和停止子进程 | 本地脚本、单人工具、示例验证 | DSH 会清理继承环境中的疑似凭据变量和 `DSH_*` 变量；需要显式传入的变量应写入配置的 `env` |
| Streamable HTTP | 上游服务自行运行 | 远程服务、独立部署的工具 | 配置中提供 URL 与 headers；上游需要自行处理认证与访问控制 |

不要把真实密钥直接写进 YAML、命令参数或仓库。远程服务器还要额外确认数据存储位置、访问控制、删除方式和提供方责任。

## 二、一个可复现的最小实战

项目 DSH-304 使用一个本地 stdio 小服务器，提供两个工具：

- `remember`
- `recall`

它把键值写入本地 JSON 文件，不提供网络访问，也不调用模型。这个场景很小，但足以验证“加载、调用、跨会话读取”这条链路。

### 1. 准备示例

在仓库示例目录执行：

```bash
cd chapters/03-extension/04-mcp-integration/examples/mcp-demo-memory
npm install
node --check server.mjs
```

### 2. 用隔离 profile 启动

项目使用一次性 `DSH_HOME`、`DSH_AGENTS_HOME`、独立 `HOME` 和临时工作区，并通过 `--patch` 插入一个 `@deepseek-ai/dsh-mcp-client` 条目。启动命令的形态如下（具体文件和选项以章节中的示例为准）：

```bash
DSH_HOME=/tmp/dsh304-home DSH_AGENTS_HOME=/tmp/dsh304-agents HOME=/tmp/dsh304-home \
DSH_TELEMETRY_DISABLED=1 \
dsh --profile web --patch dsh-mcp.patch.yml --no-open --port 8802
```

不要在真实 Profile 上直接叠加实验配置；也不要复用真实 API Key。

### 3. 在会话 A 写入

在标准模式中发送一个明确的工具调用任务，例如让模型记住某个测试值。项目 DSH-304 实际观察到的工具名是：

```text
mcp__dshecho__remember
```

输入为：

```text
key=validation-drink
value=oolong-304a
```

工具返回：

```text
Stored validation-drink=oolong-304a
```

### 4. 新建会话 B 召回

在同一 Host 中新建会话，不复制会话 A 的内容，再让模型调用：

```text
mcp__dshecho__recall
```

输入 `{"key":"validation-drink"}`，结果应为：

```text
Recalled validation-drink=oolong-304a
```

这个案例证明了：

- 自定义最小 stdio 服务器可以被 DSH 加载；
- 两个工具可以按约定命名并真实执行；
- 新建会话可以通过同一服务器读取它写入的值。

它没有证明：真实记忆产品可以兼容、语义检索有效、MCP 资源接口可用、服务器重启或 DSH 重启后仍可召回，也没有覆盖 Streamable HTTP、OAuth 与生产级并发。

## 三、比配置更重要的安全边界

MCP 服务器代码、工具描述、服务器 instructions 和工具返回内容，都是外部输入。DSH 会把服务器 instructions 作为字面文本加入系统提示词，MCP prompt 模板目前不受支持。这意味着：

- 先审阅服务器来源和代码，再决定是否连接；
- 固定版本，记录数据目录和删除方式；
- 限制服务器能读到的数据和能访问的网络；
- 不因为工具名带有 `mcp__` 前缀就降低信任；
- 工具返回的文本仍然可能包含不可信内容，不能直接当作新的系统指令。

如果服务器启动失败，项目示例设置了 `failOnStartupError: true`，让错误更早出现。默认情况下，初始连接失败不一定阻止宿主启动，但相应工具不会出现。

## 四、常见问题

| 现象 | 检查方向 |
| --- | --- |
| 请求里没有 `mcp__` 工具 | 确认是否在正确目录启动、服务器是否已启动、Node.js 是否在 PATH 中、DSH 日志是否有启动错误 |
| 工具出现但调用失败 | 检查服务进程是否退出、存储路径是否可写、超时是否过短；工具列出不等于已连接 |
| 召回返回 `Not found` | 确认两次使用同一个 `serverName`、同一个存储路径，且数据文件没有被删除 |
| 想清理测试状态 | 停止隔离 DSH，删除示例数据文件和临时 `DSH_HOME`；不要删除真实工作区或真实 profile |

## 五、继续阅读

- [DSH-304 MCP 扩展：接入外部工具、资源与项目记忆](https://java2coffee.github.io/deepseek-harness-101/chapters/03-extension/04-mcp-integration/)
- [DSH-301 Profile、Bundle 与插件管理](https://java2coffee.github.io/deepseek-harness-101/chapters/03-extension/01-profiles-and-plugin-management/)
- [DSH-303 Skills 与 Agent 预设](https://java2coffee.github.io/deepseek-harness-101/chapters/03-extension/03-skills-and-agent-presets/)
- [项目首页](https://github.com/java2coffee/deepseek-harness-101)

下一篇建议读：《DeepSeek Harness 技术架构解析》。
