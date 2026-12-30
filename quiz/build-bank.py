#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
omp 题库装配器 (build-bank.py)

把 quiz/_parts/L*.json（每片是一个题目数组）装配成：
  - quiz/quiz-bank.json   机器可读、唯一权威副本
  - quiz/quiz-bank.md     人类可读版

迭代用法：改 _parts/LX.json → 重跑本脚本 → quiz-bank.json / .md 自动同步。

用法:
    python3 quiz/build-bank.py            # 装配 + 校验 + 生成 md
    python3 quiz/build-bank.py --check    # 只校验，不写文件
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARTS = HERE / "_parts"
BANK = HERE / "quiz-bank.json"
BANK_MD = HERE / "quiz-bank.md"

LEVELS = [
    {"id": "L1", "name": "认识与安装", "chapters": ["01-安装与第一课.md"],
     "blurb": "定位/安装方式/Alpine-iSH 注意事项/旗标"},
    {"id": "L2", "name": "首次会话与模型", "chapters": ["02-会话与模型.md"],
     "blurb": "launch 路由/print 模式/模型与角色/思考档位"},
    {"id": "L3", "name": "会话生命周期", "chapters": ["02-会话与模型.md"],
     "blurb": "continue/resume/restore/fork/导入/profile"},
    {"id": "L4", "name": "工具与审批", "chapters": ["03-工具审批与配置.md"],
     "blurb": "工具白名单/审批四档/plan 模式/输出模式"},
    {"id": "L5", "name": "配置与上下文", "chapters": ["03-工具审批与配置.md"],
     "blurb": "config.yml/profile 隔离/PI_* 环境变量/上下文文件"},
    {"id": "L6", "name": "扩展生态", "chapters": ["04-扩展与进阶工作流.md"],
     "blurb": "插件与市场/MCP/custom tools/记忆/子代理"},
    {"id": "L7", "name": "进阶工作流", "chapters": ["04-扩展与进阶工作流.md"],
     "blurb": "prewalk/goal mode/magic keywords/headless 编排/rpc"},
]


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def load_parts() -> list[dict]:
    if not PARTS.is_dir():
        sys.exit(f"[ERR] 分片目录不存在: {PARTS}")
    questions: list[dict] = []
    for p in sorted(PARTS.glob("L*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            sys.exit(f"[ERR] {p.name} 不是合法 JSON: {e}")
        if not isinstance(data, list):
            sys.exit(f"[ERR] {p.name} 顶层必须是数组")
        for q in data:
            q.setdefault("level", p.stem)
            questions.append(q)
    return questions


def validate(questions: list[dict]) -> list[str]:
    problems: list[str] = []
    ids, stems = set(), set()
    level_ids = {lv["id"] for lv in LEVELS}
    for q in questions:
        qid = q.get("id", "<no-id>")
        if qid in ids:
            problems.append(f"id 重复: {qid}")
        ids.add(qid)
        stem = (q.get("stem") or "").strip()
        if not stem:
            problems.append(f"{qid}: stem 为空")
        elif stem in stems:
            problems.append(f"stem 重复: {qid}")
        stems.add(stem)
        if q.get("level") not in level_ids:
            problems.append(f"{qid}: level '{q.get('level')}' 不在 LEVELS 中")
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
            if q.get("type") == "single" and len(ans) != 1:
                problems.append(f"{qid}: single 但 answer 长度 {len(ans)}")
            if q.get("type") == "multi" and len(ans) < 2:
                problems.append(f"{qid}: multi 但 answer 只选 {len(ans)} 项")
            if q.get("type") not in ("single", "multi"):
                problems.append(f"{qid}: type 非法 '{q.get('type')}'")
        if q.get("difficulty") not in (1, 2, 3):
            problems.append(f"{qid}: difficulty 非法")
        if not isinstance(q.get("tags"), list) or not q.get("tags"):
            problems.append(f"{qid}: tags 为空")
        if not (q.get("explanation") or "").strip():
            problems.append(f"{qid}: explanation 为空")
    per_level: dict[str, int] = {}
    for q in questions:
        per_level[q.get("level", "?")] = per_level.get(q.get("level", "?"), 0) + 1
    for lv in sorted(level_ids):
        if per_level.get(lv, 0) < 9:
            problems.append(f"级别 {lv} 仅 {per_level.get(lv, 0)} 题 (<9)")
    n_single = sum(1 for q in questions if q.get("type") == "single")
    n_multi = sum(1 for q in questions if q.get("type") == "multi")
    if len(questions) < 60:
        problems.append(f"总题数 {len(questions)} < 60")
    if n_multi < 8:
        problems.append(f"多选题仅 {n_multi} 题 (<8)")
    return problems


def render_md(bank: dict) -> str:
    by_level: dict[str, list[dict]] = {}
    for q in bank["questions"]:
        by_level.setdefault(q["level"], []).append(q)
    lines = [
        "# omp (oh-my-pi) 入门题库 · 可读版",
        "",
        f"版本 {bank['meta']['version']}（更新于 {bank['meta']['updated']}）｜"
        f"共 {len(bank['questions'])} 题 ｜ 权威副本：`quiz-bank.json`",
        "",
        "> 答案在下表里是**故意给出来的**——这份文件用于复习与讲评，不是考试卷。"
        "> 真考请用 `python3 tools/omp-quiz.py start --level L1` 或网页控制台。",
        "",
    ]
    for lv in LEVELS:
        qs = by_level.get(lv["id"], [])
        if not qs:
            continue
        lines += [
            f"## {lv['id']} {lv['name']}",
            "",
            f"对应章节：{', '.join('`docs/' + c + '`' for c in lv['chapters'])}｜考点：{lv['blurb']}｜共 {len(qs)} 题",
            "",
        ]
        for q in qs:
            kind = "单选" if q["type"] == "single" else "多选"
            lines.append(f"### {q['id']}（{kind}｜难度 {q['difficulty']}｜标签 {', '.join(q['tags'])}）")
            lines.append("")
            lines.append(f"**{q['stem']}**")
            lines.append("")
            for i, o in enumerate(q["options"]):
                lines.append(f"- {chr(65 + i)}. {o}")
            letters = ", ".join(chr(65 + a) for a in q["answer"])
            lines.append("")
            lines.append(f"> **答案：{letters}** — {q['explanation']}")
            if q.get("source"):
                lines.append(">")
                lines.append(f"> 出处：`{q['source']}`")
            lines.append("")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="装配 omp 题库")
    ap.add_argument("--check", action="store_true", help="只校验不写文件")
    a = ap.parse_args()

    questions = load_parts()
    problems = validate(questions)
    per_level: dict[str, int] = {}
    for q in questions:
        per_level[q["level"]] = per_level.get(q["level"], 0) + 1
    n_single = sum(1 for q in questions if q["type"] == "single")
    n_multi = sum(1 for q in questions if q["type"] == "multi")
    diff = {d: sum(1 for q in questions if q["difficulty"] == d) for d in (1, 2, 3)}

    print(f"题数 {len(questions)}｜single {n_single}｜multi {n_multi}｜难度 {diff}")
    print("每级: " + "  ".join(f"{k}={v}" for k, v in sorted(per_level.items())))

    if problems:
        print(f"\n❌ 校验未通过（{len(problems)} 处）:")
        for p in problems[:30]:
            print("   - " + p)
        return 1
    print("✅ 校验通过")

    if a.check:
        return 0

    bank = {
        "meta": {
            "title": "omp (oh-my-pi) 入门题库",
            "version": "1.0",
            "updated": "2026-12-30",
            "levels": LEVELS,
        },
        "questions": questions,
    }
    atomic_write(BANK, json.dumps(bank, ensure_ascii=False, indent=2) + "\n")
    atomic_write(BANK_MD, render_md(bank))
    print(f"✅ 已写出 {BANK}（{BANK.stat().st_size} B）与 {BANK_MD}（{BANK_MD.stat().st_size} B）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
