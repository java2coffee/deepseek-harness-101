# DSH-103 示例：本地模型发现测试网关

这些文件用于在隔离环境中复现 DSH-103 的自定义模型 API 配置。它们**不是**真实的模型服务，也不包含任何 API 密钥。

## 文件

- `local-test-gateway.py`：只监听回环地址的 Python 标准库 HTTP 测试桩，只实现 `GET /v1/models`，返回两个模型 ID：`local-test-model` 和 `local-test-vision`。它不实现聊天或推理接口。
- `custom-provider.patch.yml`：与 Models 页面保存的自定义提供商结构对应的配置参考，使用 `apiKeyEnv` 引用，不包含密钥。`api`、`baseURL`、`apiKeyEnv` 和模型列表均可按实际网关修改。

## 用 Models 页面试验

1. 在一个终端启动测试网关：

   ```sh
   python3 examples/local-test-gateway.py
   ```

   保持该进程运行；它默认绑定 `127.0.0.1:8765`，终端不会打印请求头或密钥。

2. 在另一个终端启动 DSH Web UI（建议使用全新的 `DSH_HOME`/`DSH_AGENTS_HOME`）。然后打开 **Settings → Models → Add model provider → Custom model API**。
3. 填入下表，并点击 **Fetch available models**：

   | 字段 | 测试值 |
   | --- | --- |
   | Provider ID | `local-test-gateway` |
   | Display name | `Local Test Gateway` |
   | API protocol | `OpenAI Chat Completions` |
   | Base URL | `http://127.0.0.1:8765/v1` |
   | API key | 任意本地占位字符串，例如 `test-placeholder` |

4. 在选择框中保留 `local-test-model`（也可以保留两个候选），点击 **Update list**，再点击 **Create provider**。
5. 关闭 Settings，点击输入区的模型按钮（未选择时显示 **Select model**，已选择时显示当前模型名）：没有当前模型时菜单直接列出提供商和模型；已有当前模型时先通过 **Model** 行进入。应能看到 `Local Test Gateway` 下的 `local-test-model`。选中它只验证了自定义配置和模型选择；测试网关没有聊天接口，不代表完成了真实模型推理。

这个占位 API key 只在本地测试网关使用，不是 DeepSeek 或其他真实提供商的密钥。点击 **Fetch available models** 时，DSH 会向测试网关的 `/v1/models` 发送 `Authorization: Bearer <测试占位值>`；测试网关只记录是否收到该请求头，不记录值。

## 配置文件参考

`custom-provider.patch.yml` 展示了同一提供商的非交互配置形状。若要在隔离 profile 中直接以它启动，可运行：

```sh
DSH_HOME="$PWD/.tmp/dsh103-example-home" \
DSH_AGENTS_HOME="$PWD/.tmp/dsh103-example-agents" \
DSH_TELEMETRY_DISABLED=1 \
LOCAL_TEST_GATEWAY_API_KEY=test-placeholder \
npx --yes @deepseek-ai/dsh@0.4.0-rc.1 --profile web \
  --patch examples/custom-provider.patch.yml --no-open --port 0
```

这里的 `LOCAL_TEST_GATEWAY_API_KEY` 是测试占位值，会随启动环境进入隔离实例。不要把它或真实密钥复制到仓库的 `.env`、示例文件或提交中。该 patch 会替换 `llm-pi-ai` 条目的整份配置；已有其他 pi-ai 提供商的 profile 应改用 Models 页面，或在应用前合并路由，避免覆盖现有配置。

示例 patch 把模型的 `name` 写成 `Local Test Model`；模型选择器显示这个名称，实际请求仍使用模型 ID `local-test-model`。通过 Models 页面从测试网关发现模型时，未改显示名的行会直接用 ID 显示。

停止时，在两个终端分别按 `Ctrl+C`。验证结束后，`.tmp/dsh103-example-*` 是隔离运行目录，不进入公开版本；真实凭据仍应由读者自己的提供方管理。
