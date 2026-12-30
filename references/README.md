# references/（可选）

`verify.py` 的事实校验会**在线**拉取上游官方文档做比对，默认不需要本目录。

若想离线校验、或把本教程钉在某个上游版本上，把官方文档放到这里：

```sh
# 上游 CLI 参考（对应 verify.py 的 CLI_REF）
curl -sL -H "Accept: application/vnd.github.raw" \
  https://api.github.com/repos/can1357/oh-my-pi/contents/docs/cli-reference.md \
  -o references/cli-reference.md

# 其它官方文档（verify.py 会自动下载到 /tmp 缓存，也可手动放这里）
for f in models.md providers.md approval-mode.md config-usage.md environment-variables.md \
         extensions.md marketplace.md mcp-config.md memory.md compaction.md context-files.md \
         magic-keywords.md prewalk.md session-operations-export-share-fork-resume.md ; do
  curl -sL -H "Accept: application/vnd.github.raw" \
    "https://api.github.com/repos/can1357/oh-my-pi/contents/docs/$f" -o "references/$f"
done
```

或用环境变量指向你本地的副本：

```sh
OMP_CLI_REF=/path/to/cli-reference.md python3 verify.py
```

> `raw.githubusercontent.com` 在部分网络环境（如 iSH）会连不上，所以统一走 `api.github.com` + `Accept: application/vnd.github.raw`。
