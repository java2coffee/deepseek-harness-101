# DSH-301 最小本地 Bundle

这个目录是一个可安装的组合包（bundle）：`package.json` 声明 `dsh.bundle.patch`，`cordis.patch.yml` 插入一行插件，`index.js` 是被插入的插件入口。它是本地示例，不要发布到插件索引。

## 验证命令

在本目录运行结构测试，然后在临时 `DSH_HOME` 中完成安装、核对层、移除：

```bash
node --test tests/manifest.test.mjs

export HOME="$(mktemp -d)/home"; mkdir -p "$HOME" "$HOME/agents"
export DSH_HOME="$(mktemp -d)/dsh-home" DSH_AGENTS_HOME="$HOME/agents" DSH_TELEMETRY_DISABLED=1

dsh --profile chapter301 --from-default-profile web --dump-config >/dev/null
dsh plugin --profile chapter301 add "$PWD"
dsh --profile chapter301 --dump-config | grep -n "dsh-chapter301-hello-bundle"
dsh plugin --profile chapter301 remove dsh-chapter301-hello-bundle
dsh --profile chapter301 --dump-config | grep -c "dsh-chapter301-hello-bundle" || true
```

`--dump-config` 中出现 `# == dsh-chapter301-hello-bundle` 层表示配置层进入组合；移除后最后一条 `grep -c` 应输出 `0`。`engines.dsh` 限定本节验证的 DSH 0.4 系列；升级 DSH 后要重新核对范围。若要用界面观察，启动该 profile 或把 bundle 安装到自己的测试 profile，然后在 Plugins 页面查看 Installed 条目与详情页的 Running 状态。
