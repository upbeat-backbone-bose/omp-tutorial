#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把「网页学习控制台」导出的反馈 Markdown 还原成 progress.jsonl 答题记录。

为什么要它：控制台的答题数据存在浏览器 localStorage 里，而 `omp-quiz.py`
的 report / review / iterate 读的是磁盘上的 `data/progress.jsonl`。

两种反馈格式都能处理：
  * 新格式（控制台已修）：`## 2. 本轮错题` —— 直接就是本轮错题，权威口径。
  * 旧格式：只有 `## 2. 错题回顾`（**累计错题本**）—— 此时用「与上次记录的选择是否变化」
    来判定本轮是否又错：选择没变 = 本轮已答对（控制台答对时不覆盖旧记录），选择变了 = 本轮又错。

用法：
    python3 tools/import-console-feedback.py                       # 用最新一份 feedback/round-*.md
    python3 tools/import-console-feedback.py --feedback feedback/round-3.md
    python3 tools/import-console-feedback.py --replace              # 只保留本轮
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
STATS_RE = re.compile(r"本轮答题次数[:：]\s*(\d+)")
OK_RE = re.compile(r"本轮答对[:：]\s*(\d+)")


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def find_latest_feedback(feedback_dir: Path) -> Path | None:
    if not feedback_dir.is_dir():
        return None
    rounds = sorted(feedback_dir.glob("round-*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    return rounds[0] if rounds else None


def section_items(text: str, heading_keyword: str) -> dict[str, list[int]]:
    """取某个二级标题下的所有条目：{题号: [所选下标]}。"""
    out: dict[str, list[int]] = {}
    lines = text.splitlines()
    in_sec = False
    for i, ln in enumerate(lines):
        if ln.startswith("## "):
            in_sec = heading_keyword in ln
            continue
        if not in_sec:
            continue
        m = ITEM_RE.search(ln)
        if not m:
            continue
        qid = m.group(1)
        p = None
        for j in range(i + 1, min(i + 6, len(lines))):
            p = PICK_RE.search(lines[j])
            if p:
                break
        if p:
            out[qid] = [LETTERS.index(ch) for ch in p.group(1) if ch in LETTERS]
    return out


def load_stored(path: Path) -> dict[str, list[int]]:
    """读取已有 progress.jsonl，取每题最后一次的选择。"""
    stored: dict[str, list[int]] = {}
    if not path.exists():
        return stored
    for ln in path.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln:
            continue
        try:
            rec = json.loads(ln)
        except json.JSONDecodeError:
            continue
        qid = rec.get("question_id") or rec.get("id")
        if qid:
            stored[str(qid)] = list(rec.get("user_answer") or [])
    return stored


def atomic_write(path: Path, records: list[dict], append: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            if append and path.exists():
                fh.write(path.read_text(encoding="utf-8"))
            fh.write(payload)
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
    by_id = {q["id"]: q for q in bank.get("questions") or []}

    text = fb.read_text(encoding="utf-8")
    round_wrong = section_items(text, "本轮错题")
    cumulative = section_items(text, "错题回顾") or section_items(text, "错题本")
    stats_attempts = STATS_RE.search(text)
    stats_ok = OK_RE.search(text)

    out = Path(a.data_dir) / "progress.jsonl"
    stored = load_stored(out)

    if round_wrong:
        # 新格式：本轮错题是权威口径
        failed = dict(round_wrong)
        attempted = set(round_wrong) | set(cumulative)
        source = "本轮错题（新格式）"
    else:
        # 旧格式：用「选择是否变化」判定本轮是否又错
        failed = {}
        for qid, picks in cumulative.items():
            prev = stored.get(qid)
            if prev is None or prev != picks:
                failed[qid] = picks
        attempted = set(cumulative)
        source = "累计错题本 + 与上次记录比对（旧格式）"

    records = []
    for qid in sorted(attempted):
        q = by_id.get(qid)
        if not q:
            continue
        if qid in failed:
            picks = failed[qid]
        else:
            picks = list(q.get("answer") or [])   # 本轮答对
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

    atomic_write(out, records, append=not a.replace)

    n_ok = sum(1 for r in records if r["correct"])
    print(f"反馈包：{fb.name}｜口径：{source}")
    print(f"本轮作答 {len(records)} 题｜答对 {n_ok}｜答错 {len(records)-n_ok}"
          f"｜正确率 {100*n_ok/max(1,len(records)):.1f}%")
    if stats_attempts:
        exp = int(stats_attempts.group(1))
        if exp != len(records):
            print(f"[WARN] 反馈包称本轮 {exp} 次作答，实际还原 {len(records)} 题 —— 可能存在未列入错题本的题")
    if stats_ok:
        exp_ok = int(stats_ok.group(1))
        if exp_ok != n_ok:
            print(f"[WARN] 反馈包称本轮答对 {exp_ok}，实际还原 {n_ok}")
    per_level: dict[str, list[int]] = {}
    for r in records:
        lv = per_level.setdefault(r["level"], [0, 0])
        lv[1] += 1
        if r["correct"]:
            lv[0] += 1
    for lv in sorted(per_level):
        ok, tot = per_level[lv]
        print(f"   {lv}: {ok}/{tot} = {100*ok/max(1,tot):.0f}%")
    unknown = [q for q in list(round_wrong) + list(cumulative) if q not in by_id]
    if unknown:
        print(f"[WARN] 反馈里这些题号不在题库中（已忽略）：{', '.join(unknown)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
