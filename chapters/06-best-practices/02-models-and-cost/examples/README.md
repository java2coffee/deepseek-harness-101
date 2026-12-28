# DSH-602 示例：本地模型与辅助模型路由网关

本目录提供一个**不是模型**的本地回环网关，用来观察 DSH 把标题请求和正文请求发往哪个模型。它不执行推理、不访问外网、不包含真实凭据；非流式自检明确返回零 usage，最终示例的流式响应未携带 usage。

## 文件

- `local-test-gateway.py`：实现 `GET /v1/models` 与 `POST /v1/chat/completions`，提供 `primary-demo`、`aux-demo` 两个模型 ID。
- `verify-gateway.py`：启动临时端口并验证模型列表、标题路由、正文路由与非流式请求的零 usage，不需要 DSH。
- `provider.patch.yml`：隔离 provider 配置，`baseURL` 指向 `http://127.0.0.1:8808/v1`，凭据只引用环境变量 `CONTROLLED_TEST_MODEL_API_KEY`。
- `auxiliary.patch.yml`：把共享辅助模型固定到 `aux-demo`、等级 `low`，并让 `session-title` 任务跟随辅助模型。

## 自检

```sh
cd chapters/06-best-practices/02-models-and-cost/examples
python3 verify-gateway.py
```

实际输出：

```text
models: primary-demo,aux-demo
title route: aux-demo -> 辅助模型路由验证
main route: primary-demo -> 本地脚本化测试网关的固定回复（不执行推理）：请求 model=primary-demo。
usage: 0 tok (scripted fixture, not real consumption)
OK: scripted gateway routes and zero usage verified.
```

## 与 DSH 联调

先启动网关：

```sh
python3 local-test-gateway.py --port 8808 --log /tmp/dsh602-gateway.jsonl
```

再从隔离环境启动 DSH（`--patch` 使用绝对路径或当前目录中的文件；不要覆盖真实 profile 的 `llm-pi-ai` 配置）：

```sh
DSH_HOME=/tmp/dsh602-home DSH_AGENTS_HOME=/tmp/dsh602-agents HOME=/tmp/dsh602-home \
DSH_TELEMETRY_DISABLED=1 CONTROLLED_TEST_MODEL_API_KEY=test-placeholder \
dsh --profile web --patch provider.patch.yml --patch auxiliary.patch.yml --no-open --port 8802
```

打开 **Settings → Models**，应看到 `Controlled Test Gateway` 与辅助模型 `Controlled Auxiliary · Controlled Test Gateway`、`Low`。选择 `Controlled Primary` 发送一条普通消息后，`/tmp/dsh602-gateway.jsonl` 应记录：

```json
{"requested_model":"aux-demo","is_title_request":true,"reasoning_effort":"low","stream":true,"usage_reported":0}
{"requested_model":"primary-demo","is_title_request":false,"reasoning_effort":null,"stream":true,"usage_reported":0}
```

请求到达顺序可能交换，关键字段应一致。非流式自检返回显式零 usage；最终示例的流式响应未携带 usage，DSH 界面显示 `Usage 0 tok` 并不代表真实消耗。

## 数据与安全边界

- 网关只监听 `127.0.0.1`，不做身份认证；测试占位凭据仅用于 DSH 配置，不能用于真实提供商。
- 关闭 **Upload session log when using the official model API** 只停止额外日志上传，不会让标题或正文请求消失。
- 示例没有实现真实推理、automatic 候选解析、计费、会话持久化或生产级限流；仅用于路由与配置演练。
- 验证结束后停止 DSH 与网关，删除你创建的临时目录和 `/tmp/dsh602-gateway.jsonl`。
