# DSH-404 示例：只读项目巡检

本目录提供巡检清单和可运行示例项目，用于配合文章在隔离的 DSH 环境中创建定时巡检任务。

## 目录

- `audit-checklist.md`：巡检范围、检查项、输出格式与清理要求。
- `project-audit-demo/`：带 3 个通过的测试的小型 Node.js 项目；`scripts/audit.mjs` 输出 JSON 巡检结果。

## 离线验证

```bash
cd project-audit-demo
node --test
node scripts/audit.mjs
```

2026-12-29 在 Node.js `v26.14.0` 上实际运行：3 个测试通过；巡检 JSON 报告 4/4 个必需文件存在、2 个待办标记、测试退出码 0、`passed` 3、`failed` 0。更完整的隔离 Web UI 验证记录见 `docs/evidence/dsh404-scheduled-project-audit.txt`。

## 在 DSH 中使用

在隔离的 DSH Web Profile 中把 `project-audit-demo/` 添加为工作区，然后通过自动化任务页面或对话让模型调用 `schedule_create` 创建一个每个工作日 09:00 的只读巡检任务，目标选择“每次新建会话”，指令写入：

```text
请对 project-audit-demo 运行只读巡检：执行 node scripts/audit.mjs，读取真实输出，并给出不超过五行的结论。不要修改文件、不要提交。
```

验证时先使用“立即执行”，在新建会话中查看真实命令输出、工具详情与结论，再核对“任务运行记录”。验收后删除教学任务并确认隔离存储为空。不要在真实 Profile 中保留教学任务。
