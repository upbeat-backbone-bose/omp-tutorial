# omp (oh-my-pi) 入门教程 · 学习闭环

> **一句话**：这是给「会用终端、想认真上手 omp」的工程师准备的一套**学 → 考 → 反馈 → 迭代**自学系统，
> 不是又一篇抄 README 的二手货。
>
> **上游项目**：[can1357/oh-my-pi](https://github.com/can1357/oh-my-pi)（42.2k★，MIT，Stencil Labs 维护）
> —— Rust 写的 coding agent，CLI 入口就叫 `omp`。README 原话：*"Fork of [Pi](https://github.com/badlogic/pi-mono)
> by [@mariozechner](https://github.com/mariozechner)"*，即 Mario Zechner 的 Pi 之 fork。

---

## 0. 30 秒跑通第一个会话

```sh
# 1) 安装（Linux / macOS）
curl -fsSL https://omp.sh/install | sh

# 2) Alpine（含 iSH 的 Alpine 沙箱）必须先补库，否则是链接期缺 so 的报错
apk add libstdc++ libgcc

# 3) 第一个会话（交互 TUI）
omp "列出 src/ 下所有 .ts 文件"

# 4) 脚本化 / CI 模式（print mode，处理完即退出）
omp -p "总结最近一次 commit 的改动"
```

> ⚠️ **iSH 沙箱内的 omp 二进制本机未跑通验证**（musl-arm64 包约 236 MB，iSH 的 syscall 翻译对重型二进制不友好）。
> 详见 [`docs/01-安装与第一课.md`](./docs/01-安装与第一课.md) 的 §1.5。

---

## 1. 目录结构

```
omp-tutorial/
├── README.md                    ← 你在读的这份（总入口）
├── CURRICULUM.md                ← 课程规格书：七级大纲 / 题库 Schema / 迭代协议（唯一事实源）
├── verify.py                    ← 验收器（14 项检查，含命令溯源比对）
├── iteration-log.md             ← 迭代台账：每轮「暴露问题 → 改了什么」
├── docs/                        ← 教程正文（4 篇，对应 7 个级别）
│   ├── 01-安装与第一课.md           L1
│   ├── 02-会话与模型.md             L2 + L3
│   ├── 03-工具审批与配置.md          L4 + L5
│   ├── 04-扩展与进阶工作流.md        L6 + L7
│   └── facts.md                  ← 事实卡片：命令/参数/配置项/环境变量一览（带出处）
├── quiz/
│   ├── quiz-bank.json           ← 题库（机器可读，唯一权威副本，84 题）
│   ├── quiz-bank.md             ← 题库（人类可读版，由脚本从 JSON 生成）
│   ├── build-bank.py            ← 装配器：_parts/L*.json → quiz-bank.json + .md
│   └── _parts/L1.json … L7.json ← 题库分片（改题改这里，再跑 build-bank.py）
├── tools/
│   ├── omp-quiz.py              ← 答题器：答题/判卷/掌握度/错题本/反馈/迭代建议
│   ├── import-console-feedback.py ← 把网页控制台导出的反馈还原成 progress.jsonl
│   ├── build-console.py         ← 把题库内嵌进单文件网页控制台
│   ├── console.template.html    ← 网页控制台模板（原生 JS，无外链）
│   ├── console.html             ← 构建产物（单文件，可直接预览）
│   └── feedback-template.md     ← 反馈收集模板（照抄即可）
├── data/
│   ├── progress.jsonl           ← 答题记录（自动生成）
│   └── feedback.jsonl           ← 反馈记录（自动生成）
└── feedback/                    ← 每轮反馈包（export-feedback 生成）
```

---

## 2. 七级学习路径（由浅入深）

| 级别 | 主题 | 读哪章 | 学完能干什么 |
|---|---|---|---|
| **L1** | 认识与安装 | 01 | 装上、认全旗标、知道 Alpine/iSH 的坑 |
| **L2** | 首次会话与模型 | 02 | 交互/print 两种模式、模型与角色选择、附件与管道 |
| **L3** | 会话生命周期 | 02 | 续接/恢复/分叉/导入/导出，会话不丢 |
| **L4** | 工具与审批 | 03 | 管住工具白名单与审批档位，plan 模式先想后干 |
| **L5** | 配置与上下文 | 03 | config.yml、profile 隔离、`PI_*` 环境变量、AGENTS.md、上下文压缩 |
| **L6** | 扩展生态 | 04 | 插件/市场、custom tools、MCP、记忆、子代理 |
| **L7** | 进阶工作流 | 04 | prewalk、goal mode、magic keywords、headless 编排、rpc 移动端协同 |

### 多选题排除法（拿分纪律）

历史 15 道错题里有 **5 道是"勾了不存在的选项"**：`apt-get install oh-my-pi`、stdin「必须加 `-`」、
`--no-extensions` 让 `-e` 失效、`/memory deploy`、`yolo-please`。这不是知识漏洞，是勾选纪律问题。

1. **先默写名单** —— 题问合法值集合时，先在脑子里把清单列全
   （如 `--mode` = text / json / rpc / acp / rpc-ui；`/memory` = view/stats/diagnose/queue/sync/clear/reset/enqueue/rebuild/mm）。
2. **逐项问"它真存在吗"** —— 没印象的名字**优先当不存在**处理，尤其是 `deploy`/`compile`/`yolo-please` 这类"听着很合理"的词。
3. **数一遍勾了几个** —— 题干说"哪些"时正确项 ≥2，但**永远留一个不勾**：末位往往是臆想项。

**当前体量**：4 篇正文共 1478 行 ｜ 事实卡片 337 行 ｜ 题库 84 题（单选 57 / 多选 27，难度 1:2:3 = 14:40:30）。
**迭代记录**：第 1 轮按 15 道错题补了 8 个速查小节、题库 72→80 题；第 2 轮针对「多选多勾」专项补了 4 道反向存在性题，题库 80→84 题（见 `iteration-log.md`）。
**迭代记录**：第 1 轮已落地 —— 按 15 道错题在正文补了 8 个速查小节、题库补了 8 道新题并重写 15 道错题的解析（见 `iteration-log.md`）。
**各级题量**：L1 11 ｜ L2 14 ｜ L3 11 ｜ L4 14 ｜ L5 11 ｜ L6 11 ｜ L7 12。

**每章结构统一**：`本章目标 → 关键概念 → 动手实操 → 常见坑 → 自测清单 → 延伸阅读`。
「自测清单」就是该章出题的依据。

---

## 3. 怎么考（选择题 + 错题本）

题库在 `quiz/quiz-bank.json`，按 L1~L7 分级，含单选与多选，每题带解析、知识点标签、难度、出处。

```sh
cd omp-tutorial

python3 tools/omp-quiz.py list                      # 看各级题量与标签
python3 tools/omp-quiz.py start --level L1 --count 10   # 交互答题（立即判卷 + 解析）
python3 tools/omp-quiz.py start --level L2,L3 --tags session-resume  # 按标签抽题
python3 tools/omp-quiz.py report                    # 掌握度 + 错题标签聚类
python3 tools/omp-quiz.py review                    # 只重做做错的题
```

- **非交互批改**（自测用）：
  ```sh
  python3 tools/omp-quiz.py grade --answers my-answers.json
  # my-answers.json 格式：{"L1-001": [0], "L2-003": [1,2]}（值为 0-based 选项下标）
  ```
- 答题记录自动落 `data/progress.jsonl`，每次 `start`/`grade` 都计入掌握度统计。

---

## 4. 反馈 → 迭代（这套教程的发动机）

```
① 读 docs/0X 章
      ↓
② tools/omp-quiz.py start --level LX --count 10      ← 考试，即时判卷
      ↓
③ report：按 tags 聚类错题 → 定位薄弱知识点
      ↓
④ export-feedback → 生成 feedback/round-N.md 反馈包   ← 填「哪里卡壳」
   （网页控制台导出的话：先 `python3 tools/import-console-feedback.py --feedback feedback/round-N.md` 还原答题记录）
      ↓
⑤ iterate：读 progress + feedback → 生成补强建议，追加写进 iteration-log.md
      ↓
⑥ 按建议改教程/题库 → iteration-log.md 留痕 → 回到 ①
```

```sh
python3 tools/omp-quiz.py export-feedback          # 生成反馈包
# 填完反馈包后：
python3 tools/omp-quiz.py iterate --feedback feedback/round-1.md
```

反馈包要填的东西：本次信心（1-5）、最难知识点、哪个命令没跑通、哪节看不懂、希望补什么例子。
**iterate 会据此给出「改哪一章、补哪个标签、修订哪几题」的建议**，并把这一轮写进台账。

---

## 5. 网页版学习控制台（手机上也能刷题）

```sh
python3 tools/build-console.py     # 把题库内嵌进 tools/console.html
```

单文件、深色、移动端友好：级别选择 → 答题（即时解析）→ 正确率环 + 各级掌握度条 → 错题本（本地存储）→ 一键导出反馈包。

---

## 6. 质量保证（怎么保证这不是 AI 幻觉合集）

```sh
python3 verify.py            # 全量验收
python3 verify.py --spot 12  # 随机抽 12 道题打印出来，供人工核对答案
```

`verify.py` 干的事：

1. **文件齐备性** —— 该有的文件都在、都非空；
2. **题库 schema 合规** —— 题量、每级题量、id 唯一、题干不重复、选项不重复、答案下标不越界、single/multi 结构、难度、标签、解析非空；
3. **正文结构** —— 每章必备小节齐全、行数达标；
4. **命令溯源（关键）** —— 教程与题库里出现的**每一个 `omp` 子命令与 `--flag`**，都必须在
   「上游官方 CLI 参考」或「上游官方文档」中检索得到，查不到的会被单独列出等人工确认；
5. **工具链可运行** —— 编译、`--help`、端到端跑通 `list→start→grade→report→review→export-feedback→iterate`；
6. **级别→章节映射一致** —— 题库 `meta.levels[].chapters` 指向的章节必须真实存在。

> ⚠️ 涉及 **iSH / Alpine** 的结论一律标注「未验证」——本机只到「下载超时未跑通」这一步，
> 不把实验性结论写成定论。

---

## 7. 一页速查：omp 高频命令

| 场景 | 命令 |
|---|---|
| 交互会话 | `omp` / `omp "帮我修这个 build"` |
| 一次性执行 | `omp -p "..."` / `omp -p --mode json "..." > out.json` |
| 管道喂提示词 | `echo "review this diff" \| omp -p` |
| 续上次会话 | `omp -c "我们刚说到哪了"` |
| 选会话恢复 | `omp --resume` / `omp -r <id前缀>` |
| 接着崩掉的活干 | `omp --restore` |
| 分叉会话 | `omp --fork <session>` |
| 导入别家会话 | `omp --from-claude` / `omp --from-codex` |
| 只读规划模式 | `omp --plan-yolo`（自动批准并切换到执行） |
| 工具白名单 | `omp --tools read,write` / `omp --no-tools` |
| 审批档位 | `omp --approval-mode always-ask\|always-ask-cached\|write\|yolo` |
| 换模型/角色 | `omp --model opus` / `omp --smol ... --slow ... --plan ...` |
| 推理档位 | `omp --thinking low\|medium\|high\|max` |
| 隔离配置 | `omp --profile work` / `omp --config overlay.yml` |
| 限时与预算 | `omp --max-time 30m` / `omp --max-cost 5` |

---

## 8. 迭代台账

每一轮「学—考—反馈—改」都会在 [`iteration-log.md`](./iteration-log.md) 留痕：
日期 / 暴露的问题 / 改了哪章哪题 / 题库增删量。**教程不是一次写完的，是被你的错题改出来的。**

---

*本教程的事实基础：上游 [can1357/oh-my-pi](https://github.com/can1357/oh-my-pi) 的官方文档
（`docs/cli-reference.md` 等）与作者 2026-11 的 iSH 实测记录，整理于 2026-12-30。
凡未经验证的结论均已显式标注。上游更新后，以官方文档为准。*

---

## 9. 许可与来源

- **教程文本与题库**（`docs/`、`quiz/`、`README.md`）：CC BY 4.0
- **脚本与工具**（`tools/*.py`、`quiz/build-bank.py`、`verify.py`）：MIT
- 文中引用了 [can1357/oh-my-pi](https://github.com/can1357/oh-my-pi)（MIT）官方文档的原文与表述，署名与许可声明见 [NOTICE.md](./NOTICE.md)
- 上游文档地址：`https://github.com/can1357/oh-my-pi/tree/main/docs`

