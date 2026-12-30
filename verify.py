#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
omp 入门教程 · 验收器 (acceptance verifier)

用法:
    python3 verify.py                      # 全量验收
    python3 verify.py --skip-e2e           # 跳过端到端自测
    python3 verify.py --root <教程根目录>  # 指定目录

检查项:
    A. 目录结构与文件齐备性
    B. 题库 JSON schema 合规（题量/分级/唯一性/答案下标/难度/标签/选项去重）
    C. 教程正文质量（非空、行数下限、章节标题结构、必备小节）
    D. **事实校验**：教程/题库里出现的每个 `omp` 命令与 `--flag`，
       必须在「本地 CLI 参考」或「上游官方文档」中出现，否则列为待人工确认
    E. 工具链可运行性（py_compile、--help、端到端答题→判卷→报告→反馈→迭代）
    F. 题库与教程的级别映射一致性（meta.levels[].chapters 指向的章节必须存在）

退出码: 0 = 全过（可能有 WARN）; 1 = 存在 FAIL
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import shutil
from pathlib import Path

CLI_REF = Path("上游 can1357/oh-my-pi · docs/cli-reference.md")
UPSTREAM_RAW = "https://api.github.com/repos/can1357/oh-my-pi/contents/docs/{name}"
UPSTREAM_README = "https://api.github.com/repos/can1357/oh-my-pi/contents/README.md"
CACHE_PREFIX = "_ompverify_"

EXPECTED_FILES = [
    "README.md",
    "CURRICULUM.md",
    "docs/01-安装与第一课.md",
    "docs/02-会话与模型.md",
    "docs/03-工具审批与配置.md",
    "docs/04-扩展与进阶工作流.md",
    "docs/facts.md",
    "quiz/quiz-bank.json",
    "quiz/quiz-bank.md",
    "tools/omp-quiz.py",
    "tools/build-console.py",
    "tools/console.template.html",
    "tools/feedback-template.md",
    "iteration-log.md",
]

RESULT: list[tuple[str, str, str]] = []  # (status, 检查项, 详情)


def ok(item: str, detail: str = "") -> None:
    RESULT.append(("PASS", item, detail))


def fail(item: str, detail: str = "") -> None:
    RESULT.append(("FAIL", item, detail))


def warn(item: str, detail: str = "") -> None:
    RESULT.append(("WARN", item, detail))


# ---------------------------------------------------------------- A. 结构
def check_structure(root: Path) -> None:
    missing = [f for f in EXPECTED_FILES if not (root / f).exists()]
    empty = [f for f in EXPECTED_FILES
             if (root / f).exists() and (root / f).stat().st_size < 120]
    if missing:
        fail("A/文件齐备", "缺失: " + ", ".join(missing))
    elif empty:
        fail("A/文件齐备", "内容过小(疑似空壳): " + ", ".join(empty))
    else:
        ok("A/文件齐备", f"{len(EXPECTED_FILES)} 个文件全部存在且非空")
    for d in ("docs", "quiz", "tools", "data"):
        p = root / d
        if not p.exists():
            warn("A/子目录", f"{d}/ 不存在")


# ---------------------------------------------------------------- B. 题库
def load_bank(root: Path):
    p = root / "quiz" / "quiz-bank.json"
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        fail("B/题库 JSON 解析", str(e))
        return None


def check_bank(bank) -> dict:
    if bank is None:
        fail("B/题库", "题库不可用")
        return {}
    problems: list[str] = []
    qs = bank.get("questions")
    meta = bank.get("meta", {})
    levels = meta.get("levels", [])
    if not isinstance(qs, list) or not qs:
        fail("B/题库结构", "questions 缺失或为空")
        return {}
    if len(qs) < 60:
        fail("B/题量", f"总题数 {len(qs)} < 60")
    else:
        ok("B/题量", f"总题数 {len(qs)}")

    level_ids = {lv.get("id") for lv in levels}
    if not level_ids:
        fail("B/meta.levels", "meta.levels 为空")
    else:
        ok("B/meta.levels", "级别: " + ", ".join(sorted(level_ids)))

    per_level: dict[str, int] = {}
    single = multi = 0
    seen_ids, seen_stems = set(), set()
    for q in qs:
        qid = q.get("id", "<no-id>")
        stem = (q.get("stem") or "").strip()
        if qid in seen_ids:
            problems.append(f"id 重复: {qid}")
        seen_ids.add(qid)
        if not stem:
            problems.append(f"{qid}: stem 为空")
        elif stem in seen_stems:
            problems.append(f"stem 重复: {qid}")
        seen_stems.add(stem)
        lvl = q.get("level")
        per_level[lvl] = per_level.get(lvl, 0) + 1
        if level_ids and lvl not in level_ids:
            problems.append(f"{qid}: level '{lvl}' 不在 meta.levels 中")
        opts = q.get("options")
        if not isinstance(opts, list):
            problems.append(f"{qid}: options 非法")
        else:
            hi = 6 if q.get("type") == "multi" else 4
            if not (2 <= len(opts) <= hi):
                problems.append(f"{qid}: options 数量非法 ({len(opts)}, 上限 {hi})")
            elif len({str(o).strip() for o in opts}) != len(opts):
                problems.append(f"{qid}: options 有重复项")
        ans = q.get("answer")
        if not isinstance(ans, list) or not ans:
            problems.append(f"{qid}: answer 非法")
        else:
            if isinstance(opts, list) and opts:
                for a in ans:
                    if not isinstance(a, int) or not (0 <= a < len(opts)):
                        problems.append(f"{qid}: answer 下标越界 {a}")
            qtype = q.get("type")
            if qtype == "single":
                single += 1
                if len(ans) != 1:
                    problems.append(f"{qid}: single 但 answer 长度 {len(ans)}")
            elif qtype == "multi":
                multi += 1
                if len(ans) < 2:
                    problems.append(f"{qid}: multi 但 answer 只选 {len(ans)} 项")
            else:
                problems.append(f"{qid}: type 非法 '{qtype}'")
        d = q.get("difficulty")
        if d not in (1, 2, 3):
            problems.append(f"{qid}: difficulty 非法 '{d}'")
        tags = q.get("tags")
        if not isinstance(tags, list) or not tags:
            problems.append(f"{qid}: tags 为空")
        if not (q.get("explanation") or "").strip():
            problems.append(f"{qid}: explanation 为空")

    for lv in sorted(level_ids):
        c = per_level.get(lv, 0)
        if c < 9:
            problems.append(f"级别 {lv} 仅 {c} 题 (<9)")
    if multi < 8:
        problems.append(f"多选题仅 {multi} 题 (<8)")
    if single < 40:
        problems.append(f"单选题仅 {single} 题 (<40)")

    if problems:
        fail("B/题库合规", " | ".join(problems[:12]) + (f" …共{len(problems)}处" if len(problems) > 12 else ""))
    else:
        ok("B/题库合规", f"single {single} / multi {multi}；各级 {dict(sorted(per_level.items()))}")
    return {"per_level": per_level, "single": single, "multi": multi,
            "levels": level_ids, "questions": qs}


# ---------------------------------------------------------------- C. 正文
def check_docs(root: Path) -> None:
    docs = sorted((root / "docs").glob("*.md"))
    if not docs:
        fail("C/教程正文", "docs/ 下没有 .md")
        return
    total = 0
    need_sections = ["本章目标", "关键概念", "动手实操", "常见坑", "自测清单"]
    problems = []
    for d in docs:
        txt = d.read_text(encoding="utf-8")
        n = txt.count("\n") + 1
        total += n
        if n < 60:
            problems.append(f"{d.name}: 仅 {n} 行")
        for sec in need_sections:
            if sec not in txt and d.name != "facts.md":
                problems.append(f"{d.name}: 缺小节 [{sec}]")
    if problems:
        fail("C/教程正文", " | ".join(problems[:10]))
    else:
        ok("C/教程正文", f"{len(docs)} 篇共 {total} 行，小节结构完整")
    facts = root / "docs" / "facts.md"
    if facts.exists():
        rows = sum(1 for ln in facts.read_text(encoding="utf-8").splitlines()
                   if ln.strip().startswith("|") and not re.match(r"^\|[\s\-:|]+\|$", ln.strip()))
        ok("C/事实卡片", f"表格行约 {rows} 行（含表头）")
        if rows < 60:
            warn("C/事实卡片", f"仅 {rows} 行，可能少于预期")


# ---------------------------------------------------------------- D. 事实校验
def fetch_upstream_texts(enabled: bool) -> str:
    """拉取上游官方文档正文，作为 flag 白名单的补充来源。"""
    if not enabled:
        return ""
    tok = os.environ.get("GITHUB_TOKEN", "")
    hdr = ["-H", "Accept: application/vnd.github.raw"]
    if tok:
        hdr += ["-H", f"Authorization: Bearer {tok}"]
    names = ["cli-reference.md", "models.md", "providers.md", "config-usage.md",
             "environment-variables.md", "approval-mode.md", "extensions.md",
             "marketplace.md", "mcp-config.md", "hooks.md", "keybindings.md",
             "memory.md", "compaction.md", "context-files.md", "magic-keywords.md",
             "prewalk.md", "session-operations-export-share-fork-resume.md",
             "custom-tools.md", "agent-hub.md", "omptype-guide.md"]
    cache = Path(tempfile.gettempdir()) / (CACHE_PREFIX + "docs")
    cache.mkdir(parents=True, exist_ok=True)
    chunks = []
    for n in names:
        dst = cache / n
        if not dst.exists():
            try:
                r = subprocess.run(["curl", "-s", "--max-time", "20", *hdr,
                                    UPSTREAM_RAW.format(name=n)],
                                   capture_output=True, text=True, timeout=30)
                if r.returncode == 0 and r.stdout and not r.stdout.startswith("{"):
                    dst.write_text(r.stdout, encoding="utf-8")
            except Exception:  # noqa: BLE001
                pass
        if dst.exists():
            chunks.append(dst.read_text(encoding="utf-8", errors="ignore"))
    # README
    rd = cache / "__README__.md"
    if not rd.exists():
        try:
            r = subprocess.run(["curl", "-s", "--max-time", "20", *hdr, UPSTREAM_README],
                               capture_output=True, text=True, timeout=30)
            if r.returncode == 0 and r.stdout and not r.stdout.startswith("{"):
                rd.write_text(r.stdout, encoding="utf-8")
        except Exception:  # noqa: BLE001
            pass
    if rd.exists():
        chunks.append(rd.read_text(encoding="utf-8", errors="ignore"))
    return "\n".join(chunks)


def check_facts(root: Path, upstream: str) -> None:
    corpus = ""
    if CLI_REF.exists():
        corpus += CLI_REF.read_text(encoding="utf-8", errors="ignore")
    corpus += upstream
    if not corpus:
        warn("D/事实校验", "无任何事实来源可比对，跳过")
        return
    # 收集教程与题库中出现的 flag / 子命令
    texts = []
    for p in list((root / "docs").glob("*.md")) + [root / "quiz" / "quiz-bank.md"]:
        if p.exists():
            texts.append((p.name, p.read_text(encoding="utf-8", errors="ignore")))
    bp = root / "quiz" / "quiz-bank.json"
    if bp.exists():
        texts.append(("quiz-bank.json", bp.read_text(encoding="utf-8", errors="ignore")))

    flags: dict[str, set[str]] = {}
    cmds: dict[str, set[str]] = {}
    for name, txt in texts:
        # 反引号内的 omp 命令
        for m in re.finditer(r"`([^`\n]*\bomp\b[^`\n]*)`", txt):
            seg = m.group(1)
            if "omp-quiz.py" in seg or seg.strip().startswith("python3"):
                continue  # 本项目自己的工具旗标，不属于 omp CLI 事实域
            for fl in re.findall(r"(?<!\w)--[a-z][a-z0-9-]+", seg):
                flags.setdefault(fl, set()).add(name)
            for cm in re.findall(r"\bomp\s+([a-z][a-z0-9-]{2,})(?![a-z0-9-])", seg):
                if not cm.startswith("-"):
                    cmds.setdefault(cm, set()).add(name)
    unknown_flags = {f: s for f, s in flags.items() if f not in corpus}
    unknown_cmds = {c: s for c, s in cmds.items() if c not in corpus}
    if unknown_flags:
        warn("D/事实校验·flag", "以下 flag 未在事实来源中出现（需人工确认）: " +
             ", ".join(f"{f}({','.join(sorted(v))})" for f, v in sorted(unknown_flags.items())))
    else:
        ok("D/事实校验·flag", f"{len(flags)} 个 flag 全部有出处")
    if unknown_cmds:
        warn("D/事实校验·子命令", "以下子命令未在事实来源中出现（需人工确认）: " +
             ", ".join(f"{c}({','.join(sorted(v))})" for c, v in sorted(unknown_cmds.items())))
    else:
        ok("D/事实校验·子命令", f"{len(cmds)} 个子命令全部有出处")


# ---------------------------------------------------------------- E. 工具链
def check_tools(root: Path, skip_e2e: bool) -> None:
    q = root / "tools" / "omp-quiz.py"
    b = root / "tools" / "build-console.py"
    if q.exists():
        r = subprocess.run([sys.executable, "-m", "py_compile", str(q)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            ok("E/工具链语法", "omp-quiz.py 编译通过")
        else:
            fail("E/工具链语法", "omp-quiz.py 编译失败: " + r.stderr.strip()[:300])
        r = subprocess.run([sys.executable, str(q), "--help"],
                           capture_output=True, text=True, timeout=60)
        if r.returncode == 0 and "usage" in (r.stdout + r.stderr).lower():
            ok("E/工具链帮助", "omp-quiz.py --help 可用")
        else:
            fail("E/工具链帮助", "--help 异常: " + (r.stderr.strip()[:200] or "非零退出"))
    else:
        fail("E/工具链", "omp-quiz.py 缺失")
    if b.exists():
        r = subprocess.run([sys.executable, "-m", "py_compile", str(b)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            ok("E/构建脚本语法", "build-console.py 编译通过")
        else:
            fail("E/构建脚本语法", "编译失败: " + r.stderr.strip()[:200])
    if skip_e2e:
        warn("E/端到端", "按参数跳过")
        return
    # 端到端：独立临时目录，独立假题库，绝不碰真实 data/
    tmp = Path(tempfile.mkdtemp(prefix=CACHE_PREFIX + "e2e_"))
    try:
        bank = {"meta": {"title": "t", "version": "1", "updated": "2026-12-30",
                         "levels": [{"id": "L1", "name": "安装", "chapters": ["01-安装与第一课.md"]},
                                    {"id": "L2", "name": "会话", "chapters": ["02-会话与模型.md"]}]},
                "questions": [
                    {"id": "L1-001", "level": "L1", "type": "single", "stem": "安装命令是什么？",
                     "options": ["curl -fsSL https://omp.sh/install | sh", "brew install omp", "apt install omp"],
                     "answer": [0], "explanation": "官方安装脚本", "tags": ["install"], "difficulty": 1},
                    {"id": "L1-002", "level": "L1", "type": "single", "stem": "哪个选项不是 omp 的子命令？",
                     "options": ["models", "config", "banana"], "answer": [2],
                     "explanation": "banana 不存在", "tags": ["install", "subcommand"], "difficulty": 2},
                    {"id": "L2-001", "level": "L2", "type": "multi", "stem": "以下哪些是会话类 flag？",
                     "options": ["--continue", "--fork", "--nope"], "answer": [0, 1],
                     "explanation": "continue/fork 属于会话操作", "tags": ["session"], "difficulty": 2},
                ]}
        (tmp / "bank.json").write_text(json.dumps(bank, ensure_ascii=False), encoding="utf-8")
        data_dir = tmp / "data"
        data_dir.mkdir(exist_ok=True)
        env = dict(os.environ)
        steps = [
            ["list"],
            ["start", "--level", "L1", "--count", "2", "--seed", "7"],
            ["grade", "--answers", str(tmp / "ans.json")],
            ["report"],
            ["review"],
            ["export-feedback"],
            ["iterate"],
        ]
        (tmp / "ans.json").write_text(json.dumps({"L1-001": [0], "L1-002": [0], "L2-001": [0]}),
                                      encoding="utf-8")
        results = {}
        for st in steps:
            cmd = [sys.executable, str(q), st[0], "--bank", str(tmp / "bank.json"),
                   "--data-dir", str(data_dir)]
            if st[0] == "export-feedback":
                cmd += ["--feedback-dir", str(tmp / "feedback")]
            if st[0] == "iterate":
                cmd += ["--feedback-dir", str(tmp / "feedback"),
                        "--log", str(tmp / "iteration-log.md")]
            cmd += st[1:]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=90,
                               input="A\nB\n")
            results[st[0]] = (r.returncode, (r.stdout or "")[-600:], (r.stderr or "")[-300:])
        bad = [k for k, (rc, _, _) in results.items() if rc != 0]
        if bad:
            for k in bad:
                rc, out, err = results[k]
                fail(f"E/端到端·{k}", f"退出码 {rc}: {(err or out)[:220]}")
        else:
            ok("E/端到端", "list/start/grade/report/review/export-feedback/iterate 全部退出码 0")
        prog = data_dir / "progress.jsonl"
        if prog.exists() and prog.read_text(encoding="utf-8").strip():
            ok("E/答题记录", f"progress.jsonl 已写入 {len(prog.read_text().splitlines())} 条")
        else:
            fail("E/答题记录", "progress.jsonl 未生成")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- F. 映射一致性
def check_level_mapping(root: Path, bankinfo: dict) -> None:
    if not bankinfo:
        return
    levels = bankinfo.get("levels") or set()
    if not levels:
        return
    chapters = set()
    bp = root / "quiz" / "quiz-bank.json"
    if bp.exists():
        try:
            b = json.loads(bp.read_text(encoding="utf-8"))
            for lv in b.get("meta", {}).get("levels", []):
                chapters.update(lv.get("chapters", []))
        except Exception:  # noqa: BLE001
            pass
    missing = [c for c in chapters if not (root / "docs" / c).exists()]
    if missing:
        fail("F/级别→章节映射", "meta.levels 指向的章节不存在: " + ", ".join(missing))
    else:
        ok("F/级别→章节映射", f"{len(chapters)} 个章节引用全部存在")


# ---------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description="omp 入门教程验收器")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent))
    ap.add_argument("--skip-e2e", action="store_true")
    ap.add_argument("--no-upstream", action="store_true", help="不拉取上游文档（离线模式）")
    ap.add_argument("--spot", type=int, default=0, help="随机抽 N 道题打印出来，供人工核对答案")
    a = ap.parse_args()

    root = Path(a.root).resolve()
    print(f"== omp 教程验收 @ {root} ==")
    if a.spot:
        import random
        bp = root / "quiz" / "quiz-bank.json"
        if bp.exists():
            qs = json.loads(bp.read_text(encoding="utf-8")).get("questions", [])
            random.seed(20261230)
            for q in random.sample(qs, min(a.spot, len(qs))):
                print(f"\n--- {q.get('id')} [{q.get('level')}/{q.get('difficulty')}] tags={q.get('tags')}")
                print(f"Q: {q.get('stem')}")
                for i, o in enumerate(q.get("options", [])):
                    mark = "✔" if i in q.get("answer", []) else " "
                    print(f"  {mark}{chr(65+i)}. {o}")
                print(f"答: {q.get('answer')}  源: {q.get('source')}")
                print(f"析: {q.get('explanation')}")
        else:
            print("(题库不存在，无法抽查)")
        return 0
    check_structure(root)
    bankinfo = check_bank(load_bank(root))
    check_docs(root)
    upstream = "" if a.no_upstream else fetch_upstream_texts(True)
    check_facts(root, upstream)
    check_tools(root, a.skip_e2e)
    check_level_mapping(root, bankinfo)

    print()
    nfail = 0
    for st, item, detail in RESULT:
        icon = {"PASS": "✅", "FAIL": "❌", "WARN": "⚠️ "}[st]
        print(f"{icon} {item}" + (f" —— {detail}" if detail else ""))
        if st == "FAIL":
            nfail += 1
    print(f"\n合计: {len(RESULT)} 项检查，FAIL {nfail}，"
          f"WARN {sum(1 for r in RESULT if r[0]=='WARN')}")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
