# project-audit-demo

DSH-404 的只读巡检示例项目。它有一个小的金额格式化模块和 3 个通过的 Node.js 测试。

## 运行

```bash
node --test
node scripts/audit.mjs
```

## 巡检口径

巡检只做三件事：核对必需文件是否存在、统计文本中的待办标记、运行测试并读取退出码。脚本不写文件，也不访问网络。

## 后续工作

- TODO: 补充货币后缀的示例。
- FIXME: 记录依赖升级时的回归步骤。
