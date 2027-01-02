---
layout: tutorial
title: "DSH-301 · Profile、Bundle 与插件管理：安装、启用和回退扩展"
description: "DeepSeek Harness 101 教程：Profile、Bundle 与插件管理：安装、启用和回退扩展"
---

# DSH-301 · Profile、Bundle 与插件管理：安装、启用和回退扩展

> **文章状态：READY**  
> 任务编号：`DSH-301`｜所属模块：模块三 DSH 扩展与定制｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

## 学习目标

读完本文后，你将能够：

- 区分 Bundle（可安装的配置层）、Profile（描述启动组合的目录）与插件模块三者的职责。
- 用 `dsh plugin` 在隔离 Profile 中安装本地 Bundle，并用 `--dump-config` 核对该层是否进入生效配置。
- 通过 Web 插件页判断一个扩展是“已安装”“已启用”还是“正在运行”，知道安装成功不等于会话可用。
- 移除 Bundle 并核对层和依赖都已回退，遇到版本不兼容时优先处理范围而不是盲目豁免。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`（CLI 与 Web 同一安装） |
| 验证环境 | macOS 27.3.1 arm64；Node.js v26.14.0；pnpm 10.27.0；Google Chrome 159.0.8154.113；DSH Web UI 英文界面 |
| 验证状态 | 部分验证：本地 Bundle 的初始化、安装、分层、界面 Running、移除与清理已验证；在线启停、HMR、远程安装、版本豁免未验证 |
| 最后验证日期 | 2026-12-29 |

验证使用全新的 `DSH_HOME`、`DSH_AGENTS_HOME` 与临时 `HOME`，没有读取本机现有 Profile。会话模型侧使用本机回环上的脚本化受控测试模型：它不执行推理，assistant 文字是脚本内容，界面中的 Usage 0 tok 只表示端点没有返回用量数据，不代表真实消耗。插件加载、Web 页面、配置层与包管理结果均由 DSH 实际产生。

## 核心内容

### Profile 与 Bundle：同一个字段下的两种角色

Bundle 是附带一个配置层的 npm 包，它的 `package.json` 用 `dsh.bundle.patch` 声明“这个包贡献哪些插件行”。Profile 是 `$DSH_HOME/profiles/<name>` 下的启动目录，用 `dsh.profile.bundles` 按顺序列出“这套配置由哪些 Bundle 组成”，并有一个用户自己的 `cordis.patch.yml`。官方文档把两者区分得很清楚：没有东西同时是两者。

本章示例 `hello-bundle` 的 `package.json` 声明 `engines.dsh` 与 `dsh.bundle.patch`，`cordis.patch.yml` 只做一次 `insert`，把 `dsh-chapter301-hello-bundle` 作为插件行加入；`index.js` 另导出 `name` 和 `apply`，加载时打印一行日志。它不注册工具，也不修改模型行为，适合用来观察管理流程本身。

### 分层顺序与“真正生效”

官方文档给出的组合顺序是：各 Bundle 的 patch 按 `dsh.profile.bundles` 顺序应用；然后是 Profile 自己的 `cordis.patch.yml`；再是 `$DSH_HOME/cordis.patch.yml`；最后是命令行 `--patch`，按参数顺序应用。后应用层按行覆盖，并且会替换目标行的整个 `config`，不是深合并。

因此，判断一个扩展是否进入启动组合，不能只看 `dsh plugin add` 的退出码。本文使用 `dsh --profile chapter301 --dump-config` 查看组合结果：新增 Bundle 后出现独立的 `# == dsh-chapter301-hello-bundle` 层；移除后该字符串的计数回到 0。界面上的 Running 则用于确认插件模块确实由当前进程加载，两者是不同强度的证据。

### 安装、移除与版本兼容

`dsh plugin --profile <name> <pnpm 参数>` 会把参数转发给 pnpm。添加本地目录时，它把依赖写入 Profile 的 `package.json`；如果包声明了 `dsh.bundle`，还会把包名追加进 `dsh.profile.bundles`。移除命令同时撤销依赖和层。

安装前，DSH 会检查 `engines.dsh`，没有该字段时检查 DSH 相关 peer 依赖范围；不满足范围的包会在安装或启动时被拒绝。只有明确对“包名@版本 + 精确 DSH 版本”授权后，豁免才会写入 Profile 自己的 `compatibility.json`；升级插件或 DSH 都不继承授权。本章没有使用豁免，也不建议把豁免当作普通回退手段。

Web 的 Plugins 页面把 Installed Bundle、Built-in 插件和组件状态放在一起。插件管理服务的 README 说明：启用状态与加载成功不是一回事，已选择但加载失败的 Bundle 仍会出现在列表中并带错误；“Running”只描述当前运行实例。修改 Profile 会影响该 Profile 的所有会话，动手前应确认目标 Profile。

## 操作步骤

### 前置条件

- DSH `0.4.0-rc.1` 和可用的 pnpm；本文在 macOS 上执行。
- 一个隔离的 `DSH_HOME`，以及本章 `examples/hello-bundle`。
- 不向真实用户 Profile 安装示例。

### 步骤

1. 运行示例的结构测试。

```bash
cd chapters/03-extension/01-profiles-and-plugin-management/examples/hello-bundle
node --test tests/manifest.test.mjs
```

实际输出为 3 项测试全部通过，覆盖 manifest、`insert` 行和入口导出。

2. 在临时环境中创建 Profile，并安装本地 Bundle。

```bash
export HOME="$(mktemp -d)/home"; mkdir -p "$HOME/agents"
export DSH_HOME="$(mktemp -d)/dsh-home" DSH_AGENTS_HOME="$HOME/agents" DSH_TELEMETRY_DISABLED=1
dsh --profile chapter301 --from-default-profile web --dump-config >/dev/null
dsh plugin --profile chapter301 add "$PWD"
dsh --profile chapter301 --dump-config | grep -n "dsh-chapter301-hello-bundle"
```

3. 核对 Profile 清单与组合层。实际观察到以下变化：

```text
dependencies:
+ dsh-chapter301-hello-bundle link:/tmp/dsh301-bundle

"bundles": [
  "@deepseek-ai/dsh-base",
  "@deepseek-ai/dsh-web-app",
  "dsh-chapter301-hello-bundle"
]

1417:# == dsh-chapter301-hello-bundle
1419:  name: dsh-chapter301-hello-bundle
```

4. 用同一 Profile 启动 Web，打开 Plugins 页面。Installed 分组出现该 Bundle，详情页显示一个组件、状态 Running，Code source 为链接路径。启动日志同时出现 `[dsh-chapter301-hello] bundle plugin loaded`；退出后出现 unloaded。

5. 移除并复核。

```bash
dsh plugin --profile chapter301 remove dsh-chapter301-hello-bundle
dsh --profile chapter301 --dump-config | grep -c "dsh-chapter301-hello-bundle"
```

实际退出码为 0，`grep -c` 输出 `0`；Profile 的 `bundles` 列表恢复为 `dsh-base` 与 `dsh-web-app`，依赖字段也已清空。

### 常见失败与清理

- 包能安装却没有层：检查 `package.json` 是否声明 `dsh.bundle`。没有该声明的包只作为普通依赖，`dsh plugin` 会给出警告，但不会激活配置层。
- 层存在却看不到工具：先确认 `--dump-config` 中该行没有被后续层覆盖，再看详情页是否 Running。只凭“安装成功”下结论会误判。
- 移除后旧进程仍在运行：本文用新进程重新 dump-config 验证磁盘配置与层已消失；对运行中的宿主，是否立即卸载取决于 HMR 与配置刷新，本文没有验证在线切换。
- 回退顺序：先在 Profile 补丁中禁用或覆盖目标行，再移除 Bundle；移除前确认目标 Profile，不要直接编辑或删除真实 Profile。版本豁免不是常规回退，只在确认风险并完成授权后使用，本章未验证。

## 技术原理

DSH 启动时读取 Profile 的 `dsh.profile.bundles`，逐个解析 Bundle 的 patch 文件，再把用户 Profile 补丁、Home 补丁和命令行 overlay 依次叠加上去，得到一个插件树。Bundle patch 中的插件行按包名引用模块，因此安装后的 Bundle 才能通过 Node 的模块解析找到代码；而 `--patch` overlay 里的本地插件路径必须写成绝对路径，这一点在 DSH-302 会再次出现。

Profile 和 Bundle 的元数据都放在 `package.json` 的 `dsh` 字段，但一个描述“贡献什么”，一个描述“由谁组成”。这也解释了为什么移除 Bundle 要同时更新 `dependencies` 与 `dsh.profile.bundles`：前者决定包能否被解析，后者决定它的层是否被应用。

官方仓库中，`@deepseek-ai/dsh-base` 提供基础组合，`@deepseek-ai/dsh-web-app` 在其上插入 Web 宿主行和 Agent 预设注册表；本章的 `--from-default-profile web` 正是用随附模板建立这样的 Profile。插件管理服务在 `packages/boot/plugin-manager`，其版本兼容与豁免逻辑见该包的 README。

## 技术图表

![Plugins 页面左侧导航、Installed 分组与内置插件分组](images/01-plugin-bundle-installed.png)

*图 1：隔离 Profile 的 Plugins 页面。Installed 分组出现 `dsh-chapter301-hello-bundle`，列表行因列宽被界面省略号截断；Built-in 分组属于随附插件。截图来自实际 DSH Web UI 局部裁切。*

![Bundle 详情页显示版本、组件 Running 与代码来源](images/02-plugin-bundle-detail.png)

*图 2：同一 Bundle 的详情页，显示版本 0.1.0、Disable 操作、`Components 1 total`、唯一组件为 Running、Version information 中 Code source 为 `link:/tmp/dsh301-bundle`。Running 表示当前进程已加载该组件，不保证所有会话和模型都已看到它。*

## 实际案例

案例在隔离 Profile 中完成了四步验证：先初始化 `chapter301` Profile，再安装 `/tmp/dsh301-bundle`，随后用 `--dump-config` 观察到独立层，启动 Web 后在 Plugins 页面看到 Installed 条目、一个组件和 Running，最后移除 Bundle 并确认层计数为 0、依赖与 `bundles` 列表恢复。输入只有本章示例和临时目录，结果可复核。

案例的会话由脚本化受控测试模型驱动，用于把 Web 会话运行起来；插件页、配置层、启动日志和 Profile 清单由 DSH 实际产生，不依赖模型推理。限制是：没有验证远程 Git 安装、构建脚本授权、`plugin_manager` 工具调用、自定义插件索引、在线启停与 HMR、版本豁免、其他 Profile 或平台。

## 本章小结

- Bundle 贡献配置层，Profile 列出启动时按顺序应用的 Bundle；两者用不同的 `dsh` manifest，不能混称为“插件”。
- 安装成功只说明依赖落盘；`--dump-config` 证明层进入组合，详情页 Running 与启动日志证明模块被加载。
- 回退优先走禁用或移除，移除后要同时核对依赖、`bundles` 列表和组合层；版本豁免是带有明确风险与范围限制的兼容性放行。
- 操作应在隔离 Profile 中进行，并在公开证据中记录实际命令、输出与未验证范围。

## 参考资料

1. [packages/util/official-bundles/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/official-bundles/README.zh.md) 与 [packages/boot/plugin-manager/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/boot/plugin-manager/README.zh.md)（固定 commit）。
2. [README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/README.zh.md)：启动器、Profile 与插件管理入口的官方说明。
3. [docs/user/guide/plugin-market.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/plugin-market.zh.md)：插件索引与安装边界；本章未使用在线市场。
4. [docs/user/develop/basic/index.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/index.zh.md) 与 [config.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/config.zh.md)：插件、工具和配置的基础约定。
5. 本文公开证据：[dsh301-profiles-and-plugins.txt](../../../evidence/dsh301-profiles-and-plugins.txt)。
6. 本文示例：[hello-bundle](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/03-extension/01-profiles-and-plugin-management/examples/hello-bundle/README.md)。

## 章节导航

[← 上一篇](../../02-core/05-harness-working-principles/) ｜ [返回目录](../../../) ｜ [下一篇 →](../02-first-plugin-and-tool/)
