# DSH-406 示例：Python SDK 流水线

本目录演示如何用官方 Python SDK 在一个一次性工作区里运行 DSH，并用宿主机测试独立验收结果。

## 目录

- `run_pipeline.py`：复制夹具到临时目录，调用 `DeepSeekHarness`，保存 JSON 报告。
- `acceptance.py`：不调用 SDK，重新运行测试并核对测试文件未被修改、实现文件已变化。
- `test_pipeline.py`：不需要 SDK 的离线验收逻辑测试。
- `workspace/ledger-demo/`：起始夹具；故意留下千位分隔符缺陷，包含 3 个 `unittest` 测试。
- `requirements.txt`：本次验证使用的 SDK 版本 `deepseek-harness-sdk==0.3.0rc2`。

## 验证结果（2026-12-29）

- Python 3.12 虚拟环境安装 `deepseek-harness-sdk 0.3.0rc2` 与 `deepseek-harness-runtime-bin 0.3.0rc2`；内置 `dsh --version` 为 `0.3.0-rc.2`。
- 使用本机回环脚本化测试模型（不执行推理）运行：`finish_reason=completed`，`session_id=sdk-pipeline-003`，耗时 `3.889s`，宿主机测试退出码 0。
- 独立验收：3 项测试通过，`test_file_unchanged=true`、`implementation_changed=true`。
- 离线测试：`python -m unittest test_pipeline -v`，3 项通过。

## 运行

```bash
python3.12 -m venv /tmp/dsh406-venv
/tmp/dsh406-venv/bin/python -m pip install -r requirements.txt
export DEEPSEEK_API_KEY=...
# export DEEPSEEK_BASE_URL=http://127.0.0.1:8000/v1

/tmp/dsh406-venv/bin/python run_pipeline.py \
  --dsh-home /absolute/path/to/new-dsh-home \
  --session-id sdk-pipeline-003
```

脚本要求显式提供 `--dsh-home`（或设置 `DSH_HOME`），解析后为空且拒绝 `~/.dsh`；相对路径会按当前目录解析。每个工作区都从夹具复制到新的临时目录。

## 查看 SDK 会话

会话保存于 `<dsh_home>/sessions/**/<session-id>/session.v4.jsonl`，默认未压缩。本次实际安装的 0.4.0-rc.1 Web profile 默认用 `zstd`，直接打开会报编码不匹配；只查看时，可在隔离 Web profile 启动参数中覆盖 `session-persistence-jsonl` 的 `compression: none` 并指向同一会话根。完整做法与截图见章节正文与公开证据 `docs/evidence/dsh406-python-sdk-pipeline.txt`。

## 清理

删除临时工作区、隔离 `dsh_home`、虚拟环境与报告文件。不要把报告、凭据或私有路径提交到仓库。
