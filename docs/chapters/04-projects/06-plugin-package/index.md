---
layout: tutorial
title: "DSH-406 · 项目六：开发并验证一个可安装的插件包"
description: "DeepSeek Harness 101 教程：项目六：开发并验证一个可安装的插件包"
---

# DSH-406 · 项目六：开发并验证一个可安装的插件包

> **文章状态：READY**  
> 任务编号：`DSH-406`｜所属模块：模块四 DSH 项目实战｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

本地 `--patch` 能让插件跑起来，但要交付给别人，还需要一份可安装的组合包（bundle）：清单声明它贡献哪层配置，配置层按包名引用入口，入口导出配置与工具，最后还要能在隔离 profile 里安装、核对、调用、覆盖配置并干净移除。本章用最小示例 `dsh-greeting-bundle` 走完整个生命周期。

## 学习目标

- 分清组合包与 profile 两种 manifest，知道 `dsh.bundle.patch`、模块入口和 `engines.dsh` 各自的作用。
- 会用配置 schema 注册带默认值的 `greet` 工具，并让非法配置在加载时失败。
- 会在隔离 profile 中安装本地包，用 `--dump-config`、Plugins 页面和真实工具调用验证加载。
- 会覆盖配置、核对默认输出、移除包并确认配置层与工具都消失。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；pnpm `10.27.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；隔离 `DSH_HOME` 中由内置 `web` 模板创建的 `webdemo` profile |
| 验证状态 | **部分验证**：包目录 `node --test` 5 项通过；`dsh plugin --profile webdemo add ./dsh-greeting-bundle` 成功，`--dump-config` 出现 `dsh-greeting-bundle` 层与 `greeting` 行；Web Plugins 页显示 v0.1.0、组件 Running；模型调用 `greet` 返回 `Hello, Ada!`；通过 `--patch` 覆盖后返回 `Hi there, Ada!`；非法 `greeting` 配置导致加载失败；`remove` 后层与工具均消失。未验证 npm 发布、tarball、Git 安装、其他 DSH 版本与平台 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环脚本化受控测试模型：不执行推理，只按脚本发出 `greet` 调用；界面中的 assistant 文字是脚本内容，`Usage 0 tok` 不是真实消耗。插件安装、配置校验和工具执行由 DSH 实际处理。手动配置 `greeting` 后 `greet` 的真实返回值由插件代码计算。

## 核心内容

### 组合包不是 profile

组合包是附带一个配置层的 npm 包，manifest 在 `dsh.bundle` 下声明 patch；profile 是 `$DSH_HOME/profiles/<name>` 下的启动组合，manifest 在 `dsh.profile` 下声明按顺序加载的组合包。示例的包清单同时给出 `main`、`files`、`type: module`、`dsh.bundle.patch` 与 `engines.dsh`。`files` 把入口、测试、源码、patch 和 README 列入包内清单。

由于 patch 按包名引用入口，模块解析必须能找到已安装的代码。示例的 `cordis.patch.yml` 只插入一行 `id: greeting`、`name: dsh-greeting-bundle`；`index.js` 导出 `name`、`inject: ['tools']`、`Config` 与 `apply`。`engines.dsh` 声明 `>=0.4.0-rc.1 <0.5.0`；安装和 profile 启动会检查当前 DSH 是否满足范围。本次没有使用任何版本豁免。

### 配置要有 schema，工具要有参数与输出约束

`Config` 用 Schemastery 定义 `greeting`，默认值为 `Hello`；`apply(ctx, config)` 收到已校验的配置后调用 `ctx.tools.register(defineTool(...))`。工具名为 `greet`，`parameters` 声明必填字符串 `name`，`output.schema` 是字符串，`render` 把返回值转换为一段文本。真正的格式化逻辑放在 `src/greeting.js`，因此可以不依赖 DSH 直接运行 `node --test`。

配置错误应当响亮：把 `greeting` 覆盖成数字 `123` 后启动，隔离 Host 的日志报告 `greeting (dsh-greeting-bundle): ValidationError: invalid config`，并指出 `$.greeting expected string but got 123`。这比在工具执行时抛错更早、更容易定位。

示例目录不带 `node_modules`，所以 `@deepseek-ai/cordis`、`@deepseek-ai/dsh-tools` 与 `@deepseek-ai/schemastery` 都声明为 `peerDependencies`，并在 `devDependencies` 中保留同一范围；在本次已安装 DSH 的运行时里，这些模块可从宿主解析。若换到不提供相应 peer 的环境，需要按官方依赖建议调整清单并在包内安装依赖。官方打包文档还指出，需要独立版本的第三方依赖与无状态 DSH 工具包应放在 `dependencies`；本章把这三个宿主模块一起列为 peer，是本次链接安装环境下可用的布局，不是通用推荐。

### 安装、验证与移除是同一套流程

`dsh plugin --profile webdemo add ./dsh-greeting-bundle` 把本地目录链接进 profile 的依赖，并把包名追加到 `dsh.profile.bundles`。`dsh --profile webdemo --dump-config` 只验证配置层能被组合：本次输出包含 `# == dsh-greeting-bundle`、`- id: greeting`、`name: dsh-greeting-bundle`；它不等同于运行时已经成功加载。真正的加载证据是启动后的 Plugins 页面显示组件 Running，以及模型请求的工具列表中出现了 `greet`、调用返回了预期字符串。

覆盖配置使用启动时的 `--patch`，而不是修改包源码。删除使用 `dsh plugin --profile webdemo remove dsh-greeting-bundle`，它会移除依赖和对应层；之后再次 `--dump-config` 不再包含该层，在同一个隔离会话里请求 `greet` 时工具列表也没有该工具。发布到 npm、打 tarball 与清理缓存不在本次验证范围。

## 操作步骤

以下命令从本章目录（`chapters/04-projects/06-plugin-package/`）开始执行。

### 前置条件

- 已完成 DSH-302，理解 profile、patch 与隔离 `DSH_HOME`。
- 准备 Node.js、pnpm 与 DSH CLI；本机操作只针对隔离 profile，不修改真实 `~/.dsh`。

### 1. 检查包并运行单元测试

```bash
(cd examples/dsh-greeting-bundle && node --test)
```

实际结果：5 项测试全部通过，覆盖默认 `Hello, Ada!`、自定义 `Hi there, Ada!`、首尾空白、空姓名与空问候语。

### 2. 从 Web 模板创建隔离 profile 并安装

```bash
cd examples
export DSH_HOME=/absolute/path/to/isolated-dsh-home
dsh --profile webdemo --from-default-profile web --dump-default-config >/dev/null
dsh plugin --profile webdemo add ./dsh-greeting-bundle
dsh --profile webdemo --dump-config | grep -n -A2 "== dsh-greeting-bundle"
```

实际安装输出包含 `dsh-greeting-bundle link:`. 也就是本地目录被链接，而非从注册表下载；`--dump-config` 的输出确认 bundle 层已进入组合。此时 profile 的 `package.json` 同时记录依赖和 `dsh.profile.bundles` 中的本包。`--from-default-profile` 会替换同名 profile，只应对隔离的临时名称执行。

### 3. 启动隔离 Web 并调用工具

用隔离 `DSH_HOME` 启动 `webdemo` profile（模型侧可使用已配置的 provider；本次使用受控测试模型）。打开 Plugins 页面，可在 Installed 中看到 `dsh-greeting-bundle`，详情显示版本 0.1.0 与 Running 的 `greeting` 组件。新建会话并发送：

```text
Use the greet tool to greet Ada.
```

模型实际发出 `greet` 调用，参数为 `{"name":"Ada"}`，工具详情中的 Result 为 `Hello, Ada!`；界面最终回复报告该结果。这同时验证了默认配置、工具注册、参数 schema 与输出渲染。

### 4. 覆盖配置和验证错误

保存如下 patch，并在启动命令中以 `--patch` 追加：

```yaml
- id: greeting
  config:
    greeting: Hi there
```

再次发送同一提示，工具结果为 `Hi there, Ada!`。把 `greeting` 改成 `123` 则该插件行激活失败：启动日志出现 `dsh: warning: 1 entry did not activate` 与 `ValidationError: invalid config: $.greeting expected string but got 123`，Host 仍会启动并打印 Web URL，但问候工具不可用。修正 patch 或移除它即可恢复。注意 patch 替换目标行的整个 `config`，所以覆盖时要把该行需要的配置键写全。

### 5. 移除并核对

```bash
dsh plugin --profile webdemo remove dsh-greeting-bundle
dsh --profile webdemo --dump-config | grep -c "dsh-greeting-bundle"
```

实际返回 0，profile 的 bundles 恢复为 `@deepseek-ai/dsh-base` 与 `@deepseek-ai/dsh-web-app`。重启后发送同一提示，模型请求的工具列表已不含 `greet`，脚本化模型明确报告“当前请求的工具列表中没有 greet”。

### 常见失败与清理

链接安装最常遇到的是模块无法解析：如果日志报 `Cannot find package '@deepseek-ai/schemastery' imported from ...`，说明链接的 checkout 没有自己的依赖，而宿主也没有按当前清单解析该模块。按官方依赖说明调整清单、在包目录安装依赖或分发构建产物；不要靠把整个仓库复制进 profile 解决。第二个常见错误是 `add` 的路径指向不存在的目录：安装日志会显示带 `dsh-greeting-bundle/dsh-greeting-bundle` 的错误链接，随后启动报“cannot resolve profile bundle”；用 `dsh plugin --profile webdemo remove dsh-greeting-bundle` 清掉后重新指向包含 `package.json` 的目录。测试结束删除包，不发布、不推送。

## 技术原理

按官方文档，profile 的生效配置从空根开始叠加：各 bundle 的 patch、profile 自己的 `cordis.patch.yml`、home 级 patch，最后是 `--patch`。后应用的层按行胜出，并替换该行整个 `config`；这解释了为什么 `greeting` 的覆盖能改变工具输出，也解释了为什么覆盖必须写全键。插件注册属于 effect，配置变化会卸载旧实例并加载新实例。

安装由 `dsh plugin` 转发给 pnpm，并在满足 `dsh.bundle` 声明时把包追加到 `dsh.profile.bundles`；版本检查使用 `engines.dsh`，缺失时回退检查 `@deepseek-ai/dsh*` peer 范围。`defineTool` 把参数和输出 schema 交给工具注册表，模型请求里看到的工具定义与 Trajectory 里显示的 Schema 都来自这里。删除包会同时失去它的工具，因为工具注册随插件生命周期存在。

## 技术图表

![已安装的问候组合包](images/01-plugin-installed.png)

*图 1：隔离 profile 的 Plugins 页面。Installed 下有 `dsh-greeting-bundle`，详情显示 v0.1.0；Components 共 1 项，`greeting` 组件状态为 Running。*

![工具调用结果](images/02-greet-tool-result.png)

*图 2：会话中询问 `Use the greet tool to greet Ada.` 后的完成状态与最终回复；回复报告 `greet` 工具真实返回 `Hello, Ada!`，界面显示 Usage 0 tok。助手文字来自受控测试模型脚本。*

![问候工具详情](images/03-greet-tool-detail.png)

*图 3：Trajectory 的 TOOL 详情。Payload 为 `name:"Ada"`，Result 为 `Hello, Ada!`，Schema 为 `greet` 及必填字符串参数 `name`。*

## 实际案例

在隔离 `webdemo` profile 中，本地包经 pnpm 链接安装；`--dump-config` 看到层，Plugins 页面看到 Running 组件，模型请求看到 `greet` 工具。默认配置返回 `Hello, Ada!`；用 `--patch` 覆盖后返回 `Hi there, Ada!`；非法配置在加载时报错；移除后层消失且工具不再出现在请求里。整个过程没有发布到 npm、没有创建远程仓库，也没有改动真实 DSH profile。

能证明的是：这个最小包在验证的 DSH 版本上可以从本地安装、加载、调用、覆盖配置并同步移除。不能证明的是：跨版本兼容、Windows 或 Linux 行为、注册表或 Git 安装、tarball 分发、更复杂的 UI 资源与本地化。发布前仍应做独立验收，并把验证过的版本写入包说明。

## 本章小结

- 组合包由清单、配置层和模块入口组成；`engines.dsh` 表达兼容范围，profile 才负责决定加载哪些包。
- 工具用 `defineTool` 声明参数与输出；配置用 Schemastery 校验，非法值应在加载时失败。
- `add`、`--dump-config`、Plugins 页面与真实工具调用是不同层次的证据，不能只看其中一项。
- 移除包会移除层与工具；本地链接安装要关注依赖解析，不要把测试或远程发布当成安装验证。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`，访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 打包与安装：[docs/user/develop/basic/publish.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/publish.zh.md)。
3. 工具与配置：[docs/user/develop/basic/tool.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/tool.zh.md)、[docs/user/develop/basic/config.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/config.zh.md)。
4. 插件管理与 Web 页面：[packages/boot/plugin-manager/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/boot/plugin-manager/README.zh.md)、[packages/client/ui-plugin-manager/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-plugin-manager/README.zh.md)。
5. 本文公开证据：[dsh406-plugin-package.txt](../../../evidence/dsh406-plugin-package.txt)。
6. 本文示例：[dsh-greeting-bundle](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/06-plugin-package/examples/dsh-greeting-bundle/README.md)。

## 章节导航

[← 上一篇](../05-scheduled-project-audit/) ｜ [返回目录](../../../) ｜ [下一篇 →](../07-python-sdk-pipeline/)
