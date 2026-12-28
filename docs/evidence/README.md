# DSH 实测记录

本目录保存教程的脱敏运行记录，便于读者核对正文与截图。

- [dsh-web-capture.txt](dsh-web-capture.txt)：DSH 0.4.0-rc.1 Web UI 首次启动与截图采集记录。
- [dsh-web-startup-redacted.txt](dsh-web-startup-redacted.txt)：隔离启动时的地址记录，进程 token 已替换为 `[REDACTED]`。
- [dsh102-startup-redacted.txt](dsh102-startup-redacted.txt)：DSH-102 的干净 `npx` 安装、启动、停止、默认监听与命令行错误观察。
- [dsh102-first-run.txt](dsh102-first-run.txt)：DSH-102 的首次进入界面、token 交换、默认工作区与输入区状态记录。
- [dsh103-model-settings.txt](dsh103-model-settings.txt)：DSH-103 的模型设置、只写凭据、本地模型发现与模型选择记录；使用非真实占位值和本地 `/v1/models` 测试网关。
- [dsh103-env-fallback.txt](dsh103-env-fallback.txt)：DSH-103 的 `DEEPSEEK_API_KEY` 环境后备检测记录；未验证真实凭据。
- [dsh104-workspace-and-modes.txt](dsh104-workspace-and-modes.txt)：DSH-104 的工作区添加、主目录与第二文件夹、模式菜单、工具边界与只读探索记录；使用脚本化受控测试模型，不是真实推理。
- [dsh105-first-code-task.txt](dsh105-first-code-task.txt)：DSH-105 的起始失败测试、读取、补丁、测试通过、差异复核与 Read Only 审批演练记录；使用脚本化受控测试模型，不是真实推理。

采集使用全新的隔离 `DSH_HOME`、`DSH_AGENTS_HOME` 与工作目录，关闭遥测；未登录账号，未截取私有工作区或个人数据。DSH-101、DSH-102 未配置模型凭据；DSH-103 使用明确非真实的占位值；DSH-104、DSH-105 使用本机回环上的脚本化受控测试模型，只按预设返回文本和工具调用，不执行真实推理，也不使用真实模型凭据。启动 token 只在脱敏前用于本次本地访问，未保留未脱敏的原始启动日志。DSH-102 的首次界面采集还通过临时 `--patch` 将默认工作区根目录覆盖到临时 Documents，以保护本机原有目录。

DSH-101 的图片与图表文件位于[该章 `imges/` 目录](../../chapters/01-quick-start/01-what-is-dsh/imges/)；正文见[章节 README](../../chapters/01-quick-start/01-what-is-dsh/README.md)。

DSH-102 的图片与图表文件位于[该章 `imges/` 目录](../../chapters/01-quick-start/02-install-and-launch/imges/)；正文见[章节 README](../../chapters/01-quick-start/02-install-and-launch/README.md)。

DSH-103 的图片与图表文件位于[该章 `imges/` 目录](../../chapters/01-quick-start/03-configure-models/imges/)；正文见[章节 README](../../chapters/01-quick-start/03-configure-models/README.md)。DSH-103 的实测只使用非真实占位密钥和本地模型发现测试网关，没有验证真实模型的推理结果。

DSH-104 的图片文件位于[该章 `imges/` 目录](../../chapters/01-quick-start/04-workspace-and-modes/imges/)；正文见[章节 README](../../chapters/01-quick-start/04-workspace-and-modes/README.md)。该章使用受控测试模型验证工作区与模式行为，没有使用真实模型；`@` 引用、Git 面板与 Native 目录选择器未逐项截图验证。

DSH-105 的图片文件位于[该章 `imges/` 目录](../../chapters/01-quick-start/05-first-code-task/imges/)；正文见[章节 README](../../chapters/01-quick-start/05-first-code-task/README.md)。该章的工具执行、沙箱、审批、文件修改、测试与差异由 DSH 实际完成；assistant 文本由受控测试模型脚本产生，不是真实模型推理。
