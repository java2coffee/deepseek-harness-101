# 发布说明工作区

这是一个带项目级 Skill 的最小 DSH 工作区：

- `.dsh/skills/release-note-helper/SKILL.md`：项目 DSH Skill，rank 100。
- `.agents/skills/shadowed-example/SKILL.md`：同名但 name 同为 `release-note-helper`，rank 200，仅用于验证优先级；它不应生效。
- `.dsh/skills/demo-user-only.md`：扁平文件 Skill，`disable-model-invocation: true` 示例。

项目根目录由最近的 `.git` 祖先确定。把本目录复制到临时位置并执行 `git init` 后再启动 DSH，避免把教程仓库根目录误当成项目根。
