# dsh-greeting-bundle

一个用于 DSH-405 教学的最小 DeepSeek Harness（DSH）组合包（bundle）。它向 profile 插入一个 `greeting` 插件行，并注册带配置项的 `greet` 工具。

## 兼容范围

- 验证过的 DSH：`0.4.0-rc.1`（安装该版本 CLI 的隔离 profile）。
- `engines.dsh`：`>=0.4.0-rc.1 <0.5.0`。DSH 会在安装和 profile 启动时检查该范围。
- 未在其他 DSH 版本、操作系统或 Node.js 版本上验证。

## 内容

| 文件 | 作用 |
| --- | --- |
| `package.json` | 包清单；`dsh.bundle.patch` 声明配置层；`engines.dsh` 声明兼容范围 |
| `cordis.patch.yml` | 向 profile 插入 `id: greeting` 的插件行 |
| `index.js` | 导出 `Config` 与 `apply`，注册 `greet` 工具 |
| `src/greeting.js` | 可用 Node.js 直接测试的问候格式化逻辑 |
| `test/greeting.test.js` | `node --test` 单元测试 |

## 配置

`greeting` 默认值为 `Hello`。在启动时的 `--patch` 文件里覆盖整行配置：

```yaml
- id: greeting
  config:
    greeting: Hi there
```

## 安装与移除（使用隔离 Harness home）

以下安装命令在包的上一级目录，即本章的 `examples/` 目录执行：

```bash
export DSH_HOME=/absolute/path/to/isolated-dsh-home
dsh --profile webdemo --from-default-profile web --dump-default-config >/dev/null
dsh plugin --profile webdemo add ./dsh-greeting-bundle
dsh --profile webdemo --dump-config | grep -n "dsh-greeting-bundle"
dsh plugin --profile webdemo remove dsh-greeting-bundle
```

`--profile webdemo` 是本文验证时创建的独立 profile；请替换为自己的名称。包不发布到 npm，也不访问远程仓库。

## 已知限制

- 只提供一个同步字符串工具，不读写文件、不访问网络。
- 不包含 Web UI、本地化资源、图标、详情文档页或客户端插件。
- 配置为非法 DSH 版本范围、缺少 `dsh.bundle.patch` 或无法解析的导入时，加载会失败；具体诊断以 Host 输出为准。
- 示例依赖均声明为 peerDependencies 并在 devDependencies 中保留范围；若宿主不提供这些模块，需要按官方打包文档调整依赖并在包内安装依赖。
