#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把「网页学习控制台」导出的反馈 Markdown 还原成 progress.jsonl 答题记录。

为什么要它：控制台的答题数据存在浏览器 localStorage 里，而 `omp-quiz.py`
的 report / review / iterate 读的是磁盘上的 `data/progress.jsonl`。
本脚本做这根桥梁：解析反馈包「2. 错题回顾」里的每一条（题号 + 你的选择），
再结合题库补齐其余题目，生成与 `omp-quiz.py` 完全兼容的记录。

用法：
    python3 tools/import-console-feedback.py                       # 用最新一份 feedback/round-*.md
    python3 tools/import-console-feedback.py --feedback feedback/round-2.md
    python3 tools/import-console-feedback.py --feedback feedback/round-2.md --replace

说明：反馈包只记录**错题**与总数；对未出现在错题回顾里的题目，按「答对」处理，
因此还原后的正确率与反馈包中「本轮正确率」一致。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
LETTERS = "ABCDEFGH"

ITEM_RE = re.compile(r"\*\*([A-Z]\d-\d{3})\*\*")
PICK_RE = re.compile(r"你的选择：([A-Z,、\s]+)\s*｜\s*正确答案：([A-Z,、\s]+)")


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def find_latest_feedback(feedback_dir: Path) -> Path | None:
    if not feedback_dir.is_dir():
        return None
    rounds = sorted(feedback_dir.glob("round-*.md"),
                    key=lambda p: p.stat().st_mtime, reverse=True)
    return rounds[0] if rounds else None


def parse_wrong_items(text: str) -> dict[str, list[int]]:
    """解析错题回顾：{题号: [用户所选下标]}。"""
    out: dict[str, list[int]] = {}
    for block in re.split(r"\n(?=\d+\. \*\*)", text):
        m = ITEM_RE.search(block)
        if not m:
            continue
        qid = m.group(1)
        p = PICK_RE.search(block)
        if not p:
            continue
        picks = [LETTERS.index(ch) for ch in p.group(1) if ch in LETTERS]
        out[qid] = picks
    return out


def atomic_append(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))
            fh.flush()
            os.fsync(fh.fileno())
        if path.exists():
            old = path.read_text(encoding="utf-8")
            with open(tmp, "a", encoding="utf-8") as fh:
                fh.write(old)
                fh.flush()
                os.fsync(fh.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="导入控制台反馈 → progress.jsonl")
    ap.add_argument("--feedback", default=None, help="反馈包路径（默认取 feedback/ 下最新一份）")
    ap.add_argument("--bank", default=str(PROJECT_ROOT / "quiz" / "quiz-bank.json"))
    ap.add_argument("--data-dir", default=str(PROJECT_ROOT / "data"))
    ap.add_argument("--replace", action="store_true", help="覆盖既有 progress.jsonl（只保留本轮）")
    ap.add_argument("--mode", default="console-import", help="写入记录的 mode 字段")
    a = ap.parse_args(argv)

    fb = Path(a.feedback) if a.feedback else find_latest_feedback(Path(PROJECT_ROOT) / "feedback")
    if not fb or not fb.exists():
        print(f"[ERR] 找不到反馈包：{fb}", file=sys.stderr)
        return 2
    bank_path = Path(a.bank)
    if not bank_path.exists():
        print(f"[ERR] 题库不存在：{bank_path}", file=sys.stderr)
        return 2
    bank = json.loads(bank_path.read_text(encoding="utf-8"))
    questions = bank.get("questions") or []
    by_id = {q["id"]: q for q in questions}

    text = fb.read_text(encoding="utf-8")
    wrong = parse_wrong_items(text)
    if not wrong:
        print("[WARN] 反馈包里没有解析到错题条目（格式变了？）", file=sys.stderr)

    records = []
    for q in questions:
        qid = q["id"]
        if qid in wrong:
            picks = wrong[qid]
        else:
            picks = list(q["answer"])  # 没进错题回顾 ⇒ 本轮答对
        records.append({
            "timestamp": now_iso(),
            "question_id": qid,
            "level": q.get("level"),
            "type": q.get("type"),
            "difficulty": q.get("difficulty"),
            "tags": list(q.get("tags") or []),
            "user_answer": picks,
            "correct_answer": list(q.get("answer") or []),
            "correct": sorted(picks) == sorted(q.get("answer") or []),
            "answered": True,
            "mode": a.mode,
        })

    out = Path(a.data_dir) / "progress.jsonl"
    if a.replace and out.exists():
        out.unlink()
    atomic_append(out, records)

    n_ok = sum(1 for r in records if r["correct"])
    per_level: dict[str, list[int]] = {}
    for r in records:
        lv = per_level.setdefault(r["level"], [0, 0])
        lv[1] += 1
        if r["correct"]:
            lv[0] += 1
    print(f"反馈包：{fb}")
    print(f"写入：{out}｜{len(records)} 条｜答对 {n_ok}｜错 {len(records)-n_ok}"
          f"｜正确率 {100*n_ok/max(1,len(records)):.1f}%")
    for lv in sorted(per_level):
        ok, tot = per_level[lv]
        print(f"   {lv}: {ok}/{tot} = {100*ok/max(1,tot):.0f}%")
    unknown = [q for q in wrong if q not in by_id]
    if unknown:
        print(f"[WARN] 反馈里这些题号不在题库中（已忽略）：{', '.join(unknown)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
