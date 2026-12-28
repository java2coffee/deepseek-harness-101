# DSH-105 示例：最小 Node.js 项目

这是 `DSH-105` 使用的起始仓库：一个只有三个测试的最小 Node.js 项目。`src/slugify.js` 目前抛出“未实现”错误，所以测试应当先失败；任务完成后，三个已有测试和一个新增的空输入测试都应当通过。

## 文件

```text
examples/
├── package.json
├── src/
│   └── slugify.js
└── test/
    └── slugify.test.js
```

## `slugify(text)` 的约定

1. 把文本转为小写。
2. 把 ASCII 字母或数字以外的字符连续段替换为一个连字符。
3. 去掉首尾的连字符。
4. 清洗后没有剩余字符时返回空字符串。
5. 只保留 ASCII 字母与数字，其他字符都视为分隔符。
6. 不引入任何外部依赖，只使用 Node.js 内置能力。

例如：`slugify("  Release, v0.4!  ")` 的结果是 `release-v0-4`；`slugify("")` 的结果是 `""`。

## 运行

已验证环境为 Node.js `v26.14.0`。进入本目录后运行：

```bash
node --test
```

也可以运行 `npm test`，它调用同一个 `node --test` 脚本。本文的审批截图来自另一轮把会话切到 `Read Only` 的演练；默认 `Workspace Write` 运行没有出现审批提示，`npm` 缓存目录是否触发审批也没有在本章验证。

起始状态下测试会因 `slugify() is not implemented` 而失败。这是练习的预期起点，不是环境故障。实现并补充“空输入返回空字符串”的测试后，应看到 4 个测试全部通过。

## 复制到工作区

不要直接在教程仓库里运行本节任务。从教程仓库根目录进入本章目录，再把示例复制到一个独立的工作区，例如：

```bash
cd chapters/01-quick-start/05-first-code-task
mkdir -p "$HOME/DSH/demo-workspace"
cp -R examples/. "$HOME/DSH/demo-workspace/"
cd "$HOME/DSH/demo-workspace"
git init
git add .
git commit -m "chore: add failing slugify exercise"
```

这样 DSH 的修改、测试和 `git diff` 都发生在副本里，教程仓库本身保持不变。示例不包含任何凭据、真实 API Key 或预生成截图。
