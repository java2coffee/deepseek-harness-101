# ledger-refactor-demo：用 Team 共享任务板完成跨模块重构

这是 DSH-401 中 `ledger-demo` 的扩展版本，用来练习“不改变外部行为”的小型重构：`src/report.js` 与 `src/invoice.js` 各自实现了几乎相同的金额格式化逻辑。目标是把它们抽到共享模块，并迁移两个调用方。

## 起始状态

这是一个没有第三方依赖的 Node.js 仓库，金额同样以整数“分”保存：

| 路径 | 作用 |
| --- | --- |
| `src/ledger.js` | 已修复的账本汇总与基础展示函数 |
| `src/report.js` | 月度报表：先汇总，再在模块内用本地 `formatMoney` 格式化 |
| `src/invoice.js` | 发票行项目：在模块内用本地 `formatInvoiceMoney` 格式化金额与合计 |
| `test/ledger.test.js` | 汇总回归测试 7 项 |
| `test/report.test.js` | 月度报表输出测试 2 项 |
| `test/invoice.test.js` | 发票计算与输出测试 3 项 |

先确认所有基线测试通过：

```sh
node --test; echo "exit=$?"
```

预期 12 个测试全部通过、`exit=0`。

## 重构目标

1. 新建共享模块，导出 `formatMoney(cents)`；行为必须与两个调用方现有输出一致：`0` → `$0.00`，`123456` → `$1,234.56`，`-50` → `-$0.50`，千分位只用于整数美元部分。
2. `src/report.js` 与 `src/invoice.js` 都改为从共享模块导入，删除各自的本地实现。
3. 为共享模块补充直接测试，覆盖零、分、千分位与负数。
4. 不改变 `renderMonthlyReport`、`invoiceTotalCents`、`renderInvoice`、`renderInvoiceTotal` 的名称、参数与返回值；不引入依赖。

## 验收标准

1. 重构前 `node --test` 为 12 项通过；重构后新增共享模块测试 4 项，共 16 项全部通过、`exit=0`。
2. `git status --short` 显示新增 `src/money.js` 与 `test/money.test.js`，`git diff --stat` 显示只改动 `src/report.js` 与 `src/invoice.js`，没有无关文件。未 `git add` 的新文件不会出现在 `git diff` 里，需要两者结合核对。
3. `git grep` 或人工检查确认两个调用方都不再保留本地金额格式化实现。

## Team 任务拆分建议

在测试会话树开启 Team 后，可按以下顺序拆分共享任务：

1. 建立 `src/money.js`、迁移 `src/report.js`、新增 `test/money.test.js`；写入范围 `src/money.js`、`src/report.js`、`test/money.test.js`。
2. 依赖任务 1，迁移 `src/invoice.js`；写入范围 `src/invoice.js`。

两个任务共享同一工作树。先完成共享模块再迁移发票模块，可以让发票任务在实现与测试上都有可依赖的基线；不要让两个成员同时写 `src/money.js`。任务板只是协调工具，不提供目录隔离或写入锁。

示例只用于教学，不对接真实账务系统；没有并发写入、持久化、货币换算与权限控制。练习时不要提交或推送。
