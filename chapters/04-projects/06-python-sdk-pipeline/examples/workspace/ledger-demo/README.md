# ledger-demo（一次性工作区模板）

这是一个只用于 DSH-406 演示的小型 Python 项目。`ledger.py` 的 `parse_amount` 故意没有处理千位分隔符，`test_ledger.py` 中的两个测试因此失败。

流水线运行时，`run_pipeline.py` 会把本目录复制到新的临时目录，再让 Python SDK 启动的 DSH 运行时在该副本中读取测试失败、修复实现并重新运行测试。本目录本身不会被修改，也不会被提交。

验证命令：

```bash
python3 -m unittest -q
```

预期起始状态：3 个测试中 1 个通过、2 个失败。
