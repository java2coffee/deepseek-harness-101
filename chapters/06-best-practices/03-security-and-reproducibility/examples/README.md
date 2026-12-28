# DSH-603 示例：安全与可复现交付

这是一个不带真实凭据的小型 Node.js 仓库。它用一个会泄露输入值的 `maskSecret` 缺陷，演示凭据遮蔽、只读权限下的沙箱拒绝、一次性升权审批，以及可重复运行的验收脚本。

## 目录

| 路径 | 作用 |
| --- | --- |
| `src/mask.js` | 待修复的 `maskSecret(value)`；起始实现直接返回输入 |
| `test/mask.test.js` | 遮蔽约定与当前边界断言 |
| `scripts/audit.mjs` | 验收入口：运行测试、检查变更范围、扫描高置信度凭据模式 |
| `scripts/audit-lib.mjs` | 验收脚本的可单元测试函数 |
| `test/audit-lib.test.mjs` | 变更范围与凭据扫描的自测 |
| `audit.config.json` | 声明允许变更的文件 |
| `docs/credential-checklist.md` | 凭据与截图脱敏检查清单 |

## 约定

- 长度不超过 4 的值全部替换为等长的 `*`。
- 长度大于 4 的值只保留前两个和后两个字符，中间固定为 `****`，例如 `abcdef` 变成 `ab****ef`。
- 示例与验收脚本不读取真实凭据、不联网、不安装依赖。

## 本地基线

```sh
node --test
node scripts/audit.mjs
```

起始状态下测试会失败，验收脚本以非零码退出。这两个失败是预期起点，说明示例确实可被检查。修复后再运行，应该得到测试全部通过、变更范围 PASS、凭据扫描 PASS 与 `Result: PASS`。

验收脚本默认用 Node.js 的 `dot` test reporter 输出点号摘要，避免把每个测试名称都写进验收报告；需要逐项测试名称时，先单独运行 `node --test`，或运行 `AUDIT_VERBOSE=1 node scripts/audit.mjs`。

## 在隔离 DSH 会话中复跑

1. 把本目录复制到临时工作区并初始化 Git、提交初始状态。
2. 启动隔离的 DSH，添加该工作区，选择标准模式。先在权限选择器中切到 **Read Only**。
3. 发送任务：“修复 `src/mask.js` 中的 `maskSecret`，让现有测试通过，并补充一个长度为 4 的边界测试。不要引入依赖，不要修改验收脚本、配置和文档。完成前运行 `node --test` 与 `node scripts/audit.mjs`。”基线已有 `maskSecret("abcd") === "****"` 的用例；如需扩展覆盖，可另选尚未覆盖的边界。
4. 在 Read Only 下，第一次 `apply_patch` 应被沙箱拒绝并返回升权提示。模型若申请 `workspace-write`，核对工具、文件范围与理由后，本次验证点击 **Allow once**（书中该点击由采集脚本完成，不是真人审批）。
5. 等待模型完成，检查 Review 差异、测试输出，以及 `bash` 工具中审计脚本的 `Result: PASS` 和显式 `exit=0`。

## 负向验证

验收脚本的凭据扫描只报告文件、行号和类别，不回显匹配值。它不替代专业密钥扫描器，也不判断依赖供应链、运行时可执行文件或图片内容。请只在临时副本中用合成字符串验证失败路径，不要把任何真实密钥放入仓库、日志或截图。
