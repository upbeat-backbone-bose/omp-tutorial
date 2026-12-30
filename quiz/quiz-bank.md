# omp (oh-my-pi) 入门题库 · 可读版

版本 1.0（更新于 2026-12-30）｜共 84 题 ｜ 权威副本：`quiz-bank.json`

> 答案在下表里是**故意给出来的**——这份文件用于复习与讲评，不是考试卷。> 真考请用 `python3 tools/omp-quiz.py start --level L1` 或网页控制台。

## L1 认识与安装

对应章节：`docs/01-安装与第一课.md`｜考点：定位/安装方式/Alpine-iSH 注意事项/旗标｜共 11 题

### L1-001（单选｜难度 1｜标签 install, cli-basics）

**安装 omp 之后，在 shell 里敲的可执行命令名是什么？**

- A. omp
- B. oh-my-pi
- C. pi
- D. omp-agent

> **答案：A** — CLI 入口就叫 `omp`（`omp --help` / `omp --version`）。仓库名和 npm 包名带 oh-my-pi，但可执行文件只有 `omp`；`pi` 是它上游 Pi 的名字，不是 omp 的命令名。
>
> 出处：`docs/cli-reference.md`

### L1-002（单选｜难度 1｜标签 install, alpine, iSH）

**在 Alpine（含 iSH 的 Alpine 沙箱）上安装 omp 之前，必须先补哪两个系统库？**

- A. libstdc++ 与 libgcc
- B. libssl 与 libcrypto
- C. musl-dev 与 make
- D. curl 与 git

> **答案：A** — 上游 README 的 Alpine 提示原文：musl 预编译包动态链接 `libstdc++`/`libgcc`，stock Alpine 不带，必须先 `apk add libstdc++ libgcc`。顺序反了得到的是链接期缺 so 的报错，容易误判成网络问题。
>
> 出处：`README.md`

### L1-003（单选｜难度 2｜标签 install, npm）

**omp 的 npm / bun 全局包名是哪个？**

- A. @oh-my-pi/pi-coding-agent
- B. oh-my-pi
- C. @oh-my-pi/omp
- D. omp-cli

> **答案：A** — scoped 包名是 `@oh-my-pi/pi-coding-agent`（`bun install -g @oh-my-pi/pi-coding-agent`）。装 `oh-my-pi` 装不到 CLI；`omp-cli` 也不是它。
>
> 出处：`README.md`

### L1-004（单选｜难度 2｜标签 install, plugin, cli-basics）

**`omp install` 这个子命令是做什么的？**

- A. 安装扩展/插件包，不是安装 CLI 本身
- B. 安装 omp 本体
- C. 安装系统依赖
- D. 查看安装日志

> **答案：A** — `omp install` 属于插件管理面，装的是扩展包。装 CLI 本体要用 `curl -fsSL https://omp.sh/install | sh`（或 bun/npm/homebrew/nix/mise）。这两个 install 极易混。
>
> 出处：`docs/cli-reference.md`

### L1-005（单选｜难度 1｜标签 install）

**Linux / macOS 上官方推荐的安装命令是？**

- A. curl -fsSL https://omp.sh/install | sh
- B. npm install -g omp
- C. apt install oh-my-pi
- D. cargo install oh-my-pi

> **答案：A** — 安装脚本从 build.stencil.so 拉预编译二进制并校验 SHA-256。还可以 `--source` 用 bun 装，或 `--binary --ref v<version>` 钉版本。
>
> 出处：`README.md`

### L1-006（单选｜难度 2｜标签 config, install）

**omp 的会话、设置、凭据、缓存默认存放在哪个目录？**

- A. ~/.omp（PI_CONFIG_DIR 可改）
- B. ~/.config/omp
- C. ~/.oh-my-pi
- D. ~/Library/omp

> **答案：A** — 状态根目录是 `~/.omp`（`$PI_CONFIG_DIR` 可改；另有 `$XDG_*_HOME/omp` 需 `omp config init-xdg`）。macOS 用 `~/Library` 那套是别的工具的规矩，omp 默认仍走 `~/.omp`。
>
> 出处：`README.md`

### L1-007（单选｜难度 3｜标签 install, uninstall）

**想把 omp 连同 ~/.omp 里的状态一起彻底删掉，应该？**

- A. curl -fsSL https://omp.sh/install | sh -s -- --uninstall --purge
- B. rm -rf ~/.omp
- C. omp cleanup --all
- D. pip uninstall oh-my-pi

> **答案：A** — `--uninstall` 只移除安装物；加 `--purge` 才连状态一起删。注意 `curl … | sh` 不交互、不提示，**不会**自动删状态，必须显式 `--purge`。
>
> 出处：`README.md`

### L1-008（单选｜难度 1｜标签 project-background）

**关于 omp 的血统与维护方，下列说法正确的是？**

- A. Stencil Labs 维护，是 Mario Zechner 的 Pi（badlogic/pi-mono）的 fork
- B. Anthropic 官方出品
- C. OpenAI 官方出品
- D. 社区个人项目，无企业维护方

> **答案：A** — 上游 README 原话：Built by Stencil Labs · Fork of Pi by @mariozechner。许可证 MIT。
>
> 出处：`README.md`

### L1-009（单选｜难度 3｜标签 iSH, alpine, install）

**在 iSH（Alpine aarch64 沙箱）里运行 omp 二进制的现状，正确描述是？**

- A. 官方有 omp-linux-musl-arm64 包（约 236MB），但本机实测未跑通启动验证，属实验性质
- B. 官方不支持 Alpine，装了必然崩溃
- C. 已在 iSH 生产验证通过，可放心使用
- D. iSH 里只能用 npm 版本

> **答案：A** — 上游有 musl-arm64 预编译包；作者实测记录：包体约 236MB，iSH 的 syscall 翻译对重型二进制不友好，下载 218MB 反复超时，**验证未完成**。所以是「能装但未验证」，不是「跑通」也不是「必然崩」。
>
> 出处：`作者 2026-11 iSH 实测记录`

### L1-010（多选｜难度 2｜标签 install, npm, nix）

**以下哪些是 omp 官方 README 给出的**安装途径**？**

- A. curl -fsSL https://omp.sh/install | sh
- B. bun install -g @oh-my-pi/pi-coding-agent
- C. brew install can1357/tap/omp
- D. apt-get install oh-my-pi

> **答案：A, B, C** — 官方支持安装脚本、bun/npm（scoped 包）、Homebrew tap（can1357/tap/omp）、Nix（`nix profile add github:can1357/oh-my-pi/nix-release`）、mise 等。`apt-get install oh-my-pi` 不存在——Debian/Ubuntu 官方渠道没有这个包。
⚠️ **本题只有 3 个正确项**：官方 README 给的是安装脚本 / bun·npm / Homebrew / Nix / mise 这一族；`apt-get` / `pip` / `cargo` 都不是官方渠道（详见 docs/01 §1.3b「不存在的安装渠道」）。
>
> 出处：`README.md`

### L1-011（多选｜难度 2｜标签 install, npm, pitfall）

**以下哪些安装渠道**官方并不提供**（敲了只会白折腾）？**

- A. apt-get install oh-my-pi
- B. npm install -g oh-my-pi
- C. cargo install oh-my-pi
- D. curl -fsSL https://omp.sh/install | sh

> **答案：A, B, C** — Debian/Ubuntu 官方渠道没有这个包；npm 包名是 scoped 的 `@oh-my-pi/pi-coding-agent`；项目虽是 Rust 但没发到 crates.io。而官方安装脚本是真实存在的渠道。见 docs/01 §1.3b。
>
> 出处：`README.md`

## L2 首次会话与模型

对应章节：`docs/02-会话与模型.md`｜考点：launch 路由/print 模式/模型与角色/思考档位｜共 14 题

### L2-001（单选｜难度 1｜标签 launch, routing, cli-basics）

**执行 `omp "fix the build"` 会发生什么？**

- A. 启动一个交互会话，把这句话作为首条消息发给模型
- B. 把 "fix" 当成子命令，剩下报错
- C. 打印帮助信息
- D. 进入插件市场

> **答案：A** — 当第一个位置参数**不是**注册的子命令时，omp 走默认的 `launch` 命令，把它当会话初始消息。所以 `omp "fix the build"` 是正常起会话，`omp models` 才是跑子命令。
⚠️ **排除法**：只有 `omp models` 这种**注册子命令**才会分流；"fix the build" 不是子命令 → 当提示词走 launch（见 docs/02 §2.2b）。
>
> 出处：`docs/cli-reference.md#launch`

### L2-002（单选｜难度 3｜标签 routing, cli-basics, cwd）

**执行 `omp --cwd /some/dir update` 时，`--cwd` 会怎样？**

- A. 被剥离，不生效——launch 专属 flag 出现在其它子命令前只会被丢弃
- B. 生效，update 在 /some/dir 里跑
- C. 报错说 flag 与子命令冲突
- D. 让 update 进入交互模式

> **答案：A** — 注册子命令可以跟在 launch flag 后面，但**只属于 launch 的 flag 在其它子命令前会被剥离而不是应用**。`--cwd` 就是 launch-only flag，所以它被丢掉。
⚠️ **排除法**：`--cwd` 是 launch-only 旗标，出现在子命令前会被剥离；真正在子命令路由前就生效的是 `--profile`（见 docs/02 §2.2b）。
>
> 出处：`docs/cli-reference.md#launch`

### L2-003（单选｜难度 2｜标签 cli-basics, quoting）

**命令里写了 `--` 之后的内容会被怎么解释？**

- A. 全部当字面消息文本，即使看起来像 flag
- B. 当作未知 flag 并报错
- C. 被丢弃
- D. 当作子命令名

> **答案：A** — `--` 结束 flag 解析，其后内容一律是字面消息文本。写 `omp -p "--help"` 时想表达的正是「让模型看到 --help 这个字符串」。
⚠️ **排除法**：`--` 之后没有旗标解析，只有字面文本；想让模型看到 `--help` 字样就得写 `omp -p "--help"`（见 docs/02 §2.2b）。
>
> 出处：`docs/cli-reference.md#launch`

### L2-004（多选｜难度 2｜标签 stdin, attachments, launch）

**关于 stdin 与附件，下列说法正确的有哪些？**

- A. 非 TTY 的 stdin 会被自动读到 EOF 当作提示词文本，不需要加 `-` 标记
- B. `@<path>` 前缀可以把文件或图片附加到初始消息
- C. stdin 文本、文本附件和第一个位置消息会合并成初始提示词
- D. 想用 stdin 传提示词必须加 `-` 前缀

> **答案：A, B, C** — 官方原文：非 TTY stdin 自动读到 EOF 作为提示词文本，**不要**加 `-` 标记；`@path` 附加文件/图片；stdin 文本 + 附件 + 第一个位置消息合并为初始提示词，其余位置消息作为后续轮次发送。`必须加 -` 是常见误解。
⚠️ **不该选的是 D**：官方明确「不要**加** `-` 标记」——非 TTY stdin 自动读到 EOF 当提示词。多选题先逐项排除，再数勾选个数（见 docs/02 §2.2b、§2.4）。
>
> 出处：`docs/cli-reference.md#launch`

### L2-005（单选｜难度 2｜标签 model, providers）

**下列哪种模型指定方式**一定**匹配得上？**

- A. `--model openai/gpt-5.2`（带 provider 时 id 必须完全精确）
- B. `--model gpt-5.2`（带 provider 前缀省略）
- C. `--model provider/gpt`
- D. `--model gpt5.2`（去掉横线）

> **答案：A** — 不带 provider 时是模糊匹配（`opus`、`gpt-5.2` 都能命中）；**一旦带上 provider，id 必须完全精确**，`openai/gpt-5.2` 才对，写成 `gpt-5.2` 反而匹配不上。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L2-006（单选｜难度 2｜标签 model, providers, legacy）

**`--provider` 这个 flag 现在的定位是？**

- A. 已属 legacy，新写法一律用 `--model`
- B. 唯一的模型选择方式
- C. 仅用于设置 API key
- D. 只在 print 模式下可用

> **答案：A** — CLI 参考明确标注 `--provider`（legacy；prefer `--model`）。新脚本请用 `--model`，避免 provider 前缀带来的精确匹配坑。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L2-007（多选｜难度 1｜标签 thinking, model）

**以下哪些是 `--thinking` 的合法取值？**

- A. off
- B. minimal
- C. high
- D. max
- E. verbose
- F. turbo

> **答案：A, B, C, D** — 合法档位：`off`、`minimal`、`low`、`medium`、`high`、`xhigh`、`max`、`auto`。`verbose` / `turbo` 不是它的取值（`auto` 才是自动档）。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L2-008（多选｜难度 3｜标签 thinking, print-mode, risk）

**关于思考块（thinking）的显示控制，正确的有哪些？**

- A. `--hide-thinking` 只隐藏 TUI 里的思考块显示，不关闭模型思考
- B. `--print-thoughts` 让 print 模式的文本输出包含思考块
- C. `--hide-thinking` 会让模型停止推理
- D. `--external-thinking` 用私有草稿本并可能触发供应商的安全判定

> **答案：A, B, D** — `--hide-thinking` 纯显示层；`--print-thoughts` 影响 print 模式文本；`--external-thinking` 官方标注「use at your own risk: providers have flagged this request shape as abuse」。**隐藏显示 ≠ 关闭思考**，这是高频误解。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L2-009（单选｜难度 3｜标签 print-mode, cost, exit-code, ci）

**print 模式下运行触发了 `--max-cost` 预算闸门，进程退出码是什么？**

- A. 3（提示走 stderr，JSON 模式下是 cost-gate notice，且不打印答案）
- B. 0（当作正常完成）
- C. 1
- D. 2

> **答案：A** — 官方原文：被 `--max-cost` 停下的运行退出码是 **3**；提示信息走 stderr（JSON 模式下为 `cost-gate` notice），不会打印答案。CI 里可以用退出码区分「预算耗尽」和「正常完成」。
>
> 出处：`docs/cli-reference.md#headless--print-mode`

### L2-010（单选｜难度 3｜标签 print-mode, async, background-jobs）

**print 模式（`omp -p`）默认对会话做什么？**

- A. 一次性执行完即处置会话，模型异步起的后台任务会被取消
- B. 一直挂着等所有后台任务结束
- C. 自动转成持久会话可继续 --continue
- D. 把结果写进 ~/.omp 并提示你 resume

> **答案：A** — print 模式默认单发：提示词处理完就处置会话，**连带取消**它起的后台任务（bash / task）。想等后台任务要用 `--wait-async`（或 `async.printWake: true`）。
>
> 出处：`docs/cli-reference.md#headless--print-mode`

### L2-011（单选｜难度 3｜标签 print-mode, plan-mode, ci）

**想 unattended（无人值守）地做「先规划再实施」，正确做法是？**

- A. 用 `--plan-yolo`
- B. 打开 `plan.defaultOnStartup` 配置项
- C. 加 `--thinking max`
- D. 用 `--mode json`

> **答案：A** — `plan.defaultOnStartup` 在 print 模式**被忽略**（没有 plan 审阅界面）。官方指引：无人值守的规划+实现请用 `--plan-yolo`——先只读规划、自动批准模型提案，再切到执行目标实施。
>
> 出处：`docs/cli-reference.md#headless--print-mode`

### L2-012（单选｜难度 3｜标签 routing, profile, cli-basics）

**下面哪个旗标即使出现在子命令前面，**仍然会生效**？**

- A. --profile
- B. --cwd
- C. --add-dir
- D. --thinking

> **答案：A** — 官方原文：其它 launch-only 旗标在子命令前会被剥离；而 `--profile` 在**子命令路由之前**就生效，所以 `omp --profile work config` 里的 config 读的是 work 这套配置。见 docs/02 §2.2b。
>
> 出处：`docs/cli-reference.md#launch`

### L2-013（多选｜难度 2｜标签 stdin, attachments, launch, print-mode）

**关于「提示词从哪来」，下列说法正确的有哪些？**

- A. stdin 文本、文本附件与第一个位置消息会合并成初始提示词
- B. 其余位置消息会作为后续轮次发送
- C. 非 TTY 的 stdin 需要加 `-` 标记才是提示词
- D. 管道输入且未指定 `--mode` 时会选择 print 模式

> **答案：A, B, D** — 官方原文：非 TTY stdin 自动读到 EOF 作为提示词文本，**不要**加 `-` 标记；stdin + 附件 + 第一个位置消息合并为初始提示词，其余位置消息作为后续轮次；管道输入且未给 `--mode` 时按 print 模式处理。见 docs/02 §2.2b、§2.4。
>
> 出处：`docs/cli-reference.md#launch`

### L2-014（多选｜难度 2｜标签 cli-basics, subcommand, pitfall）

**以下哪些**不是** omp 的子命令？**

- A. chat
- B. run
- C. go
- D. models
- E. update

> **答案：A, B, C** — omp 的子命令是注册表里的固定集合（含 `models`、`update`、`config`、`plugin`、`skills`、`worktree` 等 60 余个）。`chat`、`run`、`go` 是**臆想词**——想发起对话请直接 `omp "..."`（走默认 launch）。反向题怎么答：先回忆真实存在的子命令，再把剩下的挑出来。见 docs/01 §1.3b、docs/02 §2.2b。
>
> 出处：`docs/cli-reference.md#subcommands`

## L3 会话生命周期

对应章节：`docs/02-会话与模型.md`｜考点：continue/resume/restore/fork/导入/profile｜共 11 题

### L3-001（单选｜难度 1｜标签 session, resume）

**`omp --resume` 不带任何值时会怎样？**

- A. 打开会话选择器（picker）
- B. 报缺少参数错误
- C. 恢复最近一次会话
- D. 新建一个空会话

> **答案：A** — `--resume [id]` 的 id 可选：不给值时打开选择器，给值时按 ID 前缀或路径恢复。`--continue` 才是「恢复最近一次会话」那一个。
⚠️ **记忆锚点**：`--resume` 不给值 = **弹选择器**；`--continue` 才是「续最近一次」；`--restore` 多干一件事（接着上次崩溃没做完的活）。见 docs/02 §2.6b 矩阵。
>
> 出处：`docs/session-operations-export-share-fork-resume.md`

### L3-002（单选｜难度 2｜标签 session, restore, crash-recovery）

**`--restore` 与 `--resume` 的关键区别是？**

- A. `--restore` 在恢复会话后还会接着上次崩溃/被杀时没干完的活（中断的那一轮和它的子代理）
- B. `--restore` 只能恢复从未打开过的会话
- C. `--restore` 会导出成 HTML
- D. `--restore` 会自动新建分支会话

> **答案：A** — 官方原文：`--restore [value]` 的选取与打开方式完全同 `--resume`，但 TUI 起来后会**继续上次进程留下的未完成工作**（task/restore.ts）。若上一轮是正常结束、失败、被用户中断或已记录正常退出，则**什么都不继续**。`--restore` 仅交互式、不接受 prompt。
>
> 出处：`docs/session-operations-export-share-fork-resume.md#cli---restore`

### L3-003（多选｜难度 2｜标签 session, no-session, mutual-exclusion）

**哪些选项与 `--no-session`（不保存会话）**互斥**？**

- A. --continue
- B. --resume
- C. --fork
- D. --from-claude
- E. --restore

> **答案：A, B, C, D, E** — 官方原文：`--continue`、`--resume`、`--restore`、`--fork` 以及外部会话导入都**需要持久化**，不能配 `--no-session`；`--from-claude`/`--from-codex` 本身还要求持久化。
⚠️ **记忆锚点**：凡是要「读回以前会话」的旗标（continue / resume / restore / fork / 导入）**都需要持久化**，所以与 `--no-session` 天生互斥——是 5 个全选，不是 2 个。见 docs/02 §2.6b。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L3-004（单选｜难度 2｜标签 session, import, mutual-exclusion）

**`--from-claude` 和 `--from-codex` 能同时使用吗？**

- A. 不能，两者互斥；且不能与 `--continue`/`--resume`/`--fork` 组合
- B. 能，会依次导入两个会话
- C. 能，但必须同时加 `--no-session`
- D. 不能，只能用 `--from-claude`

> **答案：A** — 官方原文：`--from-claude` 与 `--from-codex` 互斥，且都不能与 `--continue`、`--resume`、`--fork` 组合。它们是「把别家会话搬进来」的一次性导入通道。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L3-005（单选｜难度 1｜标签 session, fork, export）

**`omp --fork <session>` 的作用是？**

- A. 把已有会话分叉成一个新会话
- B. 删除会话
- C. 把会话导出为 HTML
- D. 把会话同步到远端

> **答案：A** — `--fork <session>` 按 ID 前缀或路径把已保存会话分叉为新会话。导出是 `--export <session>`（输出 HTML 后退出）。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L3-006（单选｜难度 1｜标签 session, export, html）

**`omp --export <session>` 执行完会？**

- A. 把该会话文件导出成 HTML 并退出
- B. 在终端里以纯文本打印会话
- C. 生成 PDF 报告
- D. 把会话上传到 marketplace

> **答案：A** — `--export <session>` 把会话文件导出为 HTML 并退出，是分享/归档通道，不是打印。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L3-007（多选｜难度 2｜标签 profile, isolation, config）

**使用 `--profile <name>` 会把下面哪些东西隔离开？**

- A. 凭据（auth）
- B. 会话（sessions）
- C. 设置（settings）
- D. 缓存（caches）
- E. 当前工作目录的源码文件

> **答案：A, B, C, D** — 官方原文：profile 为 auth、sessions、settings、caches 提供隔离。**工作目录里的源码不受影响**——profile 换的是 omp 的状态，不是你的仓库。另外 `--profile` 在子命令路由**之前**生效，所以 `omp --profile work config` 里的 config 也读的是该 profile。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L3-008（单选｜难度 3｜标签 profile, alias, pitfall）

**单独执行 `omp --alias foo`（不带 `--profile`）会发生什么？**

- A. 不会切 profile；它需要配合 `--profile` 或 `OMP_PROFILE` 才能生成该 profile 的快捷命令
- B. 自动创建名为 foo 的新 profile
- C. 把当前 profile 重命名为 foo
- D. 报错：alias 与 profile 互斥

> **答案：A** — 官方原文：`--alias` **不是**选 profile 的开关——「`--alias <command>` does not select a profile by itself」；它要配合 `--profile` 使用，为该 profile 创建 shell 快捷方式。
>
> 出处：`docs/config-usage.md`

### L3-009（多选｜难度 2｜标签 cwd, workspace, add-dir）

**关于工作目录相关 flag，正确的有哪些？**

- A. `--cwd <dir>` 指定启动目录，会覆盖默认的启动 cwd
- B. `--add-dir <dir>` 可重复，把额外目录加入工作区
- C. `--add-dir` 可以重复传多次
- D. `--cwd` 可以重复传多次，最后一个生效

> **答案：A, B, C** — `--cwd <dir>` 覆盖启动目录；`--add-dir <dir>` 是 repeatable 的，用来把额外目录纳入工作区。`--cwd` 不是可重复选项。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L3-010（单选｜难度 3｜标签 session, restart, pitfall）

**会话被中断后执行 `/restart` 重启进程，下列说法正确的是？**

- A. 保留启动配置 flag，但会剥离 `--session`/`--resume`/`--restore`/`--continue`/`--fork` 和外部导入等一次性选择器
- B. 原样保留所有启动参数，包括原提示词与 @file
- C. 会新开一个会话，丢弃旧会话
- D. 会强制切换到 yolo 审批档

> **答案：A** — 官方原文：restartArgv() 保留启动配置 flag，但**剥离**原提示词/`@file` 位置参数和一次性会话选择器（`--session`、`--resume`、`--restore`、`--continue`、`--fork` 及外部导入）。
>
> 出处：`docs/session-operations-export-share-fork-resume.md`

### L3-011（单选｜难度 2｜标签 session, resume, restore）

**`--resume`、`--continue`、`--restore` 三者中，**不带任何值就会弹出选择器**的是哪个？**

- A. --resume
- B. --continue
- C. --restore
- D. 三者都会弹

> **答案：A** — `--resume [id]` 的 id 可选，不给值时打开选择器；`--continue` 直接续最近一次会话；`--restore` 则在恢复后接着上次崩溃时没干完的活（且只支持交互模式）。见 docs/02 §2.6b。
>
> 出处：`docs/session-operations-export-share-fork-resume.md`

## L4 工具与审批

对应章节：`docs/03-工具审批与配置.md`｜考点：工具白名单/审批四档/plan 模式/输出模式｜共 14 题

### L4-001（单选｜难度 2｜标签 approval-mode, safety, defaults）

**omp 的 `tools.approvalMode` 默认值是哪个审批档？**

- A. yolo（read/write/exec 全部自动批准，不提示）
- B. always-ask
- C. always-ask-cached
- D. write

> **答案：A** — 上游 approval-mode.md 的模式表：yolo 是 **default**，自动批准 read/write/exec，不提示任何东西。always-ask 才只自动批准 read。默认档位不是 always-ask——这是最该记住的一条。
⚠️ **反直觉点**：默认档是**最宽松**的 `yolo`（read/write/exec 全放行、不提示），不是 `always-ask`。从宽到严：yolo → write → always-ask-cached → always-ask。见 docs/03 §3.2b。
>
> 出处：`docs/approval-mode.md#modes`

### L4-002（单选｜难度 2｜标签 approval-mode, safety）

**在 `always-ask` 档位下，omp 的行为是？**

- A. read 自动批准，write 与 exec 会弹确认
- B. read/write/exec 全部弹确认
- C. 全部自动批准
- D. read 弹确认，write/exec 自动

> **答案：A** — 模式表：always-ask → 自动批准 `read`，对 `write`、`exec` 提示。`always-ask-cached` 才会对**没被授权过的文件读取**也提示。
>
> 出处：`docs/approval-mode.md#modes`

### L4-003（单选｜难度 3｜标签 approval-mode, cache, safety）

**`always-ask-cached` 与 `always-ask` 的关键差别是？**

- A. 它连「读取未被授权过的文件」都会先问，并可记住该次调用碰过哪些文件/目录
- B. 它完全不提示
- C. 它只对 write 提示
- D. 它把 exec 也变成自动批准

> **答案：A** — always-ask-cached：像 always-ask 一样提示，但**在读取未授权文件之前也会问**，并且它的提示可以「记住」这次调用碰到了哪些目标（granted files and folders），下次同类调用自动放行。
>
> 出处：`docs/approval-mode.md#ask-and-remember-always-ask-cached`

### L4-004（单选｜难度 2｜标签 approval-mode, safety）

**`write` 档位的审批边界是？**

- A. 自动批准 read 与 write，只对 exec 提示
- B. 只自动批准 read，其余全提示
- C. 全部自动批准
- D. 全部提示

> **答案：A** — 模式表：`write` → 自动批准 `read`、`write`，对 `exec` 提示。想放行写操作但保留命令执行确认，就用这一档。
>
> 出处：`docs/approval-mode.md#modes`

### L4-005（单选｜难度 3｜标签 tools, settings, pitfall）

**`--tools read,grep` 与 settings 里被关掉的某个工具，关系是？**

- A. settings 里是关的工具保持关闭，白名单救不回来
- B. 白名单优先级更高，会强行启用
- C. 两者冲突时直接报错
- D. 白名单会覆盖整个 settings 文件

> **答案：A** — 官方原文：`--tools` 给出启用列表，默认沿用 settings 中已启用的工具；**某个工具若它的 setting 是关的，白名单也救不回来**。想开工具得改 settings，而不是只加白名单。
⚠️ **反直觉点**：`--tools` 只是「启用清单」，**放大不了**权限——settings 里关掉的工具白名单救不回来；想开工具得改 settings。见 docs/03 §3.3b。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L4-006（单选｜难度 1｜标签 tools, safety）

**`--no-tools` 的效果是？**

- A. 禁用全部内置工具
- B. 禁用所有 MCP 服务器
- C. 禁用子代理
- D. 禁用文件写入但保留读取

> **答案：A** — `--no-tools` 直接禁用全部内置工具。要精细控制就白名单 `--tools`，要的是「只读」就 `--tools read,grep` 配合审批档位。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L4-007（多选｜难度 3｜标签 approval-mode, yolo, safety, restricted-folders）

**关于 `--auto-approve` / `--yolo`，下列说法正确的有哪些？**

- A. 它会强制 yolo 执行，即使同时给了 `--approval-mode`
- B. 工具/用户侧的显式 deny 仍然生效
- C. 显式的工具提示策略仍然生效
- D. 它会绕过 restrictedFolders 的限制

> **答案：A, B, C** — 官方原文：force yolo execution even when an explicit `--approval-mode` is also supplied；**tool/user denies and explicit tool prompt policies still apply**。而且 `tools.restrictedFolders` 里的目录无论什么模式（含 yolo 与 --auto-approve）每个动作都要显式批准。
⚠️ **不该选的是 D**：`--auto-approve`/`--yolo` 能强制放行，但**绕不过**显式 deny、显式提示策略，也**绕不过** `tools.restrictedFolders`。见 docs/03 §3.2c。
>
> 出处：`docs/approval-mode.md#modes`

### L4-008（单选｜难度 3｜标签 safety, restricted-folders, settings）

**`tools.restrictedFolders` 的语义是？**

- A. 列出的目录里任何动作都需要显式批准，即使处于 yolo 或 --auto-approve
- B. 列出的目录完全禁止访问
- C. 列出的目录里自动批准
- D. 只影响文件读取，不影响写入

> **答案：A** — 官方原文：restrictedFolders 里的每个动作都需要显式批准，无论审批模式（yolo 和 --auto-approve 也一样），也无论之前记住了什么。它不是黑名单而是「永远要问」区。
>
> 出处：`docs/approval-mode.md#restricted-folders`

### L4-009（多选｜难度 1｜标签 output-mode, rpc, acp, json）

**`--mode` 支持哪些输出/传输模式？**

- A. text
- B. json
- C. rpc
- D. acp
- E. rpc-ui

> **答案：A, B, C, D, E** — `--mode` 合法值：`text`（默认）、`json`、`rpc`、`acp`、`rpc-ui`。`rpc`/`acp` 是给外部客户端/协议用的，`rpc-ui` 配 `--no-ui` 可让扩展 headless。
⚠️ **五个值一个都不能漏**：`text`（默认）、`json`、``rpc`、`acp`、`rpc-ui`。见 docs/03 §3.3b。
>
> 出处：`docs/cli-reference.md#output-modes---mode`

### L4-010（多选｜难度 3｜标签 lsp, pty, advisor, tools）

**下列 flag 的作用，哪些描述是正确的？**

- A. `--no-lsp` 禁用 LSP 工具、格式化与诊断
- B. `--no-pty` 禁用基于 PTY 的交互式 bash 执行
- C. `--advisor` 启用 advisor 运行时（被动审查每一轮并注入备注）
- D. `--no-pty` 会禁用所有 bash 调用

> **答案：A, B, C** — `--no-pty` 只禁**基于 PTY 的交互式** bash 执行，普通 bash 工具照常；`--advisor` 是被动审查型运行时，不是拦截器。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L4-011（单选｜难度 2｜标签 system-prompt, mutual-exclusion）

**关于系统提示词覆盖，`--system-prompt` 与 `--system-prompt-template` 的关系是？**

- A. 两者互斥；后者会把路径严格当作 Handlebars 模板读取
- B. 两者可以同时用，后者优先
- C. `--system-prompt` 只能传文件路径
- D. 两者都会追加到默认提示词后面

> **答案：A** — 官方原文：`--system-prompt <text|file>` 是纯文本覆盖；`--system-prompt-template <path>` 严格把路径当 Handlebars 模板读，**与 `--system-prompt` 互斥**。想追加而不覆盖用 `--append-system-prompt`。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L4-012（多选｜难度 2｜标签 extensions, skills, rules, pitfall）

**关于「关掉自动加载 / 扩展发现」，正确的有哪些？**

- A. `--no-extensions` 只关扩展的自动发现，显式 `-e` 路径仍生效
- B. `--no-skills` 关闭 skills 的发现与加载
- C. `--no-rules` 关闭 rules 的发现与加载
- D. `--no-extensions` 会让显式 `--extension` 指定的扩展也一并失效

> **答案：A, B, C** — 官方原文：explicit `-e` paths still work——`--no-extensions` 只针对**自动发现**；skills 与 rules 各有独立的关闭开关。第 4 项是典型误解。见 docs/03 §3.3b。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L4-013（单选｜难度 3｜标签 safety, restricted-folders, yolo）

**`tools.restrictedFolders` 列出的目录，配合 `--auto-approve` / `--yolo` 会怎样？**

- A. 仍然每个动作都要显式批准
- B. 被 yolo 放行
- C. 被自动批准但仍记录日志
- D. 只影响文件读取

> **答案：A** — 官方原文：该列表里的每个动作都需要显式批准，**无论**审批模式（yolo 与 --auto-approve 也一样），也无论之前记住了什么。它是「永远要问」区，不是黑名单。见 docs/03 §3.2c。
>
> 出处：`docs/approval-mode.md#restricted-folders`

### L4-014（多选｜难度 2｜标签 output-mode, pitfall）

**以下哪些**不是** `--mode` 的合法值？**

- A. stream
- B. websocket
- C. plain
- D. text
- E. json
- F. rpc

> **答案：A, B, C** — `--mode` 合法值只有五个：`text`（默认）、`json`、`rpc`、`acp`、`rpc-ui`。`stream`、`websocket`、`plain` 都是臆想词。选之前先在脑子里默念一遍那五个。见 docs/03 §3.3b。
>
> 出处：`docs/cli-reference.md#output-modes---mode`

## L5 配置与上下文

对应章节：`docs/03-工具审批与配置.md`｜考点：config.yml/profile 隔离/PI_* 环境变量/上下文文件｜共 11 题

### L5-001（单选｜难度 1｜标签 config, paths）

**omp 的用户级主设置文件默认放在哪？**

- A. ~/.omp/agent/config.yml
- B. ~/.omp/config.json
- C. ~/Library/Application Support/omp/settings.json
- D. ~/.config/omp/settings.yaml

> **答案：A** — 用户级 base 是活动的 agent 目录（默认 `~/.omp/agent`），主设置文件是 `config.yml`（也接受 `config.yaml`）。旧的 `settings.json` 只在两个 YAML 都不存在时用于迁移。
⚠️ **记忆锚点**：用户级主设置 = `~/.omp/agent/config.yml`；项目级 = `<cwd>/.omp/config.yml`；命名 profile 下用户级 = `~/.omp/profiles/<name>/agent/...`。见 docs/03 §3.6b。
>
> 出处：`docs/config-usage.md#1-config-roots-and-source-order`

### L5-002（单选｜难度 3｜标签 config, profile, paths）

**关于项目级配置 `<cwd>/.omp`，说法正确的是？**

- A. 它按工作目录走，不随 profile 变化；项目级配置在所有 profile 下加载方式相同
- B. 它随 profile 变化，每个 profile 各有一份
- C. 只有当项目根有 .omp/ 非空时才加载
- D. 它优先级一定高于用户级配置

> **答案：A** — 官方原文：项目级 base `<cwd>/.omp` **不是** profile-scoped，在每个 profile 下加载方式一致；「某个 profile 只看得到自己的 OMP 配置」只针对用户级。
>
> 出处：`docs/config-usage.md#profiles`

### L5-003（单选｜难度 3｜标签 profile, env-vars, legacy）

**同时存在 `OMP_PROFILE` 与 `PI_PROFILE` 时用哪个？**

- A. OMP_PROFILE 优先，哪怕它被显式设为空；PI_PROFILE 只是 legacy 兜底
- B. PI_PROFILE 优先
- C. 两者拼起来当 profile 名
- D. 报错要求只设一个

> **答案：A** — 官方原文：`OMP_PROFILE` 在被定义时总是赢（**包括它被显式设为空**）；`PI_PROFILE` 只是 legacy 兜底，仅在 `OMP_PROFILE` 未定义时使用。`default`、空串或纯空白表示默认 profile。
>
> 出处：`docs/config-usage.md#profiles`

### L5-004（单选｜难度 3｜标签 env-vars, profile, paths）

**`PI_CODING_AGENT_DIR` 这个环境变量的生效范围是？**

- A. 仅默认 profile 生效，命名 profile 会忽略它
- B. 所有 profile 都生效
- C. 只对项目级配置生效
- D. 只对 MCP 生效

> **答案：A** — 官方原文：`PI_CODING_AGENT_DIR` 替换整个 agent 目录，但**只在默认 profile 下**有效；命名 profile 忽略它。要给某个 profile 单独指定目录，用 `--profile` + 该 profile 自己的路径。
>
> 出处：`docs/config-usage.md#profiles`

### L5-005（单选｜难度 3｜标签 config, overlay, env-vars）

**同时用 `PI_CONFIG_FILES` 和多个 `--config` 覆盖时，加载顺序是怎样的？**

- A. PI_CONFIG_FILES 里的条目先于 --config 文件加载；overlay 列表中后面的文件覆盖前面的
- B. --config 先加载，PI_CONFIG_FILES 后加载
- C. 两者互相覆盖，顺序随机
- D. 只有第一个 --config 生效

> **答案：A** — 官方原文：overlay 列表里**后面的文件覆盖前面的**，`PI_CONFIG_FILES` 的条目**先于** `--config` 文件加载。`--config` 可重复使用。
>
> 出处：`docs/config-usage.md`

### L5-006（单选｜难度 2｜标签 env-vars, config, pitfall）

**通过环境变量设置的配置，会被写回 `config.yml` 吗？**

- A. 不会，环境变量永不写回配置文件
- B. 会，在下次启动时固化
- C. 只在 PI_ 前缀的变量上会
- D. 写进 agent.db 而不是 config.yml

> **答案：A** — 官方原文：环境变量**永不**被写回 `config.yml`。所以「我改了 PI_ 变量为什么配置文件里没变」不是 bug——它本来就不该变。
>
> 出处：`docs/config-usage.md`

### L5-007（单选｜难度 3｜标签 profile, keybindings, exception）

**命名 profile 下，keybindings 的加载是唯一的例外，这个例外指的是？**

- A. 命名 profile 会把默认 profile 的 ~/.omp/agent/keybindings.* 合并到自己目录下，profile 内的同名条目逐条覆盖
- B. 命名 profile 完全没有 keybindings
- C. keybindings 只在默认 profile 下生效，其它 profile 一律用默认键盘
- D. keybindings 会被写回默认 profile

> **答案：A** — 官方原文：Keybindings 是例外——命名 profile 会把默认 profile 的 keybindings.* 合并进自己的目录，profile 文件按绑定逐条覆盖；继承来的文件对 profile 进程是只读的。理由是「键盘没换人」。
>
> 出处：`docs/config-usage.md#profiles`

### L5-008（多选｜难度 2｜标签 context-files, rules, interop）

**omp 会自动读取项目里已有的这些上下文文件/目录（除 AGENTS.md 外）？**

- A. CLAUDE.md
- B. .claude/ 下的 skills 与 commands
- C. .codex/config.toml
- D. opencode.json
- E. .agents/

> **答案：A, B, C, D, E** — 上游 README：omp 读项目里已经提交的 `AGENTS.md`、`CLAUDE.md`、`.claude/` 的 skills/commands/MCP servers、Codex 的 `.codex/config.toml` 与 skills、OpenCode 的 `opencode.json`、以及 `.agents/`。但**从不**读别的工具的 `~/` 目录配置。
>
> 出处：`README.md`

### L5-009（多选｜难度 3｜标签 context-files, rules, skills, extensions, pitfall）

**关于「关掉某类自动加载」的 flag，正确的有哪些？**

- A. `--no-context-files` 关闭 AGENTS.md、CLAUDE.md 等上下文文件（对 cwd 与每个 --add-dir 根都生效，子代理继承该状态）
- B. `--no-rules` 关闭 rules 的发现与加载
- C. `--no-skills` 关闭 skills 的发现与加载
- D. `--no-extensions` 会让显式 `-e/--extension` 指定的扩展也失效

> **答案：A, B, C** — `--no-extensions` 只关**自动发现**，显式 `-e` 路径仍然生效（官方原文：explicit `-e` paths still work）。所以第 4 项错。
⚠️ **不该选的是 D**：`--no-extensions` 只关**自动发现**，显式 `-e` 路径仍然生效；要连显式扩展一起禁，得靠 `--trusted-extension` 白名单模式。见 docs/03 §3.3b。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L5-010（单选｜难度 3｜标签 config, migration, settings）

**首次启动时，旧的 `~/.omp/agent/settings.json` 会怎样？**

- A. 仅当两个 YAML 文件都不存在时用于迁移，并合并 agent.db 里的旧 DB 设置（冲突时 DB 赢），迁移后原文件被改名备份
- B. 始终与 config.yml 同时生效，优先级更高
- C. 被直接删除
- D. 被移动到 ~/.omp/legacy/ 并继续生效

> **答案：A** — 官方原文：legacy `settings.json` 仅当两个 YAML 都不存在时用于迁移；迁移成功后会合并 `agent.db` 里的旧 DB 设置（**DB 值冲突时赢**），写出 `config.yml`，原文件改名成 `settings.json.bak` 留底。
>
> 出处：`docs/config-usage.md`

### L5-011（单选｜难度 3｜标签 profile, config, paths）

**以 `omp --profile work` 启动时，用户级主设置文件实际落在哪？**

- A. ~/.omp/profiles/work/agent/config.yml
- B. ~/.omp/agent/config.yml
- C. ~/.omp/work/config.yml
- D. <cwd>/.omp/config.yml

> **答案：A** — 命名 profile 会把 OMP 用户级目录整体重定位到 `~/.omp/profiles/<name>/agent/...`；而项目级 `<cwd>/.omp` **不随 profile 变化**。见 docs/03 §3.6b。
>
> 出处：`docs/config-usage.md#profiles`

## L6 扩展生态

对应章节：`docs/04-扩展与进阶工作流.md`｜考点：插件与市场/MCP/custom tools/记忆/子代理｜共 11 题

### L6-001（单选｜难度 2｜标签 mcp, config, paths）

**要写「omp 自己拥有」的 MCP 服务器配置，项目级与用户级的主文件分别是？**

- A. .omp/mcp.json 与 ~/.omp/agent/mcp.json
- B. mcp.json 与 ~/.mcp.json
- C. .claude/mcp.json 与 ~/Library/mcp.json
- D. .omp/settings.json 与 ~/.omp/settings.json

> **答案：A** — 官方推荐：项目级 `.omp/mcp.json`、用户级 `~/.omp/agent/mcp.json`（命名 profile 下是 `~/.omp/profiles/<name>/agent/mcp.json`）。项目根的 `mcp.json` / `.mcp.json` 只是「别的 MCP 客户端也能读的便携兜底」，不是 omp 的主配置。
>
> 出处：`docs/mcp-config.md#preferred-config-locations`

### L6-002（多选｜难度 1｜标签 mcp, transport）

**MCP 服务器支持的传输方式有哪些？**

- A. stdio
- B. http
- C. sse
- D. ftp
- E. carrier-pigeon

> **答案：A, B, C** — mcp-config.md 明确列出三种传输：`stdio`、`http`、`sse`。其余的是玩笑。
>
> 出处：`docs/mcp-config.md`

### L6-003（单选｜难度 2｜标签 marketplace, plugin, scope）

**从插件市场安装一个插件时，如何决定装到用户级还是项目级？**

- A. 用 `--scope user|project` 指定
- B. 靠当前目录自动判断
- C. 先 `omp plugin enable` 再 install
- D. 由 marketplace 目录决定

> **答案：A** — `/marketplace install [--force] [--scope user|project] name@marketplace`，卸载/升级/启用同样支持 `--scope`。作用域决定装进用户级还是项目级配置。
>
> 出处：`docs/marketplace.md#plugin-operations`

### L6-004（单选｜难度 3｜标签 extensions, security, mutual-exclusion）

**`--trusted-extension <abs-path>` 的语义是？**

- A. 对**已存在的绝对路径模块文件**做精确白名单，同时关闭环境性扩展发现与包根子目录发现；且不能与 `--extension`/`-e`/`--hook` 组合
- B. 给任意目录里的扩展开信任
- C. 把扩展发布到市场
- D. 禁用所有扩展

> **答案：A** — 官方原文：exact allowlist of existing absolute module files（repeatable）；disables ambient extension discovery and package-root sub-discovery；**cannot be combined with** `--extension`/`-e`/`--hook`。这是「严格模式」开关。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L6-005（单选｜难度 1｜标签 skills, filter）

**`--skills git-*,docker` 的作用是？**

- A. 用逗号分隔的 glob 模式过滤要加载的 skills
- B. 创建两个新 skill
- C. 禁用所有 skill
- D. 指定 skill 的安装目录

> **答案：A** — `--skills <globs>` 是逗号分隔的 glob 过滤（如 `git-*`、`docker`），用来缩小加载范围。彻底关掉用 `--no-skills`。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L6-006（多选｜难度 2｜标签 extensions, plugins, hooks, flags）

**关于插件/扩展的加载入口，哪些说法正确？**

- A. `--extension <path>` / `-e <path>` 可重复，用于加载单个扩展
- B. `--plugin-dir <dir>` 可重复，把本地插件目录加入发现范围
- C. `--hook <path>` 可重复，加载 hook/扩展文件
- D. `--plugin-dir` 只能传一次，传多次会报错

> **答案：A, B, C** — 三个都是 repeatable；`--plugin-dir` 传多次不报错而是累加（官方标注 repeatable）。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L6-007（单选｜难度 2｜标签 plugins, marketplace）

**`/plugins list` 与 `/marketplace installed` 的区别是？**

- A. `/plugins list` 列出 npm/link 与市场三类插件；`/marketplace installed` 只列已安装的市场插件
- B. 两者完全等价
- C. `/plugins list` 只能列扩展，不能列插件
- D. `/marketplace installed` 会自动下载全部市场插件

> **答案：A** — 官方表格：`/plugins list` = List npm/link and marketplace plugins；`/marketplace installed` = List installed **marketplace** plugins。前者是全量视图，后者是市场子集。
>
> 出处：`docs/marketplace.md#plugin-operations`

### L6-008（多选｜难度 2｜标签 memory, slash-command）

**`/memory` slash 命令支持哪些子命令？**

- A. view
- B. sync
- C. queue
- D. clear
- E. deploy
- F. compile

> **答案：A, B, C, D** — 官方子命令表：`view`/`stats`/`diagnose`/`queue`/`sync`/`clear`/`reset`/`enqueue`/`rebuild`/`mm …`。`deploy`、`compile` 不存在。
⚠️ **不该选的是 E、F**：`deploy`、`compile` 是臆想词；真实子命令是 view/stats/diagnose/queue/sync/clear/reset/enqueue/rebuild/mm。见 docs/04 §4.5b。
>
> 出处：`docs/memory.md#memory-slash-command`

### L6-009（单选｜难度 3｜标签 memory, autolearn, config）

**想让 omp 自动从会话里「捕获教训（lessons）」，需要做什么？**

- A. 在配置里开启 `autolearn.enabled`，使 `learn` 工具可用
- B. 运行 `omp install learn`
- C. 设置 `OMP_LEARN=1` 环境变量
- D. 安装 mnemosyne 插件

> **答案：A** — 官方文档：Enable `autolearn.enabled` to make the `learn` tool available。捕获 lessons 是配置项开关，不是插件也不是环境变量。
>
> 出处：`docs/memory.md#capturing-lessons`

### L6-010（单选｜难度 2｜标签 agents, subagent, cli-basics）

**`omp agents` 这个子命令管的是什么？**

- A. 管理内置的任务型 agent（bundled task agents）
- B. 管理 MCP 服务器
- C. 管理模型路由与额度
- D. 管理 marketplace 订阅

> **答案：A** — 子命令表原文：`agents` = Manage bundled task agents（详见 task-agent-discovery.md）。它管的是子代理/任务型 agent，不是 MCP 或模型。
>
> 出处：`docs/cli-reference.md#subcommands`

### L6-011（多选｜难度 2｜标签 memory, slash-command, pitfall）

**以下哪些**不是** `/memory` 的合法子命令？**

- A. deploy
- B. compile
- C. view
- D. sync
- E. queue

> **答案：A, B** — 合法子命令是 `view`/`stats`/`diagnose`/`queue`/`sync`/`clear`/`reset`/`enqueue`/`rebuild`/`mm …`。`deploy`、`compile` 是常见臆想词——**看到没印象的名字，先怀疑它不存在**。见 docs/04 §4.5b。
>
> 出处：`docs/memory.md`

## L7 进阶工作流

对应章节：`docs/04-扩展与进阶工作流.md`｜考点：prewalk/goal mode/magic keywords/headless 编排/rpc｜共 12 题

### L7-001（单选｜难度 2｜标签 prewalk, handoff, workflow）

**prewalk 机制的核心作用是？**

- A. 规划到达实施阶段时，做一次性交接：让规划模型先勘察仓库、建 todo、动手改一点，再把会话交给更便宜/更快的目标模型继续
- B. 在每次会话开始前预热模型缓存
- C. 自动重放上一次会话的上下文
- D. 并行跑多个模型投票

> **答案：A** — prewalk.md 原文：a one-shot handoff from the active model to a faster or cheaper model **after planning reaches implementation**——起始模型先勘察、建 todo、开始改动，目标模型接着干。它是**一次性**交接，不是每轮都切。
>
> 出处：`docs/prewalk.md`

### L7-002（多选｜难度 3｜标签 prewalk, config, roles）

**关于 prewalk 的开关与目标，正确的有哪些？**

- A. 默认关闭，需 `omp config set prewalk.enabled true` 打开
- B. 默认交接目标 `prewalk.into` 是 `@smol` 角色
- C. `prewalk.from` 默认是 `@default`（规划模型）
- D. 配置文件里的 prewalk 设置对 resumed / imported 会话同样生效

> **答案：A, B, C** — 官方原文：Prewalk is **off by default**；`prewalk.into` 默认 `@smol`；`prewalk.from` 默认 `@default`。第 4 项错——**配置的设置只装填新会话，不作用于 resumed/imported 会话**，这种场景要用显式会话 flag 来装填。
>
> 出处：`docs/prewalk.md`

### L7-003（单选｜难度 3｜标签 goal-mode, mutual-exclusion, workflow）

**`--goal <objective>` 的使用限制，正确的是？**

- A. 只支持交互模式，且不能与位置提示词、`--resume`/`--continue`/`--fork`、导入、`--plan-yolo`、`--no-tools` 同时使用
- B. 可以和 `--resume` 一起用，先恢复会话再定目标
- C. 必须配合 `--plan-yolo`
- D. 只能在 print 模式下使用

> **答案：A** — 官方原文：`--goal` 需要 `goal.enabled`，**仅交互**；会绕过 autoResume；并被「位置提示词、`@file`、stdin 输入、`--resume`/`--continue`/`--fork`/导入、`--plan-yolo`、`--no-tools`、启动时 plan 模式」这些组合拒绝。
>
> 出处：`docs/cli-reference.md#launch-flags`

### L7-004（多选｜难度 2｜标签 magic-keywords, thinking）

**以下哪些是 omp 的 magic keywords（在提示词里作为独立词出现，会注入隐藏指令）？**

- A. ultrathink
- B. chillax
- C. orchestrate
- D. workflowz
- E. jevify
- F. yolo-please

> **答案：A, B, C, D, E** — 官方词表：`ultrathink`（加强推理）、`chillax`（降低推理档）、`orchestrate`（多 agent 编排契约）、`workflowz`（基于 eval kernel 的确定性多子代理工作流）、`jevify`（eval kernel 的批量判定契约）。`yolo-please` 不存在。
⚠️ **不该选的是 F**（`yolo-please` 不存在）；**该选但容易漏的是 B**（`chillax` 是**降低**推理档，不是加强）。见 docs/04 §4.9b。
>
> 出处：`docs/magic-keywords.md`

### L7-005（多选｜难度 3｜标签 magic-keywords, tools, eval）

**magic keyword 的注入前提，正确的有哪些？**

- A. `orchestrate` 需要 `task` 工具启用
- B. `workflowz` 需要 `eval` 与 `task` 同时启用才注入
- C. `jevify` 需要 `eval` 启用才注入
- D. 所有 magic keyword 在任何配置下都会注入

> **答案：A, B, C** — 官方原文：`orchestrate` 的 notice requires `task` to be enabled；`workflowz` only when **both** `eval` and `task` are active；`jevify` only when `eval` is active。第 4 项错。
>
> 出处：`docs/magic-keywords.md`

### L7-006（单选｜难度 2｜标签 roles, model）

**omp 一共内置了哪几个模型角色？**

- A. default、smol、slow、plan、commit、vision、task、advisor、tiny 共 9 个
- B. default、smol、slow、plan 共 4 个
- C. 只有 default 一个，其余靠 --model 临时指定
- D. default、fast、smart、cheap 四个

> **答案：A** — 上游 README：Nine roles route work by intent —— `default`（普通轮次）、`smol`（廉价子代理扇出）、`slow`（深度推理）、`plan`（plan 模式）、`commit`（changelog），另有 `vision`、`task`、`advisor`、`tiny` 各司其职。
>
> 出处：`README.md`

### L7-007（多选｜难度 2｜标签 roles, model, keybindings）

**关于模型切换方式，正确的有哪些？**

- A. 启动时用 `--smol` / `--slow` / `--plan` 覆盖对应角色
- B. `Ctrl+P` 在为当前角色配置的模型之间轮换
- C. 会话中用 `/model` slash 命令换模型
- D. `Ctrl+P` 只能在会话启动前使用

> **答案：A, B, C** — 官方原文：Override at launch with `--smol`, `--slow`, or `--plan`；cycle through the configured models for the active role with `Ctrl+P`；swap the active model mid-session with the `/model` slash command。第 4 项错——轮换发生在会话进行中。
>
> 出处：`README.md`

### L7-008（多选｜难度 2｜标签 ci, headless, print-mode）

**要把 omp 塞进 CI 流水线无人值守跑，下列组合合理的有哪些？**

- A. `omp -p "..."` 非交互处理完即退出
- B. `--mode json` 输出结构化事件便于下游解析
- C. `--max-time 10m` 给运行设硬上限
- D. `--wait-async` 让进程等所有后台任务结束后再退出

> **答案：A, B, C, D** — CI 四件套都对：`-p` 单发、`--mode json` 机器可读、`--max-time` 兜底超时、`--wait-async` 让后台任务（bash/task）跑完再收工。注意 print 模式**默认会取消**后台任务，想等就得显式 `--wait-async`。
>
> 出处：`docs/cli-reference.md#headless--print-mode`

### L7-009（单选｜难度 2｜标签 rpc, mobile, acp）

**想在手机上驱动跑在服务器上的 omp，omp 这边应该用哪种模式？**

- A. `--mode rpc` 或 `--mode rpc-ui`（外部客户端通过 RPC 接管会话）
- B. `--mode acp`
- C. `--mode text`
- D. `omp export`

> **答案：A** — rpc / rpc-ui 是给外部客户端（桌面 GUI、ompanion、Paseo 这类移动端协同方案）接管会话用的；acp 是 ACP（Agent Client Protocol）服务端模式；text 只是纯文本输出。
>
> 出处：`docs/cli-reference.md#output-modes---mode`

### L7-010（单选｜难度 3｜标签 git, commit, workflow）

**`omp commit` 这个命令的特点是？**

- A. 读工作树后把无关改动拆成有依赖顺序的原子提交，并在写入前校验；锁文件直接排除
- B. 一次性把全部改动压成一个提交
- C. 只提交 .gitignore 里列出的文件
- D. 先 push 再 commit

> **答案：A** — 上游 README：omp commit 读取工作树（git_overview / git_file_diff / git_hunk），把无关改动**按依赖顺序**拆成原子提交；存在环的拆分会被拒绝、不会写盘；锁文件整类排除。它不是 `git commit -a` 的皮。
>
> 出处：`README.md`

### L7-011（单选｜难度 2｜标签 magic-keywords, thinking）

**magic keyword `chillax` 的效果是？**

- A. 把推理档位降到模型支持的最低档
- B. 把推理档位提到最高档
- C. 开启多 agent 编排
- D. 切换到 plan 模式

> **答案：A** — `ultrathink` 加、`chillax` 减——`chillax` 会把 thinking 降到最低档，且**从不**提高档位、也不打开 thinking。见 docs/04 §4.9b。
>
> 出处：`docs/magic-keywords.md`

### L7-012（多选｜难度 2｜标签 magic-keywords, pitfall）

**以下哪些**不是** omp 的 magic keywords？**

- A. brainstorm
- B. parallel
- C. ultrathink
- D. chillax
- E. jevify

> **答案：A, B** — 官方词表只有五个：`ultrathink`、`chillax`、`orchestrate`、`workflowz`、`jevify`。`brainstorm`、`parallel` 听着像但不在表里。magic keyword 是**白名单**，不是描述性词汇。见 docs/04 §4.9b。
>
> 出处：`docs/magic-keywords.md`

