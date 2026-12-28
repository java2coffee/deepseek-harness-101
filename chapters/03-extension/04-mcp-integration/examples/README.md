# DSH-304 示例：最小本地 MCP 服务器

这些文件用于在隔离环境中观察 DSH 作为 MCP 客户端的加载、命名和调用行为。`mcp-demo-memory/` **不是** DeepSeek 或任何官方记忆系统，只是一个把键值写入 JSON 文件的测试夹具，不执行推理、不访问网络。

## 文件

- `mcp-demo-memory/server.mjs`：使用 `@modelcontextprotocol/server` `2.2.0` 的 stdio 服务器，注册 `remember` 与 `recall`。
- `mcp-demo-memory/dsh-mcp.patch.yml`：插入一个 `@deepseek-ai/dsh-mcp-client` 条目，`serverName` 为 `dshecho`，工具最终显示为 `mcp__dshecho__remember` 与 `mcp__dshecho__recall`。
- `mcp-demo-memory/package.json` / `package-lock.json`：固定示例依赖。
- `mcp-demo-memory/.gitignore`：忽略依赖与本地测试数据。

## 环境与运行

验证环境为 macOS 27.3.1 arm64、Node.js `v26.14.0`、DSH `0.4.0-rc.1`；锁定的服务端包声明 Node.js `>=20`。示例实际执行过：

```sh
cd chapters/03-extension/04-mcp-integration/examples/mcp-demo-memory
npm install
node --check server.mjs
```

`npm install` 在验证机完成，`node --check` 通过。DSH 会自动启动服务器；通常不需要单独执行 `node server.mjs`，因为它是通过标准输入输出工作的。

在已经配置好隔离模型的 profile 中，从示例目录启动 DSH：

```sh
DSH_HOME=/tmp/dsh304-home DSH_AGENTS_HOME=/tmp/dsh304-agents HOME=/tmp/dsh304-home \
DSH_TELEMETRY_DISABLED=1 \
dsh --profile web --patch dsh-mcp.patch.yml --no-open --port 8802
```

```text
请记住验证饮品是 oolong-304a。只调用本地 MCP 写入工具，给出简短确认，不要做其他操作。
```

确认工具调用输出 `Stored validation-drink=oolong-304a`，然后新建会话发送：

```text
我的验证饮品是什么？请调用本地 MCP 召回工具查询，简短回答。
```

应看到 `Recalled validation-drink=oolong-304a`。数据写入示例目录下的 `data/memory.json`；`DSH_MCP_DEMO_STORE` 可覆盖路径，但不要在真实 profile 中指向重要数据。

## 只在隔离环境验证

- 从示例目录启动，或把 `cwd` 改为 `server.mjs` 所在的绝对路径；`cwd: !!js process.cwd()` 依赖启动目录。
- `failOnStartupError: true` 让初始连接失败更早暴露。若要在没有 Node.js 或依赖的机器上启动，应先在隔离环境安装依赖，而不是修改真实 profile。
- 验证时的模型是独立的回环脚本化测试模型：不执行推理、assistant 文字为脚本、Usage 0 tok 非真实消耗。它不属于本章示例，章节不包含真实密钥。
- 示例没有实现 MCP 资源、HTTP、OAuth、并发写入锁或生产级错误处理。测试结束后停止 DSH，并删除隔离目录和 `data/memory.json`。
