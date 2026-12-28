# DSH 实测记录

本目录保存教程的脱敏运行记录，便于读者核对正文与截图。

- [dsh-web-capture.txt](dsh-web-capture.txt)：DSH 0.4.0-rc.1 Web UI 首次启动与截图采集记录。
- [dsh-web-startup-redacted.txt](dsh-web-startup-redacted.txt)：隔离启动时的地址记录，进程 token 已替换为 `[REDACTED]`。
- [dsh102-startup-redacted.txt](dsh102-startup-redacted.txt)：DSH-102 的干净 `npx` 安装、启动、停止、默认监听与命令行错误观察。
- [dsh102-first-run.txt](dsh102-first-run.txt)：DSH-102 的首次进入界面、token 交换、默认工作区与输入区状态记录。

采集使用全新的隔离 `DSH_HOME`、`DSH_AGENTS_HOME` 与工作目录，关闭遥测，未配置模型凭据；未登录账号，未截取私有工作区或个人数据。启动 token 只在脱敏前用于本次本地访问，未保留未脱敏的原始启动日志。DSH-102 的首次界面采集还通过临时 `--patch` 将默认工作区根目录覆盖到临时 Documents，以保护本机原有目录。

DSH-101 的图片与图表文件位于[该章 `imges/` 目录](../../chapters/01-quick-start/01-what-is-dsh/imges/)；正文见[章节 README](../../chapters/01-quick-start/01-what-is-dsh/README.md)。

DSH-102 的图片与图表文件位于[该章 `imges/` 目录](../../chapters/01-quick-start/02-install-and-launch/imges/)；正文见[章节 README](../../chapters/01-quick-start/02-install-and-launch/README.md)。
