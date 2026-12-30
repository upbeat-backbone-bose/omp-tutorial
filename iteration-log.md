# omp 入门教程 · 迭代台账（iteration log）

> 本文件由 `tools/omp-quiz.py iterate` **自动追加**维护，历史条目请勿手工编辑。
> 协议来源：`CURRICULUM.md` §3「迭代闭环协议」与 §1「七级 → 章节映射」。

---

## 写入协议（必读）

| 项目 | 约定 |
|---|---|
| 追加方式 | 读 → 重组全文 → 写临时文件 → `os.replace` **原子替换**；禁止 `open(..., 'a')` 直接追加后再改写 |
| 每轮条目结构 | 轮次与日期 / 暴露的问题 / 补强建议（章节 + 标签 + 补什么 + 改哪几题）/ 变更题数 / 反馈要点 |
| 数据来源 | `data/progress.jsonl`（逐题答题记录）、`data/feedback.jsonl`（结构化反馈）、`feedback/round-<N>.md`（学习者手填反馈） |
| 章节映射 | 以题库 `meta.levels[].chapters` 为准；题库缺省时回退到 `CURRICULUM.md` §1 的「级别 → 章节」表 |
| 轮次编号 | 自增：取本文件中已有 `## 第 N 轮` 的最大编号 + 1 |
| 触发时机 | 学习者填完 `feedback/round-<N>.md` 后执行：<br>`python3 tools/omp-quiz.py iterate --feedback feedback/round-<N>.md` |
| 关联命令 | `export-feedback` 生成反馈包 → 学习者填写 → `iterate` 吸收并追加本台账 |

条目模板（供人工补写时对齐格式）：

```markdown
## 第 N 轮 · YYYY-MM-DD

### 暴露的问题
- 级别 Lx 正确率 …；标签 `tag` 错误率 …

### 补强建议
1. 【章节 docs/0X-*.md｜标签 `tag`】
   - 建议补充：…
   - 预计改动：修订 N 题 / 新增 M 题

### 变更题数
- 修订 N 题 / 新增 M 题

### 反馈要点
- …
```

---

## 第 0 轮 · 2026-12-30（占位 · 工具链初始化）

### 暴露的问题
- 尚无答题数据：`data/progress.jsonl`、`data/feedback.jsonl` 均为空，本轮仅用于建立台账骨架。

### 改动
- 建立迭代台账与写入协议（工具链交付）。
- 交付学习闭环工具链：
  - `tools/omp-quiz.py` —— 答题 `start` / 判卷 `grade` / 报告 `report` / 错题重做 `review` / 反馈 `export-feedback` / 迭代 `iterate` / 概览 `list`；
  - `tools/build-console.py` + `tools/console.template.html` —— 单文件网页学习控制台（题库内嵌、错题本 localStorage 持久化、环形正确率、反馈导出）；
  - `tools/feedback-template.md` —— 学习者反馈表模板 + 填写示例。

### 变更题数
- 修订 0 题 / 新增 0 题（占位条目；真实变更自第 1 轮起记录）。

### 反馈要点
- 本轮无学习者反馈（尚未开始答题）。

---

> 第 1 轮起（真实学习者答题后）由 `tools/omp-quiz.py iterate` 自动追加。
