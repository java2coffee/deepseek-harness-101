# DSH-303 示例：项目级 Skill 与最小 Agent 预设

- `release-notes-workspace/`：带项目级 Skill 的工作区。复制到临时目录并执行 `git init` 后再作为 DSH 会话工作区，避免把教程仓库根目录误当成项目根。
  - `.dsh/skills/release-note-helper/SKILL.md`：rank 100 的项目 Skill。
  - `.agents/skills/shadowed-example/SKILL.md`：frontmatter 中同为 `release-note-helper`，rank 200，用来验证优先级。
  - `.dsh/skills/demo-user-only.md`：扁平文件，`disable-model-invocation: true`。
- `presets/release-notes.patch.yml`：通过 `dsh web --patch` 注入的最小 Agent 预设声明，只用于隔离 profile 验证；`plugins: []` 表示不挂载任何子插件，不是可直接用于日常任务的模式。
- `tests/example.test.mjs`：只读检查 Skill frontmatter、调用策略字段和预设 overlay 形状。

## 验证命令

```bash
node --test tests/example.test.mjs
```

准备一个临时项目工作区并启动常规 Web UI，验证 Skill 目录与按需加载：

```bash
cp -R release-notes-workspace /tmp/dsh303-workspace
cd /tmp/dsh303-workspace && git init && git add . && git commit -m "chore: add release note examples"
dsh web
```

将 `/tmp/dsh303-workspace` 添加为工作区，新建标准模式会话并发送“请按项目约定准备一次发布说明草稿。”。在 Trajectory 中打开 `skill` 工具调用，结果应包含 `release-note-helper` 的正文，且资源基目录指向工作区 `.dsh/skills/release-note-helper`。`demo-user-only` 不应出现在模型可见的 Skill 目录中；即使模型直接尝试加载，也应得到不可用于模型调用的错误。

验证最小预设时，从本目录用绝对路径追加 overlay：

```bash
dsh web --patch /absolute/path/to/presets/release-notes.patch.yml
```

打开 `Settings → Agent presets`，在 Custom 分组应看到 `Release Notes`（id 为 `release`）。该 overlay 未持久化到 profile；本次验证只确认声明被注册并在设置页列出，没有验证选择该预设后的会话行为。
