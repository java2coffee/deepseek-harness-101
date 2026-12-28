# DSH-101 实测记录

本目录保存 DSH-101 首篇教程的脱敏运行记录，便于读者核对正文与截图。

- [dsh-web-capture.txt](dsh-web-capture.txt)：DSH 0.4.0-rc.1 Web UI 首次启动与截图采集记录。
- [dsh-web-startup-redacted.txt](dsh-web-startup-redacted.txt)：隔离启动时的地址记录，进程 token 已替换为 `[REDACTED]`。

采集使用全新的隔离 `DSH_HOME`、`DSH_AGENTS_HOME` 与工作目录，关闭遥测，未配置模型凭据；未登录账号，未截取私有工作区或个人数据。启动 token 只在脱敏前用于本次本地访问，未保留未脱敏的原始启动日志。

DSH-101 的图片与图表文件位于[该章 `imges/` 目录](../../chapters/01-quick-start/01-what-is-dsh/imges/)；正文见[章节 README](../../chapters/01-quick-start/01-what-is-dsh/README.md)。
