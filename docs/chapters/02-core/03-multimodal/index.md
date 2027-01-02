---
layout: tutorial
title: "DSH-203 · 多模态：视觉理解模型、图片输入与多模态 API"
description: "DeepSeek Harness 101 教程：多模态：视觉理解模型、图片输入与多模态 API"
---

# DSH-203 · 多模态：视觉理解模型、图片输入与多模态 API

> **文章状态：READY**  
> 任务编号：`DSH-203`｜所属模块：模块二 DSH 核心功能｜最后更新：2027-01-02  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

多模态让 DSH 中的 Agent 不只会“读文字”，还能直接查看截图、设计稿、图表和幻灯片。本章围绕“什么是多模态、如何在 DSH 中切换到视觉模型、如何通过多模态 API 传入图片”展开；当前最新视觉模型为 **DeepSeek-V4.1-Flash-1214**，它是上一代实验模型 DeepSeek-V4-Flash-Vision-Exp 的正式继任者。图示中的旧模型名称仅用于保留原始资料，实际请选择最新模型。本章按公开资料整理，未在本机重新执行视觉推理或真实 API 调用。

## 学习目标

读完本章，你应当能够：

- 解释“模态”与多模态的含义，知道图片输入为什么会消耗 token。
- 在 DSH 中更新到最新版本、切换到 DeepSeek-V4.1-Flash-1214，并把图片或 PPT 拖入会话提问。
- 区分 Chat Completions、Messages、Responses 三种多模态 API 格式，以及 base64、外部 URL、Files API 三种图片传入方式。
- 了解多模态计费、图片缩放、硬性限制与 Files API 复用图片的方法。

## 核心内容

![DSH多模态模型](images/dsh-multimodel.png)

*图 0：DeepSeek Harness 101 · DSH-203 多模态概览。概括视觉理解、图片输入与多模态 API，图中模型名称为当前应使用的 DeepSeek-V4.1-Flash-1214。*

### 什么是多模态

“模态”（modality）指信息的不同表现形式：文字、图片、音频、视频各自是一种模态。过去的大语言模型只处理文本，所有内容都要先转成文字；多模态模型则同时接收图片和文字，统一转换成 token 序列后一起处理。

| 模态 | 常见形式 | 对应的 AI 能力 |
| --- | --- | --- |
| 文本 | 文章、代码、对话 | 大语言模型（LLM） |
| 图像 | 照片、截图、设计稿、图表 | 视觉理解模型 |
| 音频 | 语音、音乐 | 语音识别与生成模型 |
| 视频 | 短片、录屏、监控画面 | 视频理解模型 |

图片并不是被模型“直接看到”的：视觉编码器先把它切成小块（patch）并转成向量，再与文本 token 拼进同一个序列。一张图片最多占 384 tokens，这也是多模态计费的来源。对 Agent 来说，排查报错可直接发送截图，还原设计稿可对照视觉稿写页面，分析数据图表也不必再人工转述。

![多模态模型处理图片与文本的流程图](images/03-multimodal-pipeline.png)

*图 1：多模态模型处理图片与文本的流程。图片经视觉编码器切成 patch 转成向量，文本经分词器切成文本 token，二者进入统一 token 序列后再交给大语言模型。图中“DeepSeek-V4-Flash-Vision-Exp”为原图绘制时的示例模型名；该模型已下线，当前应使用 DeepSeek-V4.1-Flash-1214。*

### 模型更新：使用 DeepSeek-V4.1-Flash-1214

当前应使用的视觉理解模型是 **DeepSeek-V4.1-Flash-1214**。它与上一代实验模型 DeepSeek-V4-Flash-Vision-Exp 同属“图文理解”型多模态，能力类型相同；但 Vision-Exp 是上一代实验模型，**已经下线**，V4.1-Flash-1214 是它的正式继任者，整体更强。

| 项目 | DeepSeek-V4-Flash-Vision-Exp | DeepSeek-V4.1-Flash-1214 |
| --- | --- | --- |
| 模型类型 | 图文理解型多模态 | 图文理解型多模态 |
| 阶段 | 上一代实验模型，已下线 | 最新正式继任模型 |
| 使用建议 | 不再使用，仅作历史参考 | 当前优先选择 |

DSH 会在模型选择器中显示可用模型。更新 DSH 到最新版本后，打开对话框底部的模型选择器，选择 DeepSeek-V4.1-Flash-1214 即可。旧版本界面可能仍显示上一代模型名称，当前操作不要照抄旧项。

### 在 DSH 中输入图片或 PPT

切换到视觉模型后，可以直接把图片或 PPT 文件拖进会话输入区，让模型查看图片内容。

### 多模态 API：三种调用格式与三种图片传入方式

![base64 内联、外部 URL 与 Files API 三种图片传入方式对比图](images/04-image-input-paths.png)

*图 2：多模态 API 的三种图片传入方式对比。base64 内联不依赖图床、适合一次性小图；外部 URL 请求体小但需可公开访问；Files API 上传免费，适合同一图片高频复用。*

多模态 API 支持 Chat Completions、Messages、Responses 三种格式，三者能力一致，可按熟悉的接口风格选择。

| 调用格式 | 接口风格 | 适合谁用 |
| --- | --- | --- |
| Chat Completions | OpenAI 经典对话接口 | 已有 OpenAI SDK 代码的开发者 |
| Messages | Anthropic Messages 接口，`base_url` 为 `https://api.deepseek.com/anthropic` | 已有 Anthropic 风格代码或工具链的开发者 |
| Responses | OpenAI 新版 Responses 接口 | 使用新版 SDK、偏好简洁输入结构的开发者 |

三种格式都支持图文混合输入。图片可以 base64 内联、外部 URL 或 Files API 三种方式传入；请求体大小、是否需要图床与适用场景不同。

| 传入方式 | 请求体大小 | 是否需要图床 | 适用场景 |
| --- | --- | --- | --- |
| base64 内联 | 大 | 不需要 | 本地图片、一次性小图 |
| 外部 URL | 小 | 需要 | 图片已部署在可公开访问的服务器 |
| Files API | 小 | 不需要 | 同一张图片多次使用、高频批量任务 |

### 三种传入方式与调用示例

**方式一：base64 内联。** 把本地图片编码成 base64 字符串，以 data URL 写进请求体，适合本地图片和一次性小图。

```python
# 文件路径：vision_base64_demo.py
# 依赖：pip install openai
import base64
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api.deepseek.com",
)

with open("demo.png", "rb") as f:
    b64 = base64.b64encode(f.read()).decode("utf-8")

response = client.chat.completions.create(
    model="deepseek-v4.1-flash-1214",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "图片里的文字是什么？"},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
        ],
    }],
    stream=False,
)
print(response.choices[0].message.content)
```

**方式二：外部 URL。** 图片部署在可公开访问的服务器上，请求中只传 URL，请求体很小。内网地址与本地回环地址都无法被平台拉取。

```bash
curl https://api.deepseek.com/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${DEEPSEEK_API_KEY}" \
  -d '{
  "model": "deepseek-v4.1-flash-1214",
  "messages": [{
    "role": "user",
    "content": [
      {"type": "text", "text": "用一段话总结这张图表的趋势"},
      {"type": "image_url", "image_url": {"url": "https://example.com/chart-demo.png"}}
    ]
  }]
}'
```

base64 与 URL 两种方式都可以在 `image_url` 中加可选的 `detail` 字段控制解析精度：`low` 缩放到 512×512 再解析，token 消耗少，适合判断图片类型或找主体；`high` 等价于 `original`；`original` 保留原图精度，适合读文字、看小图标、分析图表；`auto` 是默认值，当前等价于 `original`。批量截图任务把 `detail` 设为 `low`，是控制多模态成本最直接的手段。

**Messages 与 Responses 格式。** Messages 使用 `image` 内容块，图片通过 `source` 字段传入，请求头与 Anthropic 风格一致；Responses 使用 `input` 数组，文本用 `input_text`，图片用 `input_image`。

```bash
curl https://api.deepseek.com/anthropic/v1/messages \
  -H "Content-Type: application/json" \
  -H "x-api-key: ${DEEPSEEK_API_KEY}" \
  -d '{
  "model": "deepseek-v4.1-flash-1214",
  "max_tokens": 1024,
  "messages": [{
    "role": "user",
    "content": [
      {"type": "image", "source": {"type": "url", "url": "https://example.com/code-screenshot.png"}},
      {"type": "text", "text": "这段代码运行会报错，问题出在第几行？"}
    ]
  }]
}'
```

```python
response = client.responses.create(
    model="deepseek-v4.1-flash-1214",
    input=[{
        "role": "user",
        "content": [
            {"type": "input_text", "text": "把截图里的表格整理成 Markdown"},
            {"type": "input_image", "image_url": "https://example.com/table.png"},
        ],
    }],
)
print(response.output_text)
```

> 示例中的模型 ID 写为 `deepseek-v4.1-flash-1214`；不同平台或控制台可能提供别名，实际请求时以控制台显示的模型 ID 为准。不要继续使用已下线的 `deepseek-v4-flash-vision-exp`。

### Files API：先上传，后引用

Files API 免费开放。对于同一张图片需要在多个请求中反复使用的场景，可以先上传一次，再在请求中通过 `file_id` 引用，避免重复携带大段 base64。

第一步，上传图片并取得 `file_id`。`purpose` 目前仅支持 `user_data`，上传本身不收费。

```bash
curl https://api.deepseek.com/files \
  -H "Authorization: Bearer ${DEEPSEEK_API_KEY}" \
  -F "purpose=user_data" \
  -F "file=@chart-demo.png"
```

上传成功后返回文件元信息，例如 `id` 为 `file-api-qw3x8v2m6n`、`filename` 为原始文件名、`bytes` 为文件大小、`created_at` 为上传时间，设置了有效期时还会返回 `expires_at`。上传时可用 `expires_after` 指定有效期，取值 1 小时到 30 天，不传则永久有效。

第二步，在多模态请求中用 `file` 块引用 `file_id`：

```json
{
  "model": "deepseek-v4.1-flash-1214",
  "messages": [{
    "role": "user",
    "content": [
      {"type": "text", "text": "这个图表的整体趋势是什么？"},
      {"type": "file", "file_id": "file-api-qw3x8v2m6n"}
    ]
  }]
}
```

`file` 块还支持 `file_data` 直接内联 base64（与 `file_id` 互斥，可搭配 `filename`）。经 Anthropic 兼容的 Messages 端点引用 `file_id` 时，需要额外带上请求头 `anthropic-beta: files-api-2025-04-14`。

### 计费、缩放与硬性限制

多模态请求按 token 计费，图片转换成 token 后参与计费。单张图片最多占 384 tokens，10 张图片最多可能占用 3840 tokens，会一并占用上下文窗口。Files API 免费；价格随模型而变，DeepSeek-V4.1-Flash-1214 的具体价格以官方平台计费页为准。

图片在进入模型前会被自动缩放：小于约 384×384 的图片会被放大，更大的图片会被缩小到约相当于 800×800 的总像素。因此 token 消耗只与缩放后的尺寸相关，2000×2000 与 5000×5000 的图片消耗相同；多图请求中每张图片独立按同一规则计算。base64 会让请求体明显变大，大图或高频调用建议改用外部 URL 或 Files API。

多模态请求还有一些硬性限制，超出会直接返回 400 错误。

| 限制项 | 规则 |
| --- | --- |
| 图片格式 | JPEG、PNG、GIF、WebP，按文件实际内容判断，不看扩展名 |
| 外部 URL 长度 | 不超过 8192 字符，且图片须能在 60 秒内下载完成 |
| 请求体大小 | 不超过 48 MiB |
| 单张图片大小 | base64 与 URL 方式最大 32 MiB，Files API 最大 64 MiB |
| 单请求图片数量 | 最多 600 张 |
| 图片最大边长 | 8192 像素；请求含 15 张及以上图片时降为 4096 像素 |
| 图片位置 | 只能放在 user 消息里，system 与 assistant 消息带图会报错 |

## 操作步骤


### 1. 选择 DeepSeek-V4.1-Flash-1214

打开输入框下方的模型选择器，选择 **DeepSeek-V4.1-Flash-1214**。

### 2. 拖入图片或 PPT 并提问

把图片或 PPT 文件拖进会话输入区，输入明确的问题，例如：

```text
这张截图展示的是什么页面？请按顶部导航、主体区域和列表结构说明。
```

发送后等待模型返回。来源页面的提问示例中，模型先说明图片是菜鸟教程网站截图，再按顶部导航栏、教程列表等结构给出说明。回答与图片不符时，换用更清晰的原图、缩小问题范围，或检查模型是否确实为支持图片输入的视觉模型。

### 3. 核对输出并清理

- 涉及报错截图时，核对模型引用的是图中真实可见的文件名、行号和错误信息。
- 涉及图表或设计稿时，核对数字、单位与颜色等细节，避免把推断当事实。
- 如果测试使用了临时图片、上传文件或会话，按需删除测试会话与不再使用的 `file_id`，不要把真实密钥写入脚本或截图。

## 技术原理

DSH 把图片送入模型前会经过两层检查：会话或工具通道先完成图片附件存储，模型路由再确认该模型声明了图片输入模态。使用 DeepSeek 直连路由时，模型需实际支持视觉；自定义提供方则要在模型配置中声明 `input: [text, image]`（DeepSeek 直连使用 `inputModalities`）。声明只是对端点能力的断言，不保证端点真的会处理图片，最终仍由提供方返回结果或拒绝请求。

请求到达多模态模型后，图片由视觉编码器切成 patch 并转成向量，与文本 token 拼成统一序列；因此图片会占用 token 与上下文窗口，也会受单张 384 tokens 上限、自动缩放与请求体大小等规则约束。多模态 API 的三种接口格式只是同一能力的三种入口，模型侧都按图文混合输入处理。

## 技术图表

本章的两张技术图示已放在对应正文小节中，便于随文阅读：

- 图 1「多模态模型处理图片与文本的流程图」位于“什么是多模态”小节，展示图片经视觉编码器、文本经分词器进入统一 token 序列后交给大语言模型的过程。
- 图 2「base64 内联、外部 URL 与 Files API 三种图片传入方式对比图」位于“多模态 API”小节，对比三种传入方式的流程与适用场景。

两张图均来自来源页面的原始 SVG，转换为 PNG 保存，未改写图中内容；图 1 中的旧模型名为原图示例，当前应使用 DeepSeek-V4.1-Flash-1214。图 0 为本章的维护者概览图。

## 常见问题

### 为什么模型选择器里还看得到旧模型名称？

部分旧截图与旧资料中的模型还是 DeepSeek-V4-Flash-Vision-Exp。该实验模型现已下线，请选择 DeepSeek-V4.1-Flash-1214，不要按旧截图中的名称操作。若列表没有该模型，先更新 DSH 并检查 DeepSeek 密钥或账号状态。

### 为什么发送图片后提示模型不支持图片输入？

先确认当前会话选中的是支持图片输入的视觉模型，而不是纯文本模型。自定义提供方还要在模型配置中声明图片输入：pi-ai 路由使用 `input: [text, image]`，DeepSeek 直连路由使用 `inputModalities`，且端点必须真的支持视觉。

### 图片到底是怎么计费的？

图片转换成 token 后按 token 计费，单张最多占 384 tokens；自动缩放使超大图不会按原始像素线性增加消耗，`detail` 设为 `low` 还能降低解析精度与消耗。Files API 上传免费，但模型请求仍按 token 计费。

### base64、URL 和 Files API 应该怎么选？

本地一次性小图用 base64 最省事；图片已在公网服务器上时用外部 URL；同一张图片会在多个请求中反复使用时用 Files API，先上传一次拿到 `file_id`，之后只传 `file_id`。注意 URL 最长 8192 字符且需在 60 秒内下载完成，单张图片大小和请求体大小也有上限。

## 本章小结

- 多模态模型把图片与文字统一转成 token 序列处理，单张图片最多占 384 tokens。
- 上一代实验模型 DeepSeek-V4-Flash-Vision-Exp 已下线；两者同属图文理解型多模态，当前应使用正式继任者 DeepSeek-V4.1-Flash-1214。
- 在 DSH 中更新到最新版本并选择视觉模型后，可直接把图片或 PPT 拖入会话提问。
- 多模态 API 提供 Chat Completions、Messages、Responses 三种格式，以及 base64、外部 URL、Files API 三种图片传入方式；高频复用优先选 Files API。
- 注意图片自动缩放、单张 384 tokens 上限、请求体与单图大小、图片数量及图片只能放在 user 消息等限制。

## 章节导航

[← 上一篇](../02-automation-tasks/) ｜ [返回目录](../../../) ｜ [下一篇 →](../04-subagents-and-agent-teams/)
