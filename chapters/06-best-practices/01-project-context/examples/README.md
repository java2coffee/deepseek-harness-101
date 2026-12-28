# DSH-601 示例：项目上下文夹具

这是一个只用于验证 DSH 项目上下文的最小 Node.js 仓库。它不依赖第三方包，也不包含真实凭据。

## 目录

| 路径 | 作用 |
| --- | --- |
| `AGENTS.md` | 项目根目录的持久规则，仓库范围生效 |
| `packages/demo/AGENTS.md` | 只在 `packages/demo` 子树生效的补充规则 |
| `.agents/skills/release-note-helper/SKILL.md` | 项目级 Skill，按需加载正文 |
| `user-global-AGENTS.md` | 用户全局指令夹具；只在隔离环境中复制到 `$DSH_AGENTS_HOME/AGENTS.md` |
| `packages/demo/src/demo.js`、`packages/demo/CHANGELOG.md` | 供读取的示例源码与变更记录 |
| `test/demo.test.js` | 示例自测，用于确认夹具可运行 |

## 在隔离环境中准备

不要读取本机真实的 `~/.dsh` 或 `~/.agents`。在临时目录中创建全新的 `DSH_HOME`、`DSH_AGENTS_HOME` 与工作区，然后把本目录复制成工作区并初始化 Git：

以下命令从仓库根目录执行；若已在别处，把源路径换成该示例目录的实际位置：

```sh
cp -R chapters/06-best-practices/01-project-context/examples /tmp/dsh601-demo-workspace
cd /tmp/dsh601-demo-workspace
git init
git config user.name "DSH Example"
git config user.email "example@localhost"
git add .
git commit -m "chore: add project context fixture"
```

仅在这次隔离运行中，把用户全局夹具放到共享 agents 根目录：

```sh
mkdir -p /tmp/dsh601-agents
cp user-global-AGENTS.md /tmp/dsh601-agents/AGENTS.md
```

启动 DSH 时，把 `DSH_AGENTS_HOME` 指向该目录，并确认 `DSH_HOME` 也是新的临时目录。工作区根目录必须有 `.git`，这样 DSH 才能把仓库根识别为项目根。

## 验证任务

1. 新建新会话，选择标准模式，发送：“读取 `packages/demo/src/demo.js`，列出当前适用的 `AGENTS.md`，然后按 `release-note-helper` Skill 的步骤起草一条发布说明，只描述仓库中真实存在的内容。”
2. 查看第一次模型请求中的指令基线：应有用户全局 `AGENTS.md` 和项目根 `AGENTS.md`，此时不应包含 `packages/demo/AGENTS.md`。
3. 在成功读取 `packages/demo/src/demo.js` 后查看下一次请求：应出现 `Additional instructions from: packages/demo/AGENTS.md`。
4. 让模型调用 `skill` 工具加载 `release-note-helper`，在工具结果中核对 `<skill_content name="release-note-helper">` 与正文。
5. 如需验证刷新，可在读取嵌套文件后编辑 `packages/demo/AGENTS.md`：下一次模型请求应出现 `Updated instructions from:`；删除该文件并再次成功读取子目录中的文件后，应出现 `Instructions removed:`。

## 边界

- 示例只验证文件加载、刷新与 Skill 按需加载，不代表真实模型对规则的遵循程度。
- 本项目夹具中的 `node --test` 只跑示例自测；正式验证使用本机回环的脚本化受控测试模型，它不执行推理，assistant 文字由脚本产生。
- 规则文件不是安全边界。需要限制文件访问时，应使用 DSH 的沙箱、文件策略与审批。
