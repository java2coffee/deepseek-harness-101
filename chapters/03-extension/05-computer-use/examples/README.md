# DSH-305 示例：只读检查电脑操作权限

本目录只演示**读取能力与配置核对**，不选择应用、不截图、不点击、不输入，也不请求新的系统权限。

## 文件

- `readonly-check/cua-readonly-query.ts`：在 DSH 的 `cua_run_code` 中执行的只读程序，只有 `await cua.getCapabilities()` 与 `inspect(caps)`。
- `readonly-check/cua-policy.patch.yml`：在隔离 profile 中关闭“允许请求使用系统鼠标和键盘”，对应 `ui-cua.blockSystemInput: true`。
- `readonly-check/capabilities.allowed.sample.json` 与 `capabilities.blocked.sample.json`：本次 macOS 验证的真实工具返回，分别对应开关开启与关闭；它们是样本，不是所有机器都应出现的值。
- `readonly-check/check-capabilities.py`：不接触桌面的结构校验脚本。

## 验证命令

```sh
cd chapters/03-extension/05-computer-use/examples/readonly-check
python3 check-capabilities.py
```

实际输出：

```text
capabilities.allowed.sample.json: platform=macos accessibility=True screenRecording=False sessionLocked=False systemInput=True methods=25 keyboard=app browser=False
capabilities.blocked.sample.json: platform=macos accessibility=True screenRecording=False sessionLocked=False systemInput=False methods=25 keyboard=app browser=False
OK: capability documents are well formed; this script did not operate the desktop.
```

## 在 DSH 中运行只读查询

1. 在 `examples` 目录下，使用隔离的 `DSH_HOME` 与 `DSH_AGENTS_HOME` 启动 DSH，可在启动时叠加示例策略：

   ```sh
   DSH_HOME=/tmp/dsh305-home DSH_AGENTS_HOME=/tmp/dsh305-agents HOME=/tmp/dsh305-home \
   DSH_TELEMETRY_DISABLED=1 \
   dsh --profile web --patch readonly-check/cua-policy.patch.yml --no-open --port 8802
   ```

2. 打开 **Plugins → Built-in → Computer use**，确认本机系统权限状态。不要为了复现本文而点击 `Request permission`。
3. 在 Standard 模式会话中让模型运行 `readonly-check/cua-readonly-query.ts` 的内容。工具详情应显示 `getCapabilities` 请求与能力返回。
4. 对比示例开关：关闭偏好后，`systemInput` 从 `true` 变为 `false`，`accessibility`、`screenRecording` 与锁状态不因这个偏好而改变。

## 边界

- 验证环境为 macOS 27.3.1，页面显示 Accessibility 已允许、Screen Recording 未允许；这只能说明该机器的状态。
- 示例没有运行 `getApp`、`screenshot`、`click`、`typeText` 或任何 `useSystemInput` 请求；也没有验证应用审批、Windows、PTC 模式、锁屏或授权撤销。
- `check-capabilities.py` 只解析归档 JSON，不连接 DSH 或操作系统。
