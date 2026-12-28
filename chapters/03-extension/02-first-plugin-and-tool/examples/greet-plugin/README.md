# DSH-302 示例：可配置的 greet 工具插件

`src/greet-tool.ts` 导出 `apply(ctx, config)`，用 `inject = ['tools']` 等待工具注册表，通过 `defineTool` 注册 `greet`；`Config` 用 Schemastery 声明 `greeting`，默认值为 `Hello`。

## 前置条件

- DSH `0.4.0-rc.1` 与本机可用的 `dsh` 命令；
- Node.js `>=22.18`（本次使用 v26.14.0，直接加载可擦除类型的 TypeScript）；
- pnpm 10 或同类包管理器。

## 运行

在本目录安装示例自己的依赖，并生成带绝对插件路径的本地 overlay：

```bash
pnpm install
node --test tests/*.test.mjs
node scripts/write-overlay.mjs cordis.local.yml "Hi there"
```

在任意准备用作会话工作区的目录启动 DSH：

```bash
dsh web --patch /absolute/path/to/greet-plugin/cordis.local.yml
```

打开 Web UI，向模型发送 `Use the greet tool to greet Ada.`。工具应返回 `Hi there, Ada!`，Trajectory 的 TOOL 详情能看到参数 `name=Ada`、结果与 `greet` 的参数 schema。

官方教程以源码 checkout 的 `pnpm dsh web --patch` 为标准开发路径；本示例在已安装的 0.4.0-rc.1 上用本地依赖和同一 overlay 结构验证，未验证源码 checkout 路径。overlay 中的插件路径必须是绝对路径，`scripts/write-overlay.mjs` 就是为不同机器生成该文件。停止 DSH 并移除 `--patch` 后重启，工具应从模型工具目录消失；详情见本章公开证据。
