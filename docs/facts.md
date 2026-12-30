# facts.md · omp 教程事实卡片

> **用途**：验收比对与出题依据。**每行一条事实**。
> **口径**：本文件依据上游 `can1357/oh-my-pi` 官方文档（`docs/*.md`、`README.md`）与作者 2026-11 的 iSH 实测记录整理，整理日期 2026-12-30；**上游文档更新后以新版为准**，已知不确定点记在本文件末尾「冲突与未验证」一节。
> **格式**：`| 类别 | 精确用法 | 出处 | 备注 |`
> 出处写法：出处写法：上游官方文档记为 `docs/<file>`（如 `docs/cli-reference.md#launch`）；作者实测记为 `实测:<topic>`。
> **统计**：共 **186** 条事实。

---

## 一、安装与 CLI 基础（L1）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| 安装 | `curl -fsSL https://omp.sh/install \| sh` | README.md#Install | macOS/Linux 官方脚本；从 `build.stencil.so` 拉预编译二进制并校验 SHA-256 |
| 安装 | `curl -fsSL https://omp.sh/install \| sh -s -- --source` | README.md#Install | 改用 bun 安装 |
| 安装 | `curl -fsSL https://omp.sh/install \| sh -s -- --binary --ref v<version>` | README.md#Install | 钉死 release 版本 |
| 安装 | `curl -fsSL https://omp.sh/install \| sh -s -- --uninstall` | README.md#Uninstall | 卸载；**不删**状态目录 |
| 安装 | `curl -fsSL https://omp.sh/install \| sh -s -- --uninstall --purge` | README.md#Uninstall | 卸载并删状态目录，不提示 |
| 安装 | `irm https://omp.sh/install.ps1 \| iex` | README.md#Install | Windows PowerShell |
| 安装 | `bun install -g @oh-my-pi/pi-coding-agent` | README.md#Install | **npm/bun 包名就是它**；上游推荐 |
| 安装 | `brew install can1357/tap/omp` | README.md#Install | 卸载时脚本只打印 `brew uninstall omp` |
| 安装 | `nix profile add github:can1357/oh-my-pi/nix-release` | README.md#Install | `nix-release` 分支跟踪稳定版 |
| 安装 | `mise use -g github:can1357/oh-my-pi` | README.md#Install | mise 钉版本 |
| 安装 | `apk add libstdc++ libgcc` | README.md（Alpine 提示框） | **Alpine/musl 必做**；预编译 musl 二进制动态链接这两个库 |
| CLI | `omp --version` / `omp -v` | cli-reference#launch | 打印已安装版本 |
| CLI | `omp --help` / `omp -h` | cli-reference#launch | 列出面向用户的子命令 + 常用 launch flags |
| CLI | `omp <command> --help` | cli-reference#launch | 每个子命令自己的公开 flags 与示例 |
| CLI | `omp launch --help` | cli-reference#launch | 全量 launch flags |
| CLI | `omp completions bash` | README.md#Shell completions | 自生成补全脚本 |
| CLI | `omp completions zsh` | README.md#Shell completions | `eval "$(omp completions zsh)"` |
| CLI | `omp completions fish` | README.md#Shell completions | `> ~/.config/fish/completions/omp.fish` |
| CLI | `omp setup` | cli-reference#subcommands | 运行引导式 setup 或装可选功能依赖 |
| CLI | `omp login` | cli-reference#subcommands | 终端登录模型 provider（`/login` 的命令行版） |
| CLI | `omp models` | cli-reference#subcommands | 按 provider 分组列出可用 **chat** 模型 |
| CLI | `omp models --kind chat\|tiny\|image\|tts\|stt\|search\|judge\|all` | docs/models.md | 按目录种类筛选；默认只列 chat |
| CLI | `omp models find <substring>` | docs/models.md | 按 provider / id / name 过滤 |
| CLI | `omp models refresh` | docs/models.md | 忽略缓存 TTL 强制在线重取目录 |
| CLI | `omp update` | cli-reference#subcommands | 检查并安装更新 |
| CLI | `omp update --stable` | cli-reference#subcommands | 切稳定通道 |
| CLI | `omp update --canary` | cli-reference#subcommands | 切 canary 通道 |
| CLI | `omp update --plugins --check` | docs/marketplace.md | 打印待升级插件的 `from -> to` 列表 |
| CLI | `omp config path` | docs/settings.md | 打印当前生效的 agent 目录 |
| CLI | `omp config init-xdg` | docs/settings.md | 初始化 XDG data/state/cache 根；**不搬文件** |
| CLI | `omp stats` | cli-reference#subcommands | 用量统计 |
| CLI | `omp usage` | cli-reference#subcommands | 各认证账号的 provider 用量上限 |
| CLI | `omp token` | cli-reference#subcommands | 取某 provider 的 API key / OAuth token |
| CLI | `omp toks` | cli-reference#subcommands | 用内置离线 tokenizer 数 token |
| CLI | `omp worktree` / `omp wt` | cli-reference#subcommands | git worktree 管理 |
| CLI | `omp read <path>` | cli-reference#subcommands | 预览 read 工具会返回什么（**不是** agent 的 read 工具） |
| CLI | `omp grep` | cli-reference#subcommands | 在命令行试 grep 工具 |
| CLI | `omp find` | cli-reference#subcommands | 在命令行试 find 工具 |
| CLI | `omp commit` | cli-reference#subcommands | 生成 commit message 并更新 changelog |
| CLI | `omp share` | cli-reference#subcommands | 通过加密链接分享已保存会话 |
| CLI | `omp collab` | cli-reference#subcommands | 列出本机 Collab host、取控制链接 |
| CLI | `omp ps` | cli-reference#subcommands | 列出/控制 daemon 托管的后台进程 |
| CLI | `omp acp` | cli-reference#subcommands | 以 stdio 跑 ACP server；等价 `--mode acp` |
| CLI | `omp agents` | cli-reference#subcommands | 管理内建 task agent |
| CLI | `omp plugins` | cli-reference#subcommands | `plugin` 的别名 |
| CLI | `omp install` | cli-reference#subcommands | 安装或链接**扩展包**（`plugin install`/`plugin link` 的别名）—— **不是**装 CLI |

## 二、启动、路由与参数解析（L2）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| 路由 | `omp` | cli-reference#launch | 默认即 launch，开交互会话 |
| 路由 | `omp "fix the build"` | cli-reference#launch | 第一个位置参数**不是**已注册子命令 → 走 launch，首条消息即该文本 |
| 路由 | `omp models` | cli-reference#launch | 第一个位置参数**是**已注册子命令 → 跑 `models` |
| 路由 | `omp launch marketplace` | cli-reference#launch | `marketplace`/`uninstall`/`extensions` 是裸插件词，不做子命令；要用 `omp launch <word>` 当 prompt |
| 路由 | `omp --cwd dir update` | cli-reference#launch | launch-only flag 在其它子命令前**被剥掉、不生效** |
| 路由 | `omp --profile work models` | cli-reference#launch | `--profile` 在子命令路由**之前**生效，scope 到 `config`/`models`/`update` |
| 解析 | `omp -- "some --flag text"` | cli-reference#launch | `--` 结束 flag 解析，之后一律字面量 |
| 解析 | `omp @prompt.md @image.png "问题"` | cli-reference#launch | `@<path>` 附加文件/图片到首条消息 |
| 解析 | `echo "x" \| omp -p` | cli-reference#launch | 非 TTY stdin **自动读到 EOF** 当 prompt；**不要**加 `-` 标记 |
| 解析 | `git diff \| omp -p "只关注 DB 迁移"` | cli-reference#launch | 管道输入在省略 `--mode` 时**自动进 print 模式** |
| 解析 | `omp "第一条" "第二条"` | cli-reference#launch | 第一条进初始 prompt，其余作为后续轮次 |
| 交互 | `omp -p "..."` / `omp --print "..."` | cli-reference#headless | 非交互；**一轮结束后**输出文本，`Working...` 走 stderr |
| 交互 | `omp -p --print-thoughts "..."` | cli-reference#headless | 把 thinking block 一起打印 |
| 交互 | `omp -p --mode json "..."` | cli-reference#headless | JSONL 事件流 |
| 交互 | `omp -p --no-title "..."` | cli-reference#headless | 跳过标题生成（等价 `PI_NO_TITLE`） |
| 交互 | `omp -p --max-time 10m "..."` | cli-reference#headless | 运行时间上限；格式 `600`/`10m`/`1h` |
| 交互 | `omp -p --wait-async --max-time 2h "..."` | cli-reference#headless | 等待后台任务；**语义与上游有冲突，见文末** |
| 交互 | `omp -p --warn-cost 1.5 "..."` | cli-reference#headless | 花费达阈值告警一次（含子代理） |
| 交互 | `omp -p --max-cost 5 "..."` | cli-reference#headless | 达阈值停止发模型请求；**退出码 3**，stdout 无答案 |

## 三、模型选择与推理（L2）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| 模型 | `omp --model opus` | cli-reference#launch | 不带 provider → **模糊匹配** |
| 模型 | `omp --model gpt-5.2` | cli-reference#launch | 不带 provider → 模糊匹配 |
| 模型 | `omp --model openai/gpt-5.2` | cli-reference#launch | 带 provider → id 必须**完全精确** |
| 模型 | `omp --model slow` | cli-reference#launch | 用配置好的角色（也接受 `@slow`） |
| 模型 | `omp --model @slow` | cli-reference#launch | 同上，`@` 前缀写法 |
| 模型 | `omp --smol <id>` | cli-reference#launch | 覆盖 smol 角色；对应 `PI_SMOL_MODEL` |
| 模型 | `omp --slow <id>` | cli-reference#launch | 覆盖 slow 角色；对应 `PI_SLOW_MODEL` |
| 模型 | `omp --plan <id>` | cli-reference#launch | 覆盖 plan 角色；对应 `PI_PLAN_MODEL` |
| 模型 | `omp --models a,b,c` | cli-reference#launch | **不是**启动选模型；是 `Ctrl+P` 轮换用的模式列表 |
| 模型 | `omp --provider <name>` | cli-reference#launch | **legacy**，官方说优先用 `--model` |
| 模型 | `omp --api-key <key>` | cli-reference#launch | 默认走环境变量 |
| 模型 | `omp --provider-session-id <id>` | cli-reference#launch | 复用 provider 侧 session id（连续性 + 缓存作用域） |
| 模型 | `omp --prompt-cache-key <key>` | cli-reference#launch | 覆盖 provider prompt-cache key |
| 模型 | `omp --service-tier none\|auto\|default\|flex\|scale\|priority\|ultrafast` | cli-reference#launch | OpenAI service tier；`none` 表示不发 `service_tier` |
| 思考 | `omp --thinking off\|minimal\|low\|medium\|high\|xhigh\|max\|auto` | cli-reference#launch | 推理档位 |
| 思考 | `omp --hide-thinking` | cli-reference#launch | 只隐藏 TUI 里的 thinking block，**不关**模型思考 |
| 思考 | `omp --print-thoughts` | cli-reference#launch | print 模式下输出 thinking |
| 思考 | `omp --external-thinking` | cli-reference#launch | 私有 scratchpad + 关闭受支持的 reasoning；**provider 可能判为滥用，自担风险** |
| 角色 | `modelRoles.{default,smol,slow,vision,plan,commit,tiny,memory,task,advisor,widget}` | docs/settings.md#Models | 内建 chat 角色全集 |
| 角色 | `cycleOrder: [smol, default, slow]` | docs/settings.md#Models | 默认轮换顺序（`Ctrl+P`） |
| 角色 | `modelProviderOrder` | docs/settings.md#Models | model id 歧义时的 provider 优先序 |

## 四、会话生命周期（L3）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| 会话 | `omp --continue "..."` / `omp -c "..."` | cli-reference#launch | 继续上一次会话 |
| 会话 | `omp --resume` / `omp -r` | cli-reference#launch | **不给值就打开选择器** |
| 会话 | `omp --resume <id-prefix>` | cli-reference#launch | 按 id 前缀 / 路径恢复；匹配接受小写 id 前缀、完整 JSONL 文件名前缀、`<timestamp>_<sessionId>.jsonl` 时间戳后的 id 后缀 |
| 会话 | `omp --session <id>` | cli-reference#launch | `--resume` 的同义词 |
| 会话 | `omp --restore [id]` | cli-reference#launch | 恢复后**续跑**上次崩溃截断的轮次与子代理；交互式专用、不接受 prompt |
| 会话 | `omp --fork <session>` | cli-reference#launch | 分叉成新会话；源 transcript 不变 |
| 会话 | `omp --export <session-file> [out.html]` | cli-reference#launch | 导出 HTML 后退出；打印 `Exported to: ...`；**不脱敏** |
| 会话 | `omp --no-session` | cli-reference#launch | 临时会话；与 continue/resume/restore/fork/导入互斥 |
| 会话 | `omp --from-claude` | cli-reference#launch | 导入 Claude Code 会话；与 `--from-codex` 互斥 |
| 会话 | `omp --from-codex` | cli-reference#launch | 导入 Codex 会话；与 `--from-claude` 互斥 |
| 会话 | `omp --session-dir <dir>` | cli-reference#launch | 会话存储与查找目录 |
| 会话 | `omp --cwd <dir>` | cli-reference#launch | 指定启动目录 |
| 会话 | `omp --add-dir <dir>` | cli-reference#launch | 追加工作区目录，**可重复** |
| 会话 | `omp --allow-home` | cli-reference#launch | 允许在 `~` 启动而不是自动切临时目录 |
| 会话 | `omp --profile <name>` | cli-reference#launch | 隔离 auth / sessions / settings / caches |
| 会话 | `omp --alias <name>` | cli-reference#launch | 给命名 profile 造 shell 快捷方式**并退出**；需配合 `--profile` 或 `OMP_PROFILE` |
| 会话 | `omp --config <file>` | cli-reference#launch | 加载 `config.yml` 风格 overlay，**可重复** |
| 会话 | `/export [--themes] [path]` | docs/session-operations-export-share-fork-resume.md | 斜杠导出当前会话；默认 `omp-session-<stem>.html` |
| 会话 | `/resume [value]` | docs/session-operations-export-share-fork-resume.md | 会话内恢复 |
| 会话 | `/restart` | docs/session-operations-export-share-fork-resume.md | 以进程退出方式重启会话 |

## 五、工具与审批（L4）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| 工具 | `omp --tools read,grep,glob "..."` | cli-reference#launch | 白名单；**setting 关掉的工具白名单也救不回来** |
| 工具 | `omp --no-tools` | cli-reference#launch | 关全部内建工具；连带不加载 MCP/LSP/扩展/hooks/自定义工具/memory/auto-learn/Auto-QA/IRC；goal 与 plan 模式不可用；不能与 `--extension`/`--hook`/`--trusted-extension` 组合 |
| 工具 | `omp --no-lsp` | cli-reference#launch | 关 LSP 工具、格式化、诊断 |
| 工具 | `omp --no-pty` | cli-reference#launch | 关 PTY 交互式 bash |
| 工具 | `omp --trusted-extension <abs-path>` | cli-reference#launch | 精确白名单；关掉环境发现与包根子发现；不能与 `--extension`/`-e`/`--hook` 组合 |
| 工具 | `omp --extension <path>` / `omp -e <path>` | cli-reference#launch | 加载扩展，可重复 |
| 工具 | `omp --hook <path>` | cli-reference#launch | 加载 hook；**当前运行时就是 `--extension` 的别名** |
| 工具 | `omp --plugin-dir <dir>` | cli-reference#launch | 把本地插件目录加入发现，可重复 |
| 工具 | `omp --no-extensions` | cli-reference#launch | 关扩展发现（显式 `-e` 仍生效） |
| 工具 | `omp --skills <globs>` | cli-reference#launch | 逗号分隔 glob 过滤 skills（如 `git-*,docker`） |
| 工具 | `omp --no-skills` / `omp --no-rules` / `omp --no-context-files` | cli-reference#launch | 关对应发现 |
| 工具 | `omp --system-prompt <text\|file>` | cli-reference#launch | 替换系统提示词 |
| 工具 | `omp --append-system-prompt <text\|file>` | cli-reference#launch | 追加系统提示词 |
| 工具 | `omp --system-prompt-template <path>` | cli-reference#launch | 严格按 Handlebars 模板读；与 `--system-prompt` 互斥 |
| 工具 | `omp --advisor` | cli-reference#launch | 启用 advisor 运行时（被动审查每轮并注入提示） |
| 审批 | `omp --approval-mode always-ask` | cli-reference#launch + docs/approval-mode.md | 自动批准 `read`，询问 `write`/`exec` |
| 审批 | `omp --approval-mode always-ask-cached` | 同上 | 额外在读未授权文件前询问，并可记住授权 |
| 审批 | `omp --approval-mode write` | 同上 | 自动批准 `read`+`write`，询问 `exec` |
| 审批 | `omp --approval-mode yolo` | 同上 | 全部自动批准；**这是 `tools.approvalMode` 的默认值** |
| 审批 | `omp --auto-approve` / `omp --yolo` | cli-reference#launch | 强制 yolo；**即使同时给了 `--approval-mode` 也赢**；工具/用户 deny 与显式 prompt 策略仍生效 |
| 审批 | tier `read` / `write` / `exec` | docs/approval-mode.md | 工具声明的审批层级 |
| 审批 | 无 `approval` 声明的工具按 `exec` 处理 | docs/approval-mode.md | 未知自定义工具的安全默认 |
| 审批 | MCP 服务器工具一律声明为 `write` | docs/approval-mode.md | 不看 MCP annotations |
| 审批 | `tools.approval.<toolName>: allow\|deny\|prompt` | docs/settings.md | 用户策略；不能绕过工具自身 deny/prompt |
| 审批 | `tools.restrictedFolders: [...]` | docs/settings.md + docs/approval-mode.md | 受限目录，**任何档位都要显式批准**（含 yolo） |
| 审批 | `tools.approvalKeys: strict` | docs/settings.md | 只有点击 / `Ctrl+Enter`(`app.approval.approve`) / `Esc` 能应答；`Enter` 无效 |
| 审批 | `/forget-approvals` | docs/approval-mode.md | 清空 `approval-cache.db` 与各会话授权 |
| 审批 | `approval-cache.db` | docs/approval-mode.md | 「Remember across sessions」开启时的授权库位置 |

## 六、plan / 输出模式 / 进阶旗标（L4、L7）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| plan | `omp --plan-yolo` | cli-reference#launch | 只读 plan 模式启动 → 自动批准方案 → 切执行目标实施 |
| plan | `omp --plan-yolo-into <id-or-role>` | cli-reference#launch | 执行目标模型，默认 `smol` 角色；**必须**配合 `--plan-yolo` |
| plan | `plan.enabled`（默认 `true`） | docs/settings.md | plan 模式功能开关 |
| plan | `plan.defaultOnStartup`（默认 `false`） | docs/settings.md | 新会话直接进 plan 模式；**print/JSON 模式忽略它** |
| 输出 | `omp --mode text` | cli-reference#output-modes | 非交互文本；省略 `--mode` 才允许 TUI |
| 输出 | `omp --mode json` | cli-reference#output-modes | NDJSON 事件流；先 session header，再事件 |
| 输出 | `omp --mode rpc` | cli-reference#output-modes | NDJSON 命令/响应/事件传输走 stdio；**不是 JSON-RPC 2.0** |
| 输出 | `omp --mode rpc-ui` | cli-reference#output-modes | RPC + UI 扩展事件 |
| 输出 | `omp --mode acp` | cli-reference#output-modes | ACP server；等价 `omp acp` |
| 输出 | `omp --no-ui` | cli-reference#output-modes | 配合 rpc/rpc-ui：扩展 headless（`ctx.hasUI=false`） |
| 输出 | `omp --max-time <duration>` | cli-reference#launch | `600` / `10m` / `1h` |
| 输出 | `omp --motion full\|reduced\|none` | cli-reference#launch | 动效档；覆盖 `tui.motion` 与 `PI_MOTION` |
| 输出 | `omp --spinner-interval <ms>` | cli-reference#launch | spinner 间隔，默认 80 |
| 输出 | `omp --max-fps <n>` | cli-reference#launch | 重绘帧率上限，默认 30，范围 1–120 |
| prewalk | `omp --prewalk` | cli-reference#launch | 为新会话 arm prewalk |
| prewalk | `omp --no-prewalk` | cli-reference#launch | 即使 `prewalk.enabled=true` 也不 arm；与 `--prewalk`/`--prewalk-into` 互斥 |
| prewalk | `omp --prewalk-into <id-or-role>` | cli-reference#launch | 用指定目标替代 `prewalk.into` |
| goal | `omp --goal "<objective>"` | cli-reference#launch | 以 goal 模式开新会话；需 `goal.enabled`；交互式；与 prompt/`@file`/stdin/`--resume`/`--continue`/`--fork`/导入/`--plan-yolo`/`--no-tools`/`plan.defaultOnStartup` 互斥 |

## 七、配置与上下文（L5）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| 配置 | `~/.omp/agent/config.yml` | docs/settings.md#where-settings-live | **全局主配置**，canonical 写入目标 |
| 配置 | `~/.omp/agent/config.yaml` | docs/settings.md | 兼容文件名；存在时原地更新 |
| 配置 | `<cwd>/.omp/config.yml` | docs/settings.md | 项目级；**不做祖先 walk-up** |
| 配置 | `~/.omp/agent/settings.json` | docs/settings.md | legacy，仅迁移用；迁移后改名 `.bak` |
| 配置 | 优先级：运行时覆盖 > 设置项环境变量 > `--config` overlay > 项目设置 > 全局设置 > 内建默认值 | docs/settings.md#precedence | 高 → 低 |
| 配置 | `omp config list [--json] [--scope global --json]` | docs/settings.md | 列出设置及生效值；`--scope` 仅 `list` 支持 |
| 配置 | `omp config get <key> [--json]` | docs/settings.md | 读单项 |
| 配置 | `omp config set <key> <value>` | docs/settings.md | **只写全局**；值按 schema 类型解析 |
| 配置 | `omp config reset <key>` | docs/settings.md | 从 config.yml 移除该键 |
| 配置 | `omp config set tools.approval '{"bash":"prompt"}'` | docs/settings.md | record 类型要 JSON 对象 |
| 配置 | `omp config set tools.approvalKeys strict` | docs/settings.md | 严格审批按键 |
| 配置 | `omp config set plan.defaultOnStartup true` | docs/settings.md | 启动进 plan 模式 |
| 配置 | `omp config set magicKeywords.enabled false` | docs/magic-keywords.md | 关掉全部 magic keyword |
| 配置 | `omp config set magicKeywords.workflow false` | docs/magic-keywords.md | **`workflowz` 的键名是 `workflow` 不是 `workflowz`** |
| 配置 | `omp config set prewalk.enabled true` | docs/prewalk.md | 开 prewalk |
| 配置 | `omp config set memory.backend local` | docs/memory.md | 选 memory 后端 |
| 配置 | `omp config set autolearn.enabled true` | docs/memory.md | 打开 `learn` 工具 |
| 配置 | `omp config set goal.enabled true` | cli-reference#launch | `--goal` 的前提 |
| 配置 | `omp config set tui.motion none` | docs/settings.md | 关动效（SSH 慢链路友好） |
| 配置 | `omp config set startup.showSplash true` | docs/settings.md | 打开首启动画 |
| 配置 | `omp config set compaction.enabled false` | docs/settings.md | 官方示例 |
| 配置 | `omp config set defaultThinkingLevel medium` | docs/settings.md | 官方示例 |
| 配置 | `omp config reset steeringMode` | docs/settings.md | 官方示例；恢复默认 |
| 环境 | `OMP_PROFILE` | docs/environment-variables.md | 规范化 profile 选择器；**即使显式为空也赢** |
| 环境 | `PI_PROFILE` | docs/environment-variables.md | legacy 兜底，仅当 `OMP_PROFILE` 未定义时用 |
| 环境 | `PI_CONFIG_DIR` | docs/environment-variables.md | home 下配置根目录名，默认 `.omp` |
| 环境 | `PI_CODING_AGENT_DIR` | docs/environment-variables.md | 完整 agent 目录覆盖，**仅默认 profile 生效** |
| 环境 | `PI_CONFIG_FILES` | docs/environment-variables.md | overlay path-list（Unix `:`，Windows `;`），先于 `--config` 加载 |
| 环境 | `PI_SMOL_MODEL` / `PI_SLOW_MODEL` / `PI_PLAN_MODEL` | docs/environment-variables.md | 角色模型的一次性覆盖；CLI 同名 flag 优先 |
| 环境 | `PI_NO_TITLE` | docs/environment-variables.md | 任意非空值即关标题生成 |
| 环境 | `PI_MOTION` | docs/environment-variables.md | `full`/`reduced`/`none` |
| 环境 | `PI_SPINNER_INTERVAL` | docs/environment-variables.md | spinner 间隔 ms，`0`=静态 |
| 环境 | `PI_MAX_FPS` | docs/environment-variables.md | 重绘帧率上限 1–120 |
| 环境 | `PI_NO_PTY` | docs/environment-variables.md | `1` 时禁用 bash 的 PTY 路径 |
| 环境 | `PI_EDIT_VARIANT` | docs/environment-variables.md | `patch`/`replace`/`hashline`/`apply_patch`/`sloppy`；非法值（含 `auto`）忽略 |
| 环境 | `PI_BASH_NO_LOGIN` | docs/environment-variables.md | 非空则用 `-c` 而非 `-l -c`；PowerShell 加 `-NoProfile` |
| 环境 | `PI_INTENT_TRACING` | docs/environment-variables.md | 工具 intent 元数据开关 |
| 环境 | `OMP_MCP_TIMEOUT_MS` | docs/environment-variables.md | MCP 请求超时，默认 `30000`；`0`=无限等 |
| 环境 | `OMP_MCP_STARTUP_TIMEOUT_MS` | docs/environment-variables.md | MCP 发现窗口，默认 `250` |
| 环境 | `OMP_MCP_REQUIRE_READY` | docs/environment-variables.md | `1` 时 print 模式 MCP 未就绪即退出码 1 |
| 环境 | `OMP_SKIP_SETUP` | docs/environment-variables.md | 非空（除 `0`/`false`/`no`）跳过自动 setup 场景 |
| 环境 | 布尔解析约定 | docs/environment-variables.md | 空=未设置；`1`/`y`/`true`/`yes`/`on`（全小写或全大写）=true；其它文本=false |
| 上下文 | `<最近的非空祖先>/.omp/AGENTS.md` | docs/context-files.md | 项目上下文；**最近的非空 `.omp/` 独占发现，不再往上找** |
| 上下文 | `~/.omp/agent/AGENTS.md` | docs/context-files.md | 用户上下文；**task 子代理拿不到** |
| 上下文 | `<最近的非空祖先>/.omp/RULES.md` | docs/context-files.md | 粘性规则（每次请求都带）；**子代理会拿到** |
| 上下文 | `AGENTS.md` / `CLAUDE.md`（独立文件） | docs/context-files.md | 由 `agents-md` / `claude-md` provider 发现，向上 walk 到仓库根 |
| 上下文 | `.claude/CLAUDE.md` | docs/context-files.md | `claude` provider；**不做祖先 walk-up** |
| 上下文 | `.agent/AGENTS.md`、`.agents/AGENTS.md` | docs/context-files.md | `agents` provider |
| 上下文 | `contextFiles.extra: [AGENTS.local.md]` | docs/context-files.md | 额外文件名（**不是路径**；不得写 `../x.md`；不得重复内置名） |
| 上下文 | 空 `.omp/` 目录与空文件不贡献内容 | docs/context-files.md | 发现规则 |
| 按键 | `~/.omp/agent/keybindings.yml` | docs/keybindings.md | remap 文件；**不在 `config.yml` 里，也没有嵌套 keybindings 对象** |
| 按键 | `app.model.cycleForward: Ctrl+P` | docs/keybindings.md | 正向轮换角色模型 |
| 按键 | `app.model.cycleBackward: Shift+Ctrl+P` | docs/keybindings.md | 反向轮换 |
| 按键 | `app.model.selectTemporary: Alt+P` | docs/keybindings.md | 临时选模型 |
| 按键 | `app.model.select: Alt+M` | docs/keybindings.md | 打开模型选择器 |
| 按键 | `app.plan.toggle: Alt+Shift+P` | docs/keybindings.md | 切换 plan 模式 |
| 按键 | `app.history.search: Ctrl+R` | docs/keybindings.md | 搜 prompt 历史 |
| 按键 | `app.tools.expand: Ctrl+O` | docs/keybindings.md | 展开工具输出 |
| 按键 | `app.approval.approve: Ctrl+Enter` / `Ctrl+Q` | docs/keybindings.md | 直接批准；`Esc` 拒绝 |
| 按键 | `app.thinking.toggle: Ctrl+T` / `app.thinking.cycle: Shift+Tab` | docs/keybindings.md | thinking 可见性 / 档位 |
| 按键 | `app.retry: F5` / `Alt+R` | docs/keybindings.md | 重试失败回合 |
| 按键 | `app.history.search: []` | docs/keybindings.md | 空数组 = **禁用**该动作 |
| 按键 | `/hotkeys` | docs/keybindings.md | 会话内看内置快捷键 |
| 压缩 | `/compact [instructions]` | docs/compaction.md | 手动压缩 |
| 压缩 | `/compact <mode>` | docs/compaction.md | 固定该模式的链 |
| 压缩 | `/shake` | docs/compaction.md | 本地机械裁剪，不发模型请求 |
| 压缩 | `/handoff` | docs/compaction.md | 交接文档 |
| 压缩 | `compaction.methodOrder` | docs/compaction.md | 方法链（`remote`/`handoff`/`soft`/`shake`/`snapcompact`） |
| 压缩 | `compaction.idleThresholdTokens` / `compaction.idleTimeoutSeconds` | docs/compaction.md | 空闲压缩触发 |
| 压缩 | `compaction.midTurnEnabled` | docs/compaction.md | 中途阈值维护 |
| 压缩 | `branchSummary.enabled` | docs/compaction.md | `/tree` 分支摘要 |

## 八、扩展生态（L6）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| 扩展 | `~/.omp/agent/extensions/*.ts` | docs/extension-loading.md | 用户扩展目录；profile 下为 `~/.omp/profiles/<name>/agent/extensions` |
| 扩展 | `<cwd>/.omp/extensions/` | docs/extension-loading.md | 项目扩展目录；**不向上 walk 祖先** |
| 扩展 | `.omp/hooks/pre/*.ts`、`.omp/hooks/post/*.ts` | docs/hooks.md | hook 发现位置（`pre/`/`post/` 布局必需） |
| 扩展 | `~/.omp/agent/hooks/pre/*.ts`、`.../post/*.ts` | docs/hooks.md | 用户级 hook |
| 扩展 | `import type { ExtensionAPI } from "@oh-my-pi/pi-coding-agent"` | docs/extensions.md | 宿主 API 从包根导入 |
| 扩展 | `@oh-my-pi/pi-tui` | docs/extensions.md | **已不存在**；导入它的扩展加载不了 |
| 扩展 | `pi.registerTool({...})` | docs/extensions.md | 注册模型可调用工具 |
| 扩展 | `pi.registerCommand("name", { description, handler })` | docs/extensions.md | 注册斜杠命令；handler 签名 `(args, ctx)` |
| 扩展 | `pi.on("tool_call", handler)` | docs/extensions.md | 事件拦截；可返回 `{ block: true, reason }` |
| 扩展 | `pi.sendMessage` / `pi.sendUserMessage` / `pi.appendEntry` | docs/extensions.md | 会话动作；**加载阶段调用会抛 `ExtensionRuntimeNotInitializedError`** |
| 扩展 | `pi.setActiveTools(...)` | docs/extensions.md | 工厂执行期间不可用，`session_start` 起可用 |
| 插件 | `omp plugin marketplace add <source>` | docs/marketplace.md | 加市场源；支持 `owner/repo`、`*.json` URL、git URL、本地目录 |
| 插件 | `omp plugin marketplace list\|update [name]\|remove <name>` | docs/marketplace.md | 管理市场 |
| 插件 | `omp plugin install [--dry-run] [--force] [--scope user\|project] name@marketplace` | docs/marketplace.md | 安装 |
| 插件 | `omp plugin uninstall [--dry-run] [--scope user\|project] name@marketplace` | docs/marketplace.md | 卸载 |
| 插件 | `omp plugin upgrade [--dry-run] [--scope user\|project] [name@marketplace]` | docs/marketplace.md | 升级；**指名插件强制重装** |
| 插件 | `omp plugin enable\|disable [--scope user\|project] name@marketplace` | docs/marketplace.md | 启停 |
| 插件 | `omp plugin list` | docs/marketplace.md | 列出插件 |
| 插件 | `omp plugin discover [marketplace]` | docs/marketplace.md | 浏览可装插件 |
| 插件 | `/marketplace` （无参） | docs/marketplace.md | 打开交互式插件浏览器 |
| 插件 | `/marketplace add\|remove\|update\|list` | docs/marketplace.md | 市场管理 |
| 插件 | `/marketplace discover\|install\|uninstall\|installed\|upgrade` | docs/marketplace.md | 插件操作 |
| 插件 | `/plugins list\|enable\|disable` | docs/marketplace.md | npm/link 与 marketplace 插件 |
| 插件 | `/reload` / `/reload keep` | docs/marketplace.md | 刷新发现；`keep` 保留 warm prompt cache |
| 插件 | `.omp-plugin/marketplace.json` | docs/marketplace.md | catalog **首选**路径 |
| 插件 | `.claude-plugin/marketplace.json` | docs/marketplace.md | Claude Code 兼容兜底 |
| 插件 | 插件标识 `name@marketplace` | docs/marketplace.md | 如 `code-review@claude-plugins-official` |
| 插件 | user 作用域 `~/.omp/plugins/installed_plugins.json` | docs/marketplace.md | 默认作用域 |
| 插件 | project 作用域 `.omp/plugins/installed_plugins.json` | docs/marketplace.md | 启用时**遮蔽**同名 user 安装 |
| 工具 | `~/.omp/agent/tools/*.ts` | docs/custom-tools.md | 自定义工具目录；profile 感知 |
| 工具 | `.omp/tools/` | docs/custom-tools.md | 项目工具目录 |
| 工具 | `pi.zod.object({...})` / `pi.arktype` / `pi.typebox` | docs/custom-tools.md | 参数 schema 构建器（omptype 的兼容层） |
| MCP | `.omp/mcp.json` | docs/mcp-config.md | **项目级原生首选** |
| MCP | `~/.omp/agent/mcp.json` | docs/mcp-config.md | 用户级；profile 下 `~/.omp/profiles/<name>/agent/mcp.json` |
| MCP | `mcp.json` / `.mcp.json`（项目根） | docs/mcp-config.md | 兼容兜底 |
| MCP | `<cwd>/.claude/.mcp.json` / `<cwd>/.claude/mcp.json` | docs/mcp-config.md | 从 Claude Code 导入 |
| MCP | `<cwd>/.codex/config.toml` 的 `[mcp_servers.*]` | docs/mcp-config.md | 从 Codex 导入 |
| MCP | `opencode.json` / `opencode.jsonc` 的 `mcp` map | docs/mcp-config.md | 从 OpenCode 导入，支持 `{env:}`/`{file:}` |
| MCP | `{"mcpServers": {...}, "disabledServers": [...]}` | docs/mcp-config.md | 文件形状 |
| MCP | `/mcp add\|list\|enable\|disable\|reload\|test\|reconnect\|reauth` | docs/mcp-config.md | 斜杠命令 |
| MCP | `mcp.startupTimeoutMs`（默认 `250`） | docs/mcp-runtime-lifecycle.md | 启动窗口 |
| MCP | `mcp.enableProjectConfig: false` | docs/mcp-config.md | 关掉项目级 MCP 配置 |
| MCP | `mcp.notifications` | docs/mcp-runtime-lifecycle.md | 打开资源订阅 |
| Memory | `memory.backend: off\|local\|hindsight\|mnemopi\|sharpshooter` | docs/memory.md | 五种后端，**默认 off** |
| Memory | `memory://root` | docs/memory.md | 启动注入的紧凑摘要；**仅 `local` 后端有效** |
| Memory | `memory://root/MEMORY.md` | docs/memory.md | 完整长期记忆文档 |
| Memory | `memory://root/learned.md` | docs/memory.md | `learn` 捕获的教训 |
| Memory | `memory://root/skills/<name>/SKILL.md` | docs/memory.md | 生成的 skill playbook |
| Memory | `memory://<memory-id>` | docs/memory.md | 完整 Mnemopi 记忆行；仅 `mnemopi` |
| Memory | `/memory view\|stats\|diagnose\|queue\|sync\|clear\|reset\|enqueue\|rebuild` | docs/memory.md | 斜杠命令 |
| Memory | `autolearn.enabled: true` | docs/memory.md | 打开 `learn` 工具 |
| Memory | `~/.omp/agent/managed-skills` | docs/memory.md | `learn`/`manage_skill` 生成的受管 skill |
| 子代理 | `~/.omp/agent/agents/*.md` | docs/task-agent-discovery.md | 用户级 task agent 定义 |
| 子代理 | `.omp/agents/*.md` | docs/task-agent-discovery.md | 项目级 task agent 定义 |
| 子代理 | `.claude/agents`、`.codex/agents` | docs/task-agent-discovery.md | **故意跳过**（frontmatter 不是 omp 契约） |
| 子代理 | 内置 `task` / `sonic` | docs/task-agent-discovery.md | 编译进二进制 |
| 子代理 | `Alt+A` | docs/agent-hub.md | 打开 Agent Hub（`app.agents.hub`） |
| 子代理 | `Ctrl+S` | docs/agent-hub.md | legacy `app.session.observe`，同一个 Hub |
| 子代理 | Hub 内 `t` / `/` | docs/agent-hub.md | 切父子树 / 搜索 |
| 子代理 | `task.agentPrewalk` / `task.agentAdvisor` | docs/task-agent-discovery.md | 按 agent 配 prewalk / advisor |
| 子代理 | `task.agentModelOverrides.sonic` / `.task` | docs/vibe-mode.md | 覆盖内置 agent 的模型 |

## 九、进阶工作流（L7）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| prewalk | `prewalk.enabled: true` | docs/prewalk.md | 默认关闭 |
| prewalk | `prewalk.from`（默认 `@default`） | docs/prewalk.md | 规划模型 |
| prewalk | `prewalk.into`（默认 `@smol`） | docs/prewalk.md | 交接目标 |
| prewalk | `/prewalk restart` | docs/prewalk.md | 回到规划模型 |
| magic | `ultrathink` | docs/magic-keywords.md | 谨慎多步推理通知 + 最高推理强度 |
| magic | `chillax` | docs/magic-keywords.md | 简短推理通知 + 降到最低档 |
| magic | `orchestrate` | docs/magic-keywords.md | 多 agent 编排契约；**需要 `task` 启用** |
| magic | `workflowz` | docs/magic-keywords.md | 确定性多子代理工作流；**需要 `eval` 与 `task` 都启用** |
| magic | `jevify` | docs/magic-keywords.md | 批量分类契约（`eval` 的 `judge()`）；**需要 `eval` 启用** |
| magic | 关键词必须**精确小写且独立成词** | docs/magic-keywords.md | `Ultrathink` 不触发；`orchestrated`/`orchestrate.ts`/`orchestrate()` 都不触发 |
| magic | 围栏代码块/行内代码/HTML 注释内不匹配 | docs/magic-keywords.md | 匹配基于展开后的 prompt |
| RPC | `omp --mode rpc` | docs/rpc.md | 启动 RPC 服务器 |
| RPC | `omp --mode rpc-ui` | docs/rpc.md | 带工具 UI |
| RPC | `omp --mode rpc --no-ui` | docs/rpc.md | 宿主没有工具 UI 面时用 |
| RPC | ready 帧 `{"type":"ready","protocolVersion":1,"supportedProtocolVersions":[1,2],"maxFrameBytes":1048576,"maxReassembledFrameBytes":67108864,"supportsBashExcludeFromContext":true}` | docs/rpc.md | v2 客户端应立刻 `negotiate_protocol` |
| RPC | RPC 模式拒绝 `@file` 参数 | docs/rpc.md | 附件不能走 CLI 参数 |
| RPC | RPC 模式自动设 `PI_NO_TITLE=1`；`rpc-ui` 另设 `PI_NO_PTY=1` | docs/rpc.md | 省一次模型调用 |
| RPC | 启动 resume 失败 → notice + **退出码 1**，无 ready 帧 | docs/rpc.md | fail closed；`--model` 可跳过检查 |
| RPC | `{"id":"1","type":"open_session",...}` | docs/rpc.md | 会话打开命令（结构见 rpc.md） |
| 移动端 | `/collab` | 实测:omp-ios-clients-2026-11-14.md | 生成 `https://my.omp.sh/#<roomId>.<key>` + 二维码；E2EE |
| 移动端 | `omp acp` | cli-reference#subcommands | T3 Code 等走 ACP；**omp 不在官方 ACP Registry** |
| 移动端 | ompanion 要求目标机 omp ≥ **18.3.1** | 实测:omp-ios-clients-2026-11-14.md | 纯 SSH，目标机零 daemon |
| 移动端 | Paseo 走 omp `--mode rpc-ui` | 实测:omp-mobile-harness-comparison-2026-11-16.md | omp 是原生一等 provider；文档站 supported-providers 页未列 omp |
| omptype | `import { type } from "@oh-my-pi/omptype"` | docs/omptype-guide.md | 内部 schema 校验库（ArkType 兼容） |
| omptype | `out instanceof type.errors` → `out.summary` | docs/omptype-guide.md | 错误判定与摘要 |
| omptype | omptype = 带 `.toJsonSchema` 与 `.assert` 的可调用函数；JSON Schema = 普通对象 | docs/omptype-guide.md | 检测契约 |
| omptype | **禁止**用 `.allows()` 做工具校验 | docs/omptype-guide.md | 会跳过 morphs/defaults/pipes |

---

## 十、冲突点（本地 CLI 参考 vs 上游 / CURRICULUM）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| ⚠️冲突 | `--wait-async` 语义 | cli-reference#headless vs docs/cli-reference.md | **本地**：print 模式默认单发，答完即 dispose session 并**取消**后台任务，`--wait-async`（或 `async.printWake: true`）才等待。**上游最新**：print/json 默认就**保持运行**等待后台命令与后台子代理，`async.printWake: false` 才提前返回，`--wait-async` 是恢复默认行为。**本教程按本地参考叙述**；实操以本机 `--help` 为准 |
| ⚠️冲突 | npm 包名 | CURRICULUM.md vs README.md | CURRICULUM 写「npm 包 `oh-my-pi`」；**上游真实包名是 `@oh-my-pi/pi-coding-agent`**（`bun install -g @oh-my-pi/pi-coding-agent`）。`omp install` 是装**扩展包**的子命令，与装 CLI 无关 |
| ⚠️冲突 | 本地参考未收录的上游旗标 | docs/cli-reference.md | 上游比本地（2026-11-18）多出：`--untrusted-project`、`--session-id <uuid>`、`--from-agy`、`--preset <name>`、`--no-judge`、`--no-spotlight`、`--offline`、`--output-schema <json\|path>`、`--output-schema-mode <mode>`、`--prepaint <mode>`、`--skill <path>`、`--only-mcp <names>`、`--agent-name <name>`。本地参考是上游的**真子集**（无一条本地独有旗标）。按规则以本地为准，故正文**不主推**这些旗标 |
| ⚠️冲突 | 子命令集合 | cli-reference#subcommands vs docs/cli-reference.md | 上游多出 `debug`、`wm-bench`、`size-bench` 三个（开发/基准用途）；本地未收录。正文只列本地收录的子命令 |
| ⚠️冲突 | `--allow-home` 语义补充 | docs/cli-reference.md | 上游额外说明：`--untrusted-project` 会让相对 `--config` / `--extension` 路径**相对 agent 目录**解析，建议用绝对路径 |

## 十一、未验证 / 不确定清单（验收重点）

| 类别 | 精确用法 | 出处 | 备注 |
|---|---|---|---|
| ⚠️未验证 | omp 二进制在 iSH（Alpine aarch64）内的**实际启动** | 实测:omp-ios-clients-2026-11-14.md | **本次实测未跑通** —— 网络下载 218 MB 反复超时，验证未完成。官方有 `omp-linux-musl-arm64` 包，但包体约 **236 MB**，iSH 的 syscall 翻译对重型二进制不友好。**建议当实验看待，别指望生产可用** |
| ⚠️未验证 | `apk add libstdc++ libgcc` 之后 omp 能否在 iSH 内正常跑起来 | README.md + 作者实测 | 官方 README 明确要求 Alpine 先装这两个库；但「装完就能跑」这一步**未在本机验证** |
| ⚠️未验证 | `omp config set goal.enabled true` 的键路径 | cli-reference#launch + docs/rpc.md | 多处文档提到 `goal.enabled` 这个开关名，但 `docs/settings.md` 的设置目录里**没有展开这一行**，未能确认它一定是 `omp config set` 可写的完整 schema 路径。**建议实机跑一次 `omp config set goal.enabled true` 验证** |
| ⚠️未验证 | `omp config set autolearn.enabled true` / `omp config set memory.backend local` | docs/memory.md | YAML 键名有出处（`memory.md` 的 yaml 示例），但**未实机验证 `omp config set` 对这两个键的接受度** |
| ⚠️未验证 | 扩展与自定义工具示例代码能否在真实 omp 中加载 | docs/extensions.md / docs/custom-tools.md | 示例已对齐上游文档中的真实 API 形状（`pi.registerCommand(name, {description, handler})`、`pi.zod.object`、`pi.exec`），但**未在真机跑通** |
| ⚠️未验证 | `omp --mode rpc` 的 `open_session` 帧完整字段 | docs/rpc.md | 上游文档给出的是完整协议表，本卡只摘了 ready 帧与一条示例帧，**具体字段需查 `docs/rpc.md` 原文** |
| ⚠️未验证 | 「omp ≈ 42k★」 | CURRICULUM.md | 作者实测文档 2026-11-14 记为 **38.9k**。正文写「约 40k」，未采信 42k |
| ⚠️不确定 | `omp plugin upgrade` 对「未指名插件」与「指名插件」的行为差异 | docs/marketplace.md | 上游写明：指名插件**总是重装**（可能是升级/重装/降级）；`upgrade --dry-run` 不带 id 时列出每个过期插件的 `from -> to`。语义细节以实机为准 |
| ⚠️不确定 | `tools.approval` 与 `tools.approval.bash` 的 pattern 规则（`bash.patterns`） | docs/approval-mode.md | 上游有 `bash.patterns` 的 segment/chain 规则与 `tools.approval.bash` 策略，规则很细。正文只写了「用 `tools.approval.bash` 策略拦命令文本」，**未展开 pattern 语法** |
| ⚠️不确定 | `omp --session-id <uuid>` / `--from-agy` / `--preset` 等上游独有旗标 | docs/cli-reference.md | 本地参考未收录，正文未主推。若实机版本较新可用，需重新核对本地参考 |

---

## 附：正文与事实卡对照

- `docs/01-安装与第一课.md` → 第一节（安装与 CLI 基础）+ 第十节冲突/未验证
- `docs/02-会话与模型.md` → 第二节（启动、路由、参数解析）+ 第三节（模型与推理）+ 第四节（会话生命周期）
- `docs/03-工具审批与配置.md` → 第五节（工具与审批）+ 第六节（plan / 输出模式）+ 第七节（配置、上下文、按键、压缩）
- `docs/04-扩展与进阶工作流.md` → 第八节（扩展生态）+ 第九节（进阶工作流）
