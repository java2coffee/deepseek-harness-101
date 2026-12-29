---
layout: tutorial
title: "DSH-103 · 配置模型与凭据：DeepSeek、第三方提供商和自定义端点"
description: "DeepSeek Harness 101 教程：配置模型与凭据：DeepSeek、第三方提供商和自定义端点"
---

# DSH-103 · 配置模型与凭据：DeepSeek、第三方提供商和自定义端点

> **文章状态：READY**  
> 任务编号：`DSH-103`｜所属模块：模块一 DSH 快速入门｜最后更新：2026-12-28  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

DSH-102 让 Web UI 能在本机运行；但页面出现模型名称，并不等于该模型可以通过当前凭据调用。DSH 把**模型路由设置**、**实际密钥**和**会话选择的模型**分开保存。本文用隔离环境和只读测试网关走通 DeepSeek API、第三方内置提供商与自定义模型 API 的配置，并说明哪些信号只表示“配置已完成”，哪些还不足以证明模型可用。

## 学习目标

读完本章，你应当能够：

- 在 **Settings → Models** 中配置 DeepSeek API 密钥，分清只写遮罩、凭据存储与 `apiKeyEnv` 引用，并知道如何改用环境变量。
- 区分第三方内置提供商与“自定义模型 API”，按网关能力选择 OpenAI Chat Completions、OpenAI Responses、Anthropic Messages 或 Gemini API。
- 添加自定义提供商、探测模型或手动录入，并在模型选择器中确认新会话默认模型及其作用范围。
- 识别“凭据已配置”“模型列表已加载”和“推理请求成功”之间的差别，不把测试占位值、绿色状态或可见模型写成真实可用性结论。

## 环境及版本说明

| 项目 | 本次记录 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；npm `11.21.3`；Google Chrome `159.0.8154.113`（Playwright `1.55.0`）；DSH Web UI 为英文界面 |
| 验证状态 | **部分验证**：在全新隔离 `DSH_HOME` 中实测 DeepSeek API 卡片的只写保存与脱敏、环境变量检测、自定义提供商表单、模型列表读取、配置文件引用和模型选择器；使用非真实的测试占位密钥与本地 `/v1/models` 测试网关。未验证有效 DeepSeek 或第三方密钥、真实模型推理、401/额度错误、推理等级、辅助模型和另外三种协议的网关 |
| 最后验证日期 | 2026-12-28 |

本次没有使用读者的现有 profile，也没有继承宿主机中的提供商 API 密钥。测试占位值只存在临时 `DSH_HOME`，不能用于真实模型调用。

## 核心内容

### 模型路由、凭据与模型选择是三层

**模型路由**定义端点、协议和模型；**凭据**提供请求身份；**模型选择**决定新会话默认使用哪个模型及推理等级。路由设置写入 `$DSH_HOME/profiles/<profile>/cordis.patch.yml` 时出现的是 `apiKeyEnv` 引用，而不是密钥值。密钥本身进入 `$DSH_HOME/.credentials.yaml`；DeepSeek API 的默认引用是 `DEEPSEEK_API_KEY`，自定义提供商在 profile 没有显式引用时按路由键派生 `<ROUTE>_API_KEY`。编辑器只持有脱敏描述符，完整密钥留在 Host，页面无法读回。

POSIX 凭据文件仅所属用户可读（本次实测为 `0600`）；但 Agent 工具进程通常以同一操作系统用户运行，文件权限挡不住它。不要把密钥交给 Agent、写进提示词或放进仓库。

### 环境变量是有优先级的后备

DeepSeek API 卡片在没有已保存密钥时提示使用 `DEEPSEEK_API_KEY`。凭据解析顺序是：凭据存储 → DSH 启动环境 → 项目 `.env` → `$DSH_HOME/.env`。**已保存的值优先级最高**；要改用导出的环境变量，先用 **Clear API key** 清除存储值并保存。启动环境是启动时的快照。

本次另起隔离实例，仅在启动环境设置非真实的 `DEEPSEEK_API_KEY` 占位值；展开卡片后显示 `Env var detected. (DEEPSEEK_API_KEY)`。这只说明找到了环境凭据。

### DeepSeek API 与内置第三方提供商

DeepSeek API 使用官方 Messages 路由。端点与模型目录保持默认时，列表跟随 DeepSeek API 发布：首次需要模型时加载，约每十分钟刷新，失败时保留旧列表或退回内置目录。编辑模型列表后停止跟随，**Restore defaults** 可恢复。DeepSeek 账号登录与 API Key 是两条独立路由，不互相回退。

第三方内置提供商通过 **Add model provider → Third-party model provider** 添加。这里选的是内置目录中的提供商 ID，例如 `anthropic`、`openai`、Kimi 对应的 `moonshotai`、GLM 对应的 `zai`。目录提供端点、协议和模型，用户主要填写其 API 密钥，或使用目录显示的变量作环境后备。

### 自定义模型 API：字段与协议

中转站、公司网关、自建服务器或目录外的提供商使用 **Custom model API**，需要唯一的 Provider ID、显示名称、基础 URL、协议、凭据和至少一个模型。Provider ID 是请求、会话、默认模型和凭据引用的永久标识，不能改名；需要换 ID 时新增后删除旧提供方。URL 必须是可解析的 HTTP 或 HTTPS 地址，允许 `localhost`、字面 IPv4/IPv6 和自定义端口。

| 界面中的协议 | 保存的值 | 适用情况 |
| --- | --- | --- |
| OpenAI Chat Completions | `openai-completions` | 兼容 Chat Completions 的网关或自托管服务 |
| OpenAI Responses | `openai-responses` | 使用 Responses 请求形状的 OpenAI 兼容端点 |
| Anthropic Messages | `anthropic-messages` | 兼容 Anthropic Messages 的端点 |
| Gemini API | `google-generative-ai` | Gemini API 兼容端点；基础 URL 含 API 版本 |

一个提供商只绑定一种协议；同一网关提供两种协议时应创建两个提供商。模型行可编辑 ID、显示名称、上下文窗口、最大输出 token 数、输入类型（文本/图片）和推理等级声明；未填容量继承提供商的回退值，手动录入的推理模型在声明等级前不显示等级菜单。容量和图片能力只应填写端点真正支持的值。

### 获取模型列表不是验证可用性

**Fetch available models** 是便利功能。对 OpenAI 的两种协议，DSH 用表单当前的端点、协议和密钥请求 `GET {baseURL}/models`；Anthropic Messages 和 Gemini API 使用各自的原生列表请求。它接受标准 `data` 数组或带元数据的 `models` 对象；若端点不按这些格式回答，探测会失败或为空，**此时手动填写模型 ID 的效果相同**。内置提供商由已安装目录作答，即使其地址指向网关，也不会通过该地址发现模型。

绿色圆点、环境变量检测和模型探测都不验证密钥、额度或推理能力。真正请求仍可能因 `MISSING_CREDENTIAL`、`INVALID_CREDENTIAL`、`UNKNOWN_MODEL`、401 或网关协议差异失败；模型出现在选择器中不等于密钥已通过认证。

### 选择模型、默认值与辅助模型

已配置的提供商会出现在模型选择器。选中模型会设为**新会话的默认值**；已发送过请求的会话保留日志中记录的模型。若保存的默认值指向已删除的提供商，输入区会显示 **Select model**，选择前阻止输入。推理等级取决于模型能力，不支持的等级会在请求前失败。

Models 页底部的 **Auxiliary models** 影响会话标题、时间线报告和翻译等任务；自动审查默认使用主模型，只有任务显式指定时才改用辅助模型。辅助模型可选用另一个提供商，因而可能产生额外费用并把内容发往不同提供方；默认 `automatic` 按规则优先选择可用的 DeepSeek Flash。对数据去向有要求时，应同时检查辅助模型设置。

## 操作步骤

### 前置条件

- 已完成 DSH-102，能打开本机 Web UI。若已有真实配置，建议另建隔离的 `DSH_HOME`。
- 为真实提供商准备 API 密钥或受控端点；不要在共享终端、Issue、仓库 `.env` 或示例中使用真实生产密钥。本地复现可用[测试网关](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/01-quick-start/03-configure-models/examples/local-test-gateway.py)，它只提供模型列表，不具备推理能力。

### 1. 保存 DeepSeek API 密钥或使用环境变量

打开 **Settings → Models**。没有已保存凭据、也没有检测到环境变量时，DeepSeek API 卡片的 API key 字段下方会显示黄色提示。输入 API 密钥并点 **Apply**；重新点 **Edit** 后，字段变为只读的脱敏圆点，后面有 **Replace API key** 和 **Clear API key**。完整值不能从页面读回。

使用环境变量时，在启动 DSH 前由密码管理器或 CI 注入 `DEEPSEEK_API_KEY`；若已在 UI 保存覆盖值，先清除并保存，再按需要重新启动实例。不要把真实值写进项目 `.env` 或仓库文件。

### 2. 添加第三方内置提供商

点击 **Add model provider**，保留 **Third-party model provider** 页签，选择内置提供商 ID，填入其 API 密钥并点 **Apply**。端点、协议和默认模型来自随 DSH 安装的目录；密钥留空时，页面会检查该提供商列出的环境后备变量。

### 3. 用本地测试网关添加自定义提供商

本文的可复现实验使用[示例目录](https://github.com/java2coffee/deepseek-harness-101/tree/main/chapters/01-quick-start/03-configure-models/examples)中的测试网关。先在一个隔离终端运行：

```sh
python3 examples/local-test-gateway.py
```

它在 `127.0.0.1:8765` 上只提供 `GET /v1/models`；终端的日志只记录是否收到 `Authorization: Bearer` 请求头，不打印值。然后在另一个终端启动 DSH Web UI，进入 **Settings → Models → Add model provider → Custom model API**：

| 字段 | 本地实验填写 |
| --- | --- |
| Provider ID | `local-test-gateway` |
| Display name | `Local Test Gateway` |
| API protocol | `OpenAI Chat Completions` |
| Base URL | `http://127.0.0.1:8765/v1` |
| API key | 任意本地占位字符串，例如 `test-placeholder` |

点击 **Fetch available models**，选择框会列出测试网关返回的模型。保留 `local-test-model`，点 **Update list**，再点 **Create provider**。真实网关须按实际协议填写；协议选错时，即使地址与密钥正确也可能无法解析请求。

示例目录还提供[自定义提供商配置片段](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/01-quick-start/03-configure-models/examples/custom-provider.patch.yml)和[运行说明](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/01-quick-start/03-configure-models/examples/README.md)。该片段只用于隔离 profile：`llm-pi-ai` 的配置覆盖会替换整份条目配置，不应直接覆盖已有多个提供商的 profile。

### 4. 选择模型并核对默认值

关闭 Settings，点击输入区的模型按钮：未选择模型时显示 **Select model**，已选择时显示当前模型名。没有当前模型时，菜单直接显示提供商和模型；已有当前模型时先出现 **Model**、**Effort** 与 **Agent teamwork**，点 **Model** 才进入列表。**Local Test Gateway** 下应出现 `local-test-model`；选中后输入区显示当前模型，并将其设为新会话默认值。旧会话是否跟随取决于其日志是否已记录模型；这一步不会发送请求。

### 常见失败与清理

| 现象 | 依据与处理 |
| --- | --- |
| 请求报 `MISSING_CREDENTIAL` 或 `INVALID_CREDENTIAL` | 凭据引用为空或格式不能被 HTTP 请求头携带。检查存储值与所选环境变量；如果是自定义提供商，同时检查其 `apiKeyEnv` 引用。 |
| 获取可用模型返回 401 | 模型列表请求也会带认证。核对密钥、提供商和协议；401 只说明该次列表请求失败。 |
| 探测返回“没有 `data` 数组或 `models` 对象” | 端点没有按可解析格式返回列表。直接手动填写模型 ID，不必因此怀疑整个配置。 |
| 只有部分模型缺失 | 内置目录可能没有该模型，或模型由动态列表提供。确认模型确已配置；目录没有且该提供商跨多种协议时，改用自定义模型 API。 |
| 密钥和地址看似正确，网关却拒绝请求 | 协议与请求形状可能不匹配。先核对实际协议；兼容参数可在 profile 的 `cordis.patch.yml` 中调整，但不能靠猜测推理等级或图片能力绕过。 |
| 需要清理测试数据 | 在 Models 中删除测试提供商；对 DeepSeek API 使用 **Clear API key** 并保存，让环境后备重新生效。最后停止本地测试网关和 DSH 进程。不要通过删除真实工作区或现有 profile 来“清理”。 |

## 技术图表

![DSH 模型配置的凭据与请求路径：Web UI 配置提供方，密钥写入凭据存储，Host 凭据解析按引用取值并交给 LLM 适配器，适配器向模型提供方发出请求](imges/model-credentials-boundary.svg)

*图 1：DSH 0.4.0-rc.1 的模型路由、凭据与请求路径。设置与凭据分开保存；环境变量与 `.env` 是按优先级解析的后备。图示不包含模型列表缓存、辅助模型与公网部署。图表源：[JSON](imges/archify/model-credentials-boundary.json)｜[Archify HTML 源（本地打开可交互）](imges/archify/model-credentials-boundary.html)。*

图中两条主线是配置与凭据：Web UI 写模型路由，密钥进凭据存储；Host 每次操作解析引用，适配器再向提供方发请求。“后备凭据”虚线不代表环境变量总生效，存储值优先。文件权限与绿色状态的含义见上文。

## 实际案例

本案例只验证**配置与选择流程**。验证机以 `0.4.0-rc.1` 在全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、工作目录与临时 Documents 中启动 Web UI；测试进程不继承宿主机提供商密钥，只输入明确非真实的 `test-placeholder`。截图中的绿色状态来自该占位值，不代表有效 API Key。

![DeepSeek API 卡片保存测试占位值后的界面：API key 为只读遮罩，左上提供方名称带绿色圆点](imges/model-settings.png)

*图 2：保存非真实占位值后重新打开 DeepSeek API 卡片。界面显示只写遮罩和绿色状态；这不验证密钥或连接。1440×1100 真实截图，采集记录见 [dsh103-model-settings.txt](../../../evidence/dsh103-model-settings.txt)。*

保存后界面提示 `Saved DeepSeek API (deepseek-official)`；重新打开卡片，API key 显示 16 个圆点，环境警告消失。profile patch 不含占位字符串；`.credentials.yaml` 权限为 `0600`，在 `refs` 下保存 `DEEPSEEK_API_KEY`。这说明存储位置与只写显示，不表示 DeepSeek 接受了该占位值。

随后启动示例测试网关，添加自定义提供商：Provider ID 为 `local-test-gateway`，显示名为 `Local Test Gateway`，协议保留 OpenAI Chat Completions，Base URL 指向回环测试端点。**Fetch available models** 列出 `local-test-model` 与 `local-test-vision`；只保留前者并 **Update list**。

![自定义模型 API 表单：Provider ID、显示名称、协议、Base URL、只写密钥与发现的模型](imges/custom-provider-form.png)

*图 3：本地测试网关驱动的自定义模型 API 表单。API key 显示为密码圆点，Base URL 只指向回环测试服务。1440×1100 真实截图，来源同图 2。*

点击 **Create provider** 后，Models 页出现带 **Custom** 标记的 `Local Test Gateway`。profile patch 包含 `displayName`、`apiKeyEnv: LOCAL_TEST_GATEWAY_API_KEY`、`api: openai-completions`、`baseURL` 和 `models`，**不含**占位密钥；占位值只进入隔离 `.credentials.yaml`，由 `LOCAL_TEST_GATEWAY_API_KEY` 引用。该引用名由路由名派生，不是用户手填；要让启动环境中的同名变量生效，需先没有存储值或先清除它。

关闭 Settings 后，本次已有 DeepSeek 当前模型：点击输入区显示 `DeepSeek-V4.1-Flash` 的模型按钮，再打开 **Model**，菜单同时列出 DeepSeek API 与 **Local Test Gateway**。选择 `local-test-model` 后，输入区模型按钮从 `DeepSeek-V4.1-Flash` 切换为 `local-test-model`；测试没有点击发送。测试网关日志只见一次 `GET /v1/models`，认证头为 Bearer；没有聊天请求或模型推理。

![模型选择器：DeepSeek API 与 Local Test Gateway 分组，后者列出 local-test-model](imges/model-selector.png)

*图 4：创建自定义提供商后的模型选择器。DeepSeek API 分组中的模型来自本次占位密钥测试，不代表真实 DeepSeek 凭据可用；Local Test Gateway 下是本地测试网关返回并配置的模型。1440×1100 真实截图，来源同图 2。*

另一个隔离实例只设置非真实的 `DEEPSEEK_API_KEY` 环境变量，未在 UI 保存密钥；展开卡片后显示 `Env var detected. (DEEPSEEK_API_KEY)`。这验证了环境后备的检测，不验证实际账户。全部探针均未发送模型生成请求，也没有真实 DeepSeek 或第三方凭据的有效性结论。

脱敏记录见 [dsh103-model-settings.txt](../../../evidence/dsh103-model-settings.txt) 与 [dsh103-env-fallback.txt](../../../evidence/dsh103-env-fallback.txt)；可复现的本地测试网关与配置片段在[示例目录](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/01-quick-start/03-configure-models/examples/README.md)。

## 常见问题

### 为什么密钥显示绿色，模型选择器也有模型，但请求还是失败？

绿色圆点只表示发现了已配置的凭据，模型目录也只表示有可选条目。凭据可能过期、余额不足、被撤销，或网关不支持当前协议；应以 401、`INVALID_CREDENTIAL`、`UNKNOWN_MODEL` 或协议错误等实际诊断确定失败点，不要把 UI 状态当成成功调用。

### API Key 和环境变量同时存在时用哪一个？

已保存的存储值优先于启动环境，再依次是项目 `.env` 和 `$DSH_HOME/.env`。要使用环境变量，先在 DeepSeek API 卡片中清除已保存密钥并保存；启动后临时 `export` 对当前进程无效，因为启动环境是快照。

### DeepSeek 账号登录和 DeepSeek API 密钥是同一种配置吗？

不是。`deepseek-account` 使用账号服务保存的授权，`deepseek-official` 使用 `DEEPSEEK_API_KEY`；两条路由不互相回退。登出账号不删除 API Key，清除 API Key 也不影响账号授权。

## 本章小结

- 模型路由、凭据和模型选择是不同层：设置保存端点、协议、模型和 `apiKeyEnv` 引用，实际密钥进入凭据存储，选择器决定新会话默认模型。
- DeepSeek API 卡片使用只写密钥输入；环境变量是后备，存储值优先。Agent 与 Host 常以同一 OS 用户运行，文件权限不能当作对 Agent 的隔离。
- 自定义模型 API 需要 Provider ID、基础 URL、协议、凭据和模型；协议必须匹配实际网关，发现模型失败时可以手动录入。
- 绿色状态、环境变量检测和模型列表只表示配置事实，不验证密钥或推理；本次用测试占位值和本地网关验证了配置、存储与选择，没有执行真实模型任务。

## 参考资料

以下官方资料均固定到本次核验的 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-28。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。本机 `dsh --version` 与 npx 实际输出为 `0.4.0-rc.1`。
2. 模型使用指南：[docs/user/guide/providers.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/providers.zh.md) 的 DeepSeek、第三方提供商、自定义模型 API、探测模型、模型选择、辅助模型与排错。
3. DeepSeek 凭据与目录：[packages/llm/llm-deepseek-api-key/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/llm/llm-deepseek-api-key/README.zh.md)；[packages/llm/llm-deepseek/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/llm/llm-deepseek/README.zh.md)。
4. 多提供商与自定义路由：[packages/llm/llm-pi-ai/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/llm/llm-pi-ai/README.zh.md)，包含 `apiKeyEnv`、四种协议、路由校验、模型发现与失败码。
5. 凭据存储：[packages/credentials/credentials/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/credentials/credentials/README.zh.md)；[packages/credentials/credentials-local/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/credentials/credentials-local/README.zh.md)，后者说明优先级、`refs`、权限与同用户读取边界。
6. Models 设置界面：[packages/client/ui-settings-models/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-settings-models/README.zh.md)，说明只写预览、替换/清除密钥、表单校验、探测选择与首次运行弹窗；[packages/client/ui-model-selection/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-model-selection/README.zh.md) 说明模型按钮在不同状态下的菜单路径。
7. 凭据子系统说明：[docs/subsystems/credentials.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/credentials.zh.md) 与 [packages/util/home-paths/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/home-paths/README.zh.md)，说明引用 seam 与 `DSH_HOME`。
8. 本文实测与示例：[模型设置与探测记录](../../../evidence/dsh103-model-settings.txt)、[环境后备记录](../../../evidence/dsh103-env-fallback.txt)、[本地测试网关](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/01-quick-start/03-configure-models/examples/local-test-gateway.py)、[配置片段](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/01-quick-start/03-configure-models/examples/custom-provider.patch.yml)、[示例说明](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/01-quick-start/03-configure-models/examples/README.md)。

## 章节导航

[← 上一篇](../02-install-and-launch/) ｜ [返回目录](../../../) ｜ [下一篇 →](../04-workspace-and-modes/)
