# DSH-201 示例：用文件工具定位并修复 slugify

这是 `DSH-201` 使用的起始仓库。`slugify` 的当前实现没有折叠连续分隔符，也只去掉首尾各一个连字符；测试套件中有两个失败用例。仓库同时包含两个调用点，便于练习先搜索、再精读、后修改。

## 文件

```text
examples/
├── package.json
├── src/
│   ├── slugify.js
│   └── posts.js
└── test/
    ├── slugify.test.js
    └── posts.test.js
```

## 约定

`slugify(text)` 应把文本转为小写，把 ASCII 字母或数字以外的字符连续段替换为一个连字符，去掉首尾全部连字符；清洗后为空时返回 `""`。只使用 Node.js 内置能力。

起始状态下运行 `node --test`，`slugify.test.js` 中“collapses repeated separators”和“trims all leading and trailing separators”会失败，其余测试通过。实现修复并补充连续分隔符的回归测试后，应看到 8 个测试全部通过。

## 运行

已验证环境为 Node.js `v26.14.0`。进入本目录后运行：

```bash
node --test
```

## 复制到独立工作区

不要直接在教程仓库中运行 DSH 任务。从仓库根目录进入本章目录，再复制到独立工作区：

```bash
cd chapters/02-core/01-files-and-code-context
mkdir -p "$HOME/DSH/dsh-201-demo"
cp -R examples/. "$HOME/DSH/dsh-201-demo/"
cd "$HOME/DSH/dsh-201-demo"
git init
git add .
git commit -m "chore: add failing slugify exercise"
```

示例不包含凭据、真实 API Key 或预生成截图。
