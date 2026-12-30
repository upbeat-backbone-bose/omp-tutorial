# omp (oh-my-pi) 入门教程 · 课程规格书（唯一事实源 / CURRICULUM）

> 本文件由主会话维护，**所有子代理只读**。课程分级、题库 schema、迭代协议以本文为准。
> 上游项目：`can1357/oh-my-pi`（Rust 写的 coding agent，42k★，Stencil Labs 出品）
> 官网安装：`curl -fsSL https://omp.sh/install | sh`；npm/bun 包 `@oh-my-pi/pi-coding-agent`
> 状态目录 `~/.omp`（`$PI_CONFIG_DIR` 可改）；卸载 `... | sh -s -- --uninstall`（加 `--purge` 连状态一起删）
> ⚠️ Alpine/musl 需先 `apk add libstdc++ libgcc`（上游 README 明示）

---

## 0. 教学目标与读者画像

- **读者**：会用终端、能写点脚本，但没系统用过 omp 的工程师（用户本人，DevOps/SRE 方向）。
- **目标**：3 周内能独立用 omp 干活（选模型 → 开会话 → 管会话 → 控权限 → 装扩展 → 脚本化/CI）。
- **手段**：由浅入深 7 级 + 每级选择题考试 + 反馈回收 + 按弱项迭代改教程。
- **铁律**：**不编造命令**。每条 `omp ...` 用法必须能在一手来源里找到出处（见 §5）。

---

## 1. 课程分级（7 级）与章节映射

| 级别 | 名称 | 教程章节（docs/） | 覆盖点 |
|---|---|---|---|
| L1 | 认识与安装 | `01-安装与第一课.md` | omp 是什么/不是什么、官方安装脚本、npm 包、Alpine/iSH 注意（`apk add libstdc++ libgcc`）、`--help`、更新/卸载、首次启动 |
| L2 | 首次会话与模型 | `02-会话与模型.md` | `omp` 默认即 launch、交互 vs `-p` print/headless、`@file` 附件、`--model` 模糊匹配与 provider 精确匹配、`--smol/--slow/--plan` 角色、`--thinking` 层级、`--api-key` |
| L3 | 会话生命周期 | `02-会话与模型.md` + `03-工具审批与配置.md` | `--continue/-c`、`--resume/-r`、`--fork`、`--restore`、`--export`、`--no-session`、`--from-claude/--from-codex`、`--profile`、`--session-dir`、`--cwd/--add-dir` |
| L4 | 工具与审批 | `03-工具审批与配置.md` | `--tools/--no-tools`、审批模式（approval-mode）、plan 只读模式、`--plan-yolo`、`--mode`（text/rpc/json 等）、权限边界 |
| L5 | 配置与上下文 | `03-工具审批与配置.md` | `config.yml`、`--config` overlay、`--profile/--alias`、环境变量 `PI_*`、上下文文件（AGENTS.md 等）、keybindings、compaction |
| L6 | 扩展生态 | `04-扩展与进阶工作流.md` | extensions/plugins、marketplace、custom tools、MCP（配置/运行时）、memory、agent-hub/子代理 |
| L7 | 进阶工作流 | `04-扩展与进阶工作流.md` | prewalk、goal mode、magic keywords、headless/CI 编排、rpc 模式（移动端协同）、omptype |

**章节文件只有 4 篇**（`docs/01`~`docs/04`），级别与章节是多对一映射：题库按 **L1~L7** 分级，教程按 **4 篇**组织。

---

## 2. 题库 JSON Schema（权威定义 · 双方必须遵守）

文件：`quiz/quiz-bank.json`

```jsonc
{
  "meta": {
    "title": "omp (oh-my-pi) 入门题库",
    "version": "1.0",
    "updated": "2026-12-30",
    "levels": [
      { "id": "L1", "name": "认识与安装", "chapters": ["01-安装与第一课.md"], "blurb": "一句话考点" }
    ]
  },
  "questions": [
    {
      "id": "L1-001",              // 唯一，格式 <级别>-<三位序号>
      "level": "L1",              // 必须是 meta.levels 里出现过的 id
      "type": "single",           // "single" 单选 | "multi" 多选
      "stem": "题干（可含 `反引号` 命令）",
      "options": ["选项A", "选项B", "选项C", "选项D"],   // single 2~4 项；multi 2~6 项
      "answer": [0],              // 0-based 下标数组；single 长度 1，multi 长度 >=2
      "explanation": "解析：为什么对、其他项为什么错",
      "tags": ["install", "iSH"], // 2~5 个知识点标签（用于错题聚类）
      "difficulty": 1,            // 1 易 / 2 中 / 3 难
      "source": "docs/cli-reference.md#launch"  // 一手出处，可选但尽量填
    }
  ]
}
```

**硬约束**（自检脚本会验）：
- `questions` ≥ 60 题；每个 L1~L7 至少 8 题；single 与 multi 都要有（multi ≥ 8 题）。
- `id` 全局唯一；`answer` 下标必须在 `options` 范围内；`single` 的 answer 长度必须为 1。
- `options` 内容互不相同；`stem` 全局去重后不得重复。
- `difficulty` ∈ {1,2,3}；`tags` 非空。
- **答案必须正确**（主会话抽查验收），不得臆造。

---

## 3. 迭代闭环协议（学习 → 考试 → 反馈 → 迭代）

```
① 学习 docs/0X 章（读完自测）
      ↓
② omp-quiz.py --level L1 --count 10        # 答题 → 即时判卷 + 解析
      ↓
③ 错题按 tags 聚类 → 掌握度报告 report
      ↓
④ 用户填 feedback-template.md（或 --export-feedback 生成）→ feedback.jsonl
      ↓
⑤ omp-quiz.py iterate                      # 依据错题率+反馈生成「补强建议」并追加 iteration-log.md
      ↓
⑥ 改教程/题库（改哪章、哪题）→ 追加 iteration-log.md → 回到 ①
```

- **进度数据**：`data/progress.jsonl`（每行一次答题记录）、`data/feedback.jsonl`（每行一条反馈）
- **迭代台账**：`iteration-log.md`（每轮：日期 / 暴露的问题 / 改动 / 变更题数）
- **每轮迭代必须留痕**，`iterate` 命令负责自动追加，写入方式必须是**读→重组→临时文件→os.replace 原子写**。

---

## 4. 文件所有权矩阵（子代理不得越界）

| 文件 | 归属 |
|---|---|
| `docs/01-安装与第一课.md` `docs/02-会话与模型.md` `docs/03-工具审批与配置.md` `docs/04-扩展与进阶工作流.md` `docs/facts.md` | **内容代理** |
| `quiz/quiz-bank.json` `quiz/quiz-bank.md` | **题库代理** |
| `tools/omp-quiz.py` `tools/build-console.py` `tools/feedback-template.md` `tools/console.template.html` `iteration-log.md` | **工具代理** |
| `README.md` `CURRICULUM.md` `verify.py` | **主会话（禁止子代理写）** |

跨代理只读引用，禁止修改他方文件。

---

## 5. 一手事实来源（禁止臆造）

1. **本地**：`上游 can1357/oh-my-pi · docs/cli-reference.md`（68KB，omp 官方 cli-reference 的整合版，341 行）
2. **上游仓库**：`can1357/oh-my-pi` → `docs/` 目录（`cli-reference.md` `models.md` `config-usage.md` `environment-variables.md` `approval-mode.md` `extensions.md` `marketplace.md` `mcp-config.md` `hooks.md` `keybindings.md` `memory.md` `compaction.md` `context-files.md` `magic-keywords.md` `prewalk.md` `providers.md` `session-operations-*.md` `agent-hub.md` `custom-tools.md` …）
   - 取文件：`curl -s -H "Authorization: Bearer $GITHUB_TOKEN" -H "Accept: application/vnd.github.raw" https://api.github.com/repos/can1357/oh-my-pi/contents/docs/<file>`
3. **上游 README**：`.../contents/README.md`（含安装与 Alpine 说明）
4. **本机既有结论**：`作者 2026-11 iSH 实测记录（见 docs/01 §1.5）`、`omp-mobile-harness-comparison-2026-11-16.md`（iSH/Alpine 注意事项）

> ⚠️ `raw.githubusercontent.com` 在 iSH 直连 000，必须走 `api.github.com` + `Accept: application/vnd.github.raw`。
> ⚠️ 若上游文档与本地 CLI 参考冲突，**以本地 CLI 参考为准**（时间更新），并在 `facts.md` 里记下冲突点。
