# ledger-demo：可复现的缺陷修复练习

这是一个没有第三方依赖的 Node.js 小仓库，供 DSH-402 练习“先复现、再补回归测试、最小修复、全量验证”。金额都以整数“分”保存，`formatCents` 只负责展示。

## 背景与缺陷报告

月度账本汇总在两种输入下表现不对：

1. 空账本会让 `summarizeLedger([])` 抛出读取 `category` 的 `TypeError`，因为实现先取第一条记录作为汇总起点。
2. 手工补录的记录缺少 `amount` 时，该分类的汇总结果变成 `NaN`，并影响后续计算。

`summarizeLedger(entries)` 的公开约定：

- 按 `category` 汇总金额；分类缺失时归入 `uncategorized`。
- 空账本返回空对象 `{}`。
- `amount` 不是有限数字的记录应被忽略，其余记录继续汇总。
- 负数金额表示退款，必须保留。
- 不改变函数名与返回结构，不引入外部依赖。

## 起始状态

实现见 [`src/ledger.js`](src/ledger.js)，现有断言见 [`test/ledger.test.js`](test/ledger.test.js)。`src/ledger.js` 故意保留了上述缺陷；测试已覆盖空账本，但还没有覆盖“缺少 amount”的记录，这正是需要先补的回归用例。

先确认基线：

```sh
node --test; echo "exit=$?"
```

预期观察到 6 个测试、1 个失败（空账本），`exit=1`。环境不同可能影响输出的排版，但测试数量和失败原因应一致。

## 验收标准

1. 为“缺少 amount 的记录”新增回归测试，并在修改实现前运行，确认新测试失败。
2. 修复后 `node --test; echo "exit=$?"` 显示 7 个测试全部通过、`exit=0`。
3. `summarizeLedger([])` 返回 `{}`；缺金额的记录不贡献 NaN；负数金额与缺失分类仍符合约定。
4. 不引入依赖，不改函数签名或返回结构。

## 文件

| 路径 | 作用 |
| --- | --- |
| `src/ledger.js` | 含缺陷的汇总实现与金额展示函数 |
| `test/ledger.test.js` | 现有测试，含一个失败用例 |
| `package.json` | `npm test` 与 `node --test` 的脚本入口 |

示例只用于教学，不是生产账本；没有持久化、并发写入、货币换算和输入校验层。修复不需要也不应该创建 Git 提交或推送；是否初始化 Git 由你的练习环境决定。
