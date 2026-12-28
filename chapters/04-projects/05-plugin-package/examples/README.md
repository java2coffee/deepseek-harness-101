# DSH-405 示例：dsh-greeting-bundle

本目录只有一个最小组合包 `dsh-greeting-bundle/`。它注册带 `greeting` 配置的 `greet` 工具，用来验证清单、配置层、模块入口、配置 schema、安装、调用与移除。

## 目录

- `dsh-greeting-bundle/package.json`：`dsh.bundle.patch`、`engines.dsh` 与依赖声明。
- `dsh-greeting-bundle/cordis.patch.yml`：插入 `greeting` 插件行。
- `dsh-greeting-bundle/index.js`：导出 `Config` 与 `apply`，注册 `greet`。
- `dsh-greeting-bundle/src/greeting.js`：可离线测试的格式化函数。
- `dsh-greeting-bundle/test/greeting.test.js`：5 项 `node --test` 测试。

## 离线测试

```bash
(cd dsh-greeting-bundle && node --test)
```

2026-12-29 在 Node.js `v26.14.0` 上实际运行：5 项全部通过。

## 隔离安装与移除

请先设置隔离的 `DSH_HOME`，不要把下面的 profile 创建在真实用户 Home 中：

```bash
dsh --profile webdemo --from-default-profile web --dump-default-config >/dev/null
dsh plugin --profile webdemo add ./dsh-greeting-bundle
dsh --profile webdemo --dump-config | grep -n -A2 "== dsh-greeting-bundle"
dsh plugin --profile webdemo remove dsh-greeting-bundle
```

实际验证结果：安装退出码 0，`--dump-config` 含 `dsh-greeting-bundle` 层与 `id: greeting` 行；Plugins 页面显示 v0.1.0 与 Running；`greet` 工具默认返回 `Hello, Ada!`；通过 `--patch` 覆盖 `greeting: Hi there` 后返回 `Hi there, Ada!`；非法 `greeting: 123` 在启动时报 `ValidationError: invalid config`；移除后层计数为 0，工具列表不再包含 `greet`。完整记录见章节公开证据。

## 依赖解析说明

示例包目录不包含 `node_modules`。为了让链接安装能从 DSH 运行时解析已提供的模块，`@deepseek-ai/cordis`、`@deepseek-ai/dsh-tools` 与 `@deepseek-ai/schemastery` 都声明为 `peerDependencies`，并在 `devDependencies` 中保留同一范围。若目标环境不提供相应 peer，需要按官方打包文档调整依赖并在包内安装依赖后再链接安装。

本示例不发布到 npm、不创建远程仓库、不包含真实凭据。
