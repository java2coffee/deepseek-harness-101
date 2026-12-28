# DSH-202 示例：命令、心跳脚本与后台任务

这是 `DSH-202` 使用的起始仓库。它有两个用途：

- `node --test` 运行两个快速测试，用于观察前台命令与退出状态。
- `node heartbeat.js demo` 每秒打印一行进度，直到收到 `SIGINT` 或 `SIGTERM`，用于观察后台任务、`job_list`、`job_output` 与 `job_kill`。

## 文件

```text
examples/
├── package.json
├── heartbeat.js
├── src/
│   └── format.js
└── test/
    └── format.test.js
```

## 前台运行

已验证环境为 Node.js `v26.14.0`。进入本目录后运行：

```bash
node --test
node heartbeat.js demo
```

第二条命令会持续输出 `demo tick=...`；按 `Ctrl+C` 会打印 `demo stopping on SIGINT` 并退出。它不会写入工作区文件，也不会访问网络。

## 复制到独立工作区

不要直接在教程仓库中运行 DSH 任务。从仓库根目录进入本章目录，再复制到独立工作区：

```bash
cd chapters/02-core/02-shell-and-jobs
mkdir -p "$HOME/DSH/dsh-202-demo"
cp -R examples/. "$HOME/DSH/dsh-202-demo/"
cd "$HOME/DSH/dsh-202-demo"
git init
git add .
git commit -m "chore: add heartbeat exercise"
```

示例不包含凭据、真实 API Key 或预生成截图。后台任务只应在隔离测试环境中启动，并在结束前确认已经停止。
