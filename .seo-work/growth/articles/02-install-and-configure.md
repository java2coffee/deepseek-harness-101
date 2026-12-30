# DeepSeek Harness 安装与配置教程

> 项目：DeepSeek Harness 101（非官方社区教程）  
> 仓库：https://github.com/java2coffee/deepseek-harness-101  
> 状态：草稿，未发布  
> 说明：文中的具体命令和界面来自项目章节的验证记录，多章使用 DSH 0.4.0-rc.1；请结合当前版本与官方文档核对。

安装 DeepSeek Harness（DSH）时，最容易混淆的是三件事：Web 服务是否启动、模型凭据是否配置、当前会话是否选中了可用模型。把这三件事分开检查，排错会快很多。

## 一、准备什么

你需要：

- 能打开终端并查看当前目录、Node.js 和 npm 版本；
- 可用的 Node.js 与 npm/npx；
- 可访问 npm registry 的网络；
- 如果要真正发送任务，还需要有效的模型凭据，或一个可调用的模型端点。

不需要先克隆官方源码，也不需要执行完整的源码构建。项目在 DSH 0.4.0-rc.1 的验证环境中使用 Node.js v26.14.0、npm/npx 11.21.3；该版本 CLI 包声明的 Node.js 范围是 `^24.22.3 || >=26.13.1`。版本会变化，安装前应以你实际拿到的 CLI 包和官方文档为准。

## 二、启动 Web UI

官方给出的最小启动路径是：

```bash
npx @deepseek-ai/dsh web
```

项目为了复现实验，使用了固定版本并关闭自动打开浏览器的命令：

```bash
npx --yes @deepseek-ai/dsh@0.4.0-rc.1 web --no-open --port 0
```

这里的几个参数作用不同：

- `--no-open`：只关闭自动打开浏览器，服务仍会运行；
- `--port 0`：让操作系统选择空闲端口；
- 固定版本：方便对照教程验证环境，不代表你只能使用这个版本。

启动成功后，终端会打印类似下面的地址：

```text
dsh web: http://127.0.0.1:<端口>/?token=<进程 token>
```

**不要把这个地址当作普通链接转发。** 它携带本次进程的启动凭据，并且默认只在本机回环地址提供服务。项目在 DSH-102 中实际验证了：浏览器用 token 换取签名 cookie 后，地址栏会变成不带 token 的根地址，这是正常的认证流程。

## 三、第一次进入界面

在隔离环境中，第一次进入通常会看到：

- `Preview Notice` 提示；
- 点击继续后出现 `Get started`，提供登录或添加 API Key 的入口；
- 关闭引导后，看到 `Default workspace`、空白 `New Session` 和输入区；
- 在没有模型凭据时，输入区可以编辑，但发送按钮可能不可用。

这只是“Web 服务和本地工作区已启动”，还没有证明模型可用。

如果已经有历史工作区、Profile 或会话，首次界面可能不同。项目章节记录的是空安装条件下的观察，不应把它推广为所有已有数据安装的固定行为。

## 四、配置模型与凭据

打开 **Settings → Models**。配置时至少要区分三层：

1. **模型路由**：端点、协议和模型；
2. **凭据**：谁有权向这个端点发起请求；
3. **模型选择**：当前会话或新会话默认使用哪个模型。

DeepSeek API 卡片提供只写密钥输入。保存后页面只显示脱敏圆点，完整密钥不会从页面读回。环境变量可以作为后备；项目章节记录的解析顺序是：凭据存储 → 启动环境 → 项目 `.env` → `$DSH_HOME/.env`。已经保存的值优先于环境变量；如果想让启动环境中的变量生效，需要先在界面中清除已保存值，再重新启动或确认环境生效。

密钥不要写进仓库、Issue、聊天记录或录屏。需要真实会话时，也建议先在隔离的 `DSH_HOME` 或测试 profile 中完成验证。

如果要接入第三方提供商或自定义模型 API，项目 DSH-104 还给出了协议选择、模型发现、手动录入模型、模型选择器与辅助模型的说明。注意：

- “凭据已保存”“模型列表已加载”“模型已经出现在选择器中”都不等于推理请求一定成功；
- 状态圆点、环境变量检测和模型探测不能证明密钥有效或额度充足；
- 真正发起请求时，仍可能遇到 `MISSING_CREDENTIAL`、`INVALID_CREDENTIAL`、`UNKNOWN_MODEL`、401 或协议差异。

## 五、选择模型并验证

关闭 Settings 后，点击输入区的模型按钮：

- 没有当前模型时，菜单会直接列出可选提供商和模型；
- 已有当前模型时，通常需要先进入 **Model**，再选择模型；
- 选中的模型会作为新会话默认值；已经发送过请求的会话保留日志中记录的模型。

如果想确认是否真的可用，应继续创建一条最小任务并观察工具调用或实际响应；不要仅凭模型名称或绿色状态判断。

## 六、如何停止与清理

- 在启动 DSH 的终端按 `Ctrl+C` 停止服务；
- 关闭浏览器标签页不会停止终端中的服务进程；
- 做安装验证时，优先使用临时 `DSH_HOME`、`DSH_AGENTS_HOME` 和一次性工作区；
- 不要通过删除真实工作区或现有 profile 来“清理实验”。

## 七、常见问题

| 现象 | 优先检查 |
| --- | --- |
| 端口启动失败 | 换空闲端口或使用 `--port 0`；检查是否有旧 DSH 进程占用 |
| 页面打开但没有模型 | 先确认模型凭据和当前模型；Web 服务可用不代表模型已配置 |
| 保存密钥后仍然失败 | 核对凭据引用、协议、端点和模型 ID；观察实际错误码 |
| 想使用环境变量但似乎不生效 | 检查是否已有更高优先级的存储值 |
| 关闭浏览器后服务仍在 | 这是正常行为；回终端停止进程 |

## 八、继续阅读

- [DSH-102 安装与首次启动：桌面版、npm 与 Python SDK](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/02-install-and-launch/)
- [DSH-103 DeepSeek Harness 桌面版使用：界面、首次配置与实战任务](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/03-dsh-desktop-usage/)
- [DSH-104 配置模型与凭据：DeepSeek、第三方提供商和自定义端点](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/04-configure-models/)
- [DSH-105 工作区、会话与模式](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/05-workspace-and-modes/)
- [项目首页](https://github.com/java2coffee/deepseek-harness-101)

下一篇建议读：《DeepSeek Harness Skills 使用指南》。
