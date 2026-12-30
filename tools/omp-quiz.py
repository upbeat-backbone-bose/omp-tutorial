#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""omp (oh-my-pi) 入门教程 · 学习闭环工具链。

闭环：学习 docs 章节 → 答题 → 判卷 / 错题聚类 → 收集反馈 → 生成补强建议 → 追加迭代台账 → 改教程。

子命令
------
list            列出各级别题量、标签分布与总题数
start           交互答题（抽题 / 即时判卷 / 错题聚类 / 学习建议）
grade           非交互批改（answers.json）
report          掌握度报告（级别掌握度 / 标签错误率 / 复习建议）
review          只重做「做错过」的题
export-feedback 生成反馈包 Markdown（feedback/round-<N>.md）
iterate         依据错题率 + 反馈生成补强建议并追加 iteration-log.md

设计约束
--------
* 仅使用 Python 3 标准库（iSH / Alpine 环境无 pip 依赖）。
* 所有文件写操作统一走 :func:`atomic_write_text`（读 → 重组 → 临时文件 → ``os.replace``）。
* 题目 JSON Schema 以 ``CURRICULUM.md`` §2 为准。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

# --------------------------------------------------------------------------
# 路径常量：默认路径一律相对「脚本所在目录」解析，避免受调用方 CWD 影响。
# --------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
DEFAULT_BANK = PROJECT_ROOT / "quiz" / "quiz-bank.json"
DEFAULT_DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_LOG = PROJECT_ROOT / "iteration-log.md"
DEFAULT_FEEDBACK_DIR = PROJECT_ROOT / "feedback"

PROGRESS_FILE = "progress.jsonl"
FEEDBACK_FILE = "feedback.jsonl"

# CURRICULUM.md §1 的「级别 → 章节」表：仅在题库 meta.levels[].chapters 缺失时兜底。
LEVEL_FALLBACK_CHAPTERS = {
    "L1": ["01-安装与第一课.md"],
    "L2": ["02-会话与模型.md"],
    "L3": ["02-会话与模型.md", "03-工具审批与配置.md"],
    "L4": ["03-工具审批与配置.md"],
    "L5": ["03-工具审批与配置.md"],
    "L6": ["04-扩展与进阶工作流.md"],
    "L7": ["04-扩展与进阶工作流.md"],
}

LETTERS = "ABCDEFGH"


class QuizError(Exception):
    """面向用户的可读错误（会被转成中文提示 + 非 0 退出码，不打印栈）。"""


# --------------------------------------------------------------------------
# 通用 IO：所有写操作都走原子写
# --------------------------------------------------------------------------
def atomic_write_text(path, text, encoding="utf-8"):
    """原子写文本：写临时文件 → fsync → os.replace 覆盖目标。

    这样即便中途崩溃，目标文件要么是旧内容、要么是完整新内容，不会出现半截文件。
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix="." + path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding=encoding, newline="\n") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, str(path))
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return path


def atomic_write_json(path, obj):
    """原子写 JSON（UTF-8、中文不转义、缩进 2）。"""
    return atomic_write_text(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def append_jsonl(path, record):
    """向 .jsonl 追加一行记录（读旧内容 → 重组 → 原子写，不使用 open('a')）。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    if old and not old.endswith("\n"):
        old += "\n"
    line = json.dumps(record, ensure_ascii=False)
    atomic_write_text(path, old + line + "\n")
    return path


def read_jsonl(path):
    """读取 .jsonl，跳过坏行（返回 (记录列表, 坏行数)）。"""
    path = Path(path)
    if not path.exists():
        return [], 0
    records, bad = [], 0
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            bad += 1
            continue
        if isinstance(obj, dict):
            records.append(obj)
        else:
            bad += 1
    return records, bad


def read_text_safe(path):
    """读取文本，失败返回空串。"""
    path = Path(path)
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def now_iso():
    """当前时间（本地时区，秒级 ISO 字符串）。"""
    return datetime.now().astimezone().isoformat(timespec="seconds")


def parse_ts(value):
    """把 ISO 时间串解析成 epoch 秒；失败返回 None。"""
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value)).timestamp()
    except ValueError:
        return None


def fmt_pct(part, total):
    """百分比字符串。"""
    if not total:
        return "n/a"
    return "%.1f%%" % (100.0 * part / total)


# --------------------------------------------------------------------------
# 题库加载与校验
# --------------------------------------------------------------------------
def load_bank(bank_path):
    """加载并校验题库 JSON，返回规范化后的 dict。

    失败时抛 :class:`QuizError`（中文提示），由 main 统一转成非 0 退出码。
    """
    path = Path(bank_path)
    if not path.exists():
        raise QuizError(
            "题库文件不存在：%s\n"
            "  提示：默认路径为 %s（相对脚本目录）；可用 --bank <路径> 指定其它题库，"
            "或先让题库代理生成 quiz/quiz-bank.json。" % (path, DEFAULT_BANK)
        )
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise QuizError("无法读取题库文件 %s：%s" % (path, exc))
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise QuizError(
            "题库 JSON 解析失败：%s\n  第 %d 行第 %d 列：%s" % (path, exc.lineno, exc.colno, exc.msg)
        )
    if not isinstance(data, dict):
        raise QuizError("题库文件格式错误：%s 的顶层必须是 JSON 对象。" % path)

    meta = data.get("meta") or {}
    if not isinstance(meta, dict):
        raise QuizError("题库格式错误：meta 必须是对象（%s）。" % path)
    questions = data.get("questions")
    if not isinstance(questions, list) or not questions:
        raise QuizError("题库格式错误：questions 必须是非空数组（%s）。" % path)

    seen_ids = set()
    norm_questions = []
    for idx, q in enumerate(questions, 1):
        if not isinstance(q, dict):
            raise QuizError("题库格式错误：第 %d 道题不是对象。" % idx)
        qid = str(q.get("id") or "").strip()
        if not qid:
            raise QuizError("题库格式错误：第 %d 道题缺少 id 字段。" % idx)
        if qid in seen_ids:
            raise QuizError("题库格式错误：题目 id 重复 —— %s。" % qid)
        seen_ids.add(qid)

        options = q.get("options")
        if not isinstance(options, list) or len(options) < 2:
            raise QuizError("题库格式错误：题目 %s 的 options 至少要有 2 个选项。" % qid)
        options = [str(o) for o in options]

        answer = q.get("answer")
        if not isinstance(answer, list) or not answer:
            raise QuizError("题库格式错误：题目 %s 的 answer 必须是非空的 0-based 下标数组。" % qid)
        try:
            answer = sorted({int(a) for a in answer})
        except (TypeError, ValueError):
            raise QuizError("题库格式错误：题目 %s 的 answer 含非整数下标。" % qid)
        for a in answer:
            if not (0 <= a < len(options)):
                raise QuizError(
                    "题库格式错误：题目 %s 的 answer 下标 %d 超出 options 范围（0..%d）。"
                    % (qid, a, len(options) - 1)
                )

        qtype = str(q.get("type") or "single").strip()
        if qtype not in ("single", "multi"):
            raise QuizError("题库格式错误：题目 %s 的 type 只能是 single / multi。" % qid)
        if qtype == "single" and len(answer) != 1:
            raise QuizError("题库格式错误：单选题 %s 的 answer 长度必须为 1。" % qid)
        if qtype == "multi" and len(answer) < 2:
            raise QuizError("题库格式错误：多选题 %s 的 answer 至少要有 2 个下标。" % qid)

        tags = q.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        tags = [str(t).strip() for t in tags if str(t).strip()]

        difficulty = q.get("difficulty", 1)
        try:
            difficulty = int(difficulty)
        except (TypeError, ValueError):
            difficulty = 1

        norm_questions.append(
            {
                "id": qid,
                "level": str(q.get("level") or "").strip(),
                "type": qtype,
                "stem": str(q.get("stem") or "").strip(),
                "options": options,
                "answer": answer,
                "explanation": str(q.get("explanation") or "").strip(),
                "tags": tags,
                "difficulty": difficulty,
                "source": str(q.get("source") or "").strip(),
            }
        )

    levels = []
    for lv in meta.get("levels") or []:
        if not isinstance(lv, dict):
            continue
        lid = str(lv.get("id") or "").strip()
        if not lid:
            continue
        chapters = lv.get("chapters") or []
        if isinstance(chapters, str):
            chapters = [chapters]
        levels.append(
            {
                "id": lid,
                "name": str(lv.get("name") or lid),
                "chapters": [str(c) for c in chapters],
                "blurb": str(lv.get("blurb") or ""),
            }
        )

    return {
        "meta": {
            "title": str(meta.get("title") or "omp 入门题库"),
            "version": str(meta.get("version") or "?"),
            "updated": str(meta.get("updated") or "?"),
            "levels": levels,
        },
        "questions": norm_questions,
        "path": str(path),
    }


def level_meta(bank, level_id):
    """取级别元信息（未知级别返回只含 id 的兜底结构）。"""
    for lv in bank["meta"]["levels"]:
        if lv["id"] == level_id:
            return lv
    return {"id": level_id, "name": level_id, "chapters": [], "blurb": ""}


def level_chapters(bank, level_id):
    """级别 → 章节列表：优先题库 meta.levels[].chapters，缺省回退 CURRICULUM §1。"""
    chapters = level_meta(bank, level_id)["chapters"]
    if chapters:
        return list(chapters)
    return list(LEVEL_FALLBACK_CHAPTERS.get(level_id, []))


def chapter_path(chapter):
    """章节文件名 → 教程内路径（docs/xx.md）。"""
    chapter = str(chapter)
    if chapter.startswith("docs/"):
        return chapter
    return "docs/" + chapter


def build_tag_chapter_map(bank):
    """标签 → 章节列表：取所有含该标签题目所属级别的章节并集。"""
    mapping = {}
    for q in bank["questions"]:
        chapters = level_chapters(bank, q["level"])
        for tag in q["tags"]:
            bucket = mapping.setdefault(tag, [])
            for ch in chapters:
                if ch not in bucket:
                    bucket.append(ch)
    return mapping


# --------------------------------------------------------------------------
# 答题记录与统计
# --------------------------------------------------------------------------
def make_record(question, user_answer, mode):
    """构造一条 progress.jsonl 记录。"""
    answer = list(question["answer"])
    picks = list(user_answer) if user_answer else []
    correct = bool(picks) and sorted(picks) == answer
    return {
        "timestamp": now_iso(),
        "question_id": question["id"],
        "level": question["level"],
        "type": question["type"],
        "difficulty": question["difficulty"],
        "tags": list(question["tags"]),
        "user_answer": picks,
        "correct_answer": answer,
        "correct": correct,
        "answered": bool(picks),
        "mode": mode,
    }


def record_question_id(rec):
    """从历史记录里取题目 id（兼容多种字段名）。"""
    for key in ("question_id", "id", "qid"):
        if rec.get(key):
            return str(rec[key])
    return ""


def record_tags(rec):
    """从历史记录里取标签列表。"""
    tags = rec.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]
    return [str(t) for t in tags]


def record_picks(rec):
    """从历史记录里取用户答案（0-based 下标数组）。"""
    picks = rec.get("user_answer")
    if picks is None:
        picks = rec.get("answer")
    if picks is None:
        picks = []
    if isinstance(picks, int):
        picks = [picks]
    out = []
    for p in picks:
        try:
            out.append(int(p))
        except (TypeError, ValueError):
            continue
    return out


def stat_records(records):
    """汇总一批答题记录 → 总体 / 分级 / 分标签统计。"""
    total = len(records)
    correct = sum(1 for r in records if r.get("correct"))
    per_level = {}
    per_tag = {}
    covered = set()
    for r in records:
        level = str(r.get("level") or "?")
        if level not in per_level:
            per_level[level] = {"id": level, "attempts": 0, "correct": 0, "ids": set()}
        lv = per_level[level]
        lv["attempts"] += 1
        if r.get("correct"):
            lv["correct"] += 1
        qid = record_question_id(r)
        if qid:
            lv["ids"].add(qid)
            covered.add((level, qid))
        for tag in record_tags(r):
            tg = per_tag.setdefault(tag, {"attempts": 0, "wrong": 0})
            tg["attempts"] += 1
            if not r.get("correct"):
                tg["wrong"] += 1
    for lv in per_level.values():
        lv["coverage"] = len(lv["ids"])
    return {
        "total": total,
        "correct": correct,
        "wrong": total - correct,
        "accuracy": (correct / total) if total else 0.0,
        "per_level": per_level,
        "per_tag": per_tag,
        "covered": covered,
    }


def weakest_level(per_level):
    """最薄弱级别：正确率最低（并列取答题数多的）。"""
    cand = [lv for lv in per_level.values() if lv["attempts"]]
    if not cand:
        return None
    return min(cand, key=lambda lv: (lv["correct"] / lv["attempts"], -lv["attempts"]))


def weakest_tags(per_tag, limit=5, min_attempts=1):
    """最薄弱标签：按错误率降序（同错误率取出错次数多的）。"""
    cand = [t for t in per_tag.items() if t[1]["attempts"] >= min_attempts]
    cand.sort(key=lambda kv: (kv[1]["wrong"] / kv[1]["attempts"], kv[1]["wrong"]), reverse=True)
    return cand[:limit]


# --------------------------------------------------------------------------
# 报告渲染
# --------------------------------------------------------------------------
def render_question_brief(q, index=None, total=None):
    """渲染一道题（编号 / 级别 / 难度 / 题干 / 选项）。"""
    lines = []
    head = "── 第 %s 题" % index if index is not None else "── 题目"
    if total:
        head += " / 共 %d 题" % total
    head += " ──"
    lines.append(head)
    kind = "多选" if q["type"] == "multi" else "单选"
    lines.append(
        "级别 %s ｜ 难度 %d ｜ %s ｜ 选项 %d 个"
        % (q["level"], q["difficulty"], kind, len(q["options"]))
    )
    lines.append("题干：%s" % q["stem"])
    for i, opt in enumerate(q["options"]):
        lines.append("  %s) %s" % (LETTERS[i], opt))
    if q.get("source"):
        lines.append("出处：%s" % q["source"])
    return "\n".join(lines)


def letters_of(indexes, n_options=None):
    """下标数组 → 'A, C' 形式的字母串。"""
    parts = []
    for i in indexes:
        if 0 <= i < len(LETTERS):
            parts.append(LETTERS[i])
        if n_options is not None and i >= len(LETTERS):
            parts.append("#%d" % i)
    return ",".join(parts) if parts else "（未作答）"


def render_session_report(bank, session_results, mode, title="本轮答题报告"):
    """渲染单次答题/批改/重做的报告。

    session_results: [(question, user_answer), ...]
    """
    records = [make_record(q, ua, mode) for q, ua in session_results]
    stats = stat_records(records)
    tag_chapters = build_tag_chapter_map(bank)

    out = []
    out.append("=" * 60)
    out.append("  omp 学习报告 · %s" % title)
    out.append("=" * 60)
    if not records:
        out.append("本轮没有答题记录。")
        return "\n".join(out)

    out.append("得分：%d / %d 题正确，正确率 %s"
               % (stats["correct"], stats["total"], fmt_pct(stats["correct"], stats["total"])))
    out.append("")

    wrong_items = [(q, ua, r) for (q, ua), r in zip(session_results, records) if not r["correct"]]
    out.append("── 错题清单（%d 题）──" % len(wrong_items))
    if not wrong_items:
        out.append("  全部答对，漂亮！")
    else:
        for i, (q, ua, r) in enumerate(wrong_items, 1):
            out.append("%d) %s ｜ 级别 %s ｜ 难度 %d" % (i, q["id"], q["level"], q["difficulty"]))
            out.append("   题干：%s" % q["stem"])
            out.append("   你的选择：%s" % letters_of(r["user_answer"], len(q["options"])))
            out.append("   正确答案：%s" % letters_of(r["correct_answer"], len(q["options"])))
            if q.get("explanation"):
                out.append("   解析：%s" % q["explanation"])
            out.append("   涉及标签：%s" % ("、".join(q["tags"]) if q["tags"] else "（无）"))
            chapters = tag_chapters.get(q["tags"][0], []) if q["tags"] else []
            if chapters:
                out.append("   对应章节：%s" % "、".join(chapter_path(c) for c in chapters))
            out.append("")

    out.append("── 错题标签聚类统计 ──")
    ranked = []
    if not wrong_items:
        out.append("  无错题。")
    else:
        cluster = {}
        for q, ua, r in wrong_items:
            for tag in q["tags"]:
                c = cluster.setdefault(tag, {"count": 0, "ids": []})
                c["count"] += 1
                c["ids"].append(q["id"])
        ranked = sorted(cluster.items(), key=lambda kv: (-kv[1]["count"], kv[0]))
        for i, (tag, info) in enumerate(ranked, 1):
            chapters = tag_chapters.get(tag, [])
            chapter_txt = "、".join(chapter_path(c) for c in chapters) if chapters else "（题库未映射）"
            out.append("%d. %-18s 错 %d 题 ｜ 题号：%s ｜ 对应章节：%s"
                       % (i, tag, info["count"], ", ".join(info["ids"]), chapter_txt))
        out.append("")

    out.append("── 下一轮学习建议 ──")
    if not ranked:
        out.append("  本轮无错题：可以进入下一级别，或用 --count 加大抽题量巩固。")
    else:
        top = ranked[:3]
        for i, (tag, info) in enumerate(top, 1):
            chapters = tag_chapters.get(tag, [])
            chapter_txt = "、".join(chapter_path(c) for c in chapters) if chapters else "（题库未映射）"
            out.append("%d) 优先复习标签 `%s` → %s" % (i, tag, chapter_txt))
            ids = ", ".join(info["ids"])
            out.append("   先重读上述章节中与 `%s` 相关的段落，再重做：%s" % (tag, ids))
            lv_ids = level_of_ids(bank, info["ids"])
            out.append("   命令：python3 tools/omp-quiz.py review --level %s" % (lv_ids[0] if lv_ids else "L1"))
        out.append("   反馈入口：python3 tools/omp-quiz.py export-feedback")
    return "\n".join(out)


def level_of_ids(bank, ids):
    """给一组题目 id，返回其级别列表（去重、保序）。"""
    levels = []
    by_id = {q["id"]: q for q in bank["questions"]}
    for qid in ids:
        lv = by_id.get(qid, {}).get("level")
        if lv and lv not in levels:
            levels.append(lv)
    return levels


def render_mastery_report(bank, records, extra_notes=None):
    """渲染全局掌握度报告（report 子命令用）。"""
    stats = stat_records(records)
    tag_chapters = build_tag_chapter_map(bank)
    out = []
    out.append("=" * 60)
    out.append("  omp 掌握度报告")
    out.append("=" * 60)
    out.append("数据来源：%s" % (extra_notes or "data/progress.jsonl"))
    if not records:
        out.append("尚无答题记录：先运行 `python3 tools/omp-quiz.py start --level L1 --count 10`。")
        return "\n".join(out)

    out.append("总答题数：%d 次（覆盖 %d 道不同题目）"
               % (stats["total"], len(stats["covered"])))
    out.append("正确率：%s（%d 对 / %d 错）"
               % (fmt_pct(stats["correct"], stats["total"]), stats["correct"], stats["wrong"]))
    out.append("")

    out.append("── 各级别掌握度 ──")
    ordered = [lv["id"] for lv in bank["meta"]["levels"]]
    for lid in ordered + sorted(set(stats["per_level"]) - set(ordered)):
        lv = stats["per_level"].get(lid)
        meta = level_meta(bank, lid)
        if not lv:
            out.append("%-4s %-14s 尚无答题记录 ｜ 章节：%s" % (
                lid, meta["name"], "、".join(chapter_path(c) for c in level_chapters(bank, lid)) or "—"))
            continue
        bar = progress_bar(lv["correct"] / lv["attempts"])
        out.append("%-4s %-14s 正确率 %-6s 覆盖 %2d 题 ｜ %s ｜ 章节：%s" % (
            lid, meta["name"], fmt_pct(lv["correct"], lv["attempts"]), lv["coverage"], bar,
            "、".join(chapter_path(c) for c in level_chapters(bank, lid)) or "—"))
    out.append("")

    out.append("── 标签错误率排行（高 → 低）──")
    if not stats["per_tag"]:
        out.append("  暂无标签数据。")
    else:
        ranked = sorted(stats["per_tag"].items(),
                        key=lambda kv: (kv[1]["wrong"] / kv[1]["attempts"], kv[1]["wrong"]),
                        reverse=True)
        for i, (tag, info) in enumerate(ranked, 1):
            chapters = tag_chapters.get(tag, [])
            chapter_txt = "、".join(chapter_path(c) for c in chapters) if chapters else "（未映射）"
            out.append("%2d. %-20s 错误率 %-6s 错 %d/%d 次 ｜ %s" % (
                i, tag, fmt_pct(info["wrong"], info["attempts"]),
                info["wrong"], info["attempts"], chapter_txt))
    out.append("")

    wl = weakest_level(stats["per_level"])
    wt = weakest_tags(stats["per_tag"], limit=3)
    out.append("── 最薄弱项 ──")
    if wl:
        out.append("最薄弱级别：%s %s（正确率 %s）" % (
            wl["id"], level_meta(bank, wl["id"])["name"], fmt_pct(wl["correct"], wl["attempts"])))
    else:
        out.append("最薄弱级别：暂无数据")
    if wt:
        out.append("最薄弱标签：%s" % "、".join("`%s`(错误率 %s)" % (
            tag, fmt_pct(info["wrong"], info["attempts"])) for tag, info in wt))
    else:
        out.append("最薄弱标签：暂无数据")
    out.append("")

    out.append("── 建议优先复习 ──")
    if not wt:
        out.append("  暂无明显弱项，继续按级别推进。")
    else:
        for i, (tag, info) in enumerate(wt, 1):
            chapters = tag_chapters.get(tag, [])
            chapter_txt = "、".join(chapter_path(c) for c in chapters) if chapters else "（题库未映射章节）"
            out.append("%d) 标签 `%s` → %s" % (i, tag, chapter_txt))
            out.append("   动作：重读该章节相关小节 → `python3 tools/omp-quiz.py review --level %s`" % (
                _level_of_tag(bank, tag) or "L1"))
    return "\n".join(out)


def _level_of_tag(bank, tag):
    """标签对应的主要级别（取该标签题目最多的级别）。"""
    counts = {}
    for q in bank["questions"]:
        if tag in q["tags"]:
            counts[q["level"]] = counts.get(q["level"], 0) + 1
    if not counts:
        return None
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


def progress_bar(ratio, width=18):
    """文本进度条。"""
    ratio = max(0.0, min(1.0, ratio))
    filled = int(round(width * ratio))
    return "[" + "█" * filled + "░" * (width - filled) + "]"


# --------------------------------------------------------------------------
# 抽题与交互答题
# --------------------------------------------------------------------------
def parse_letters(raw, n_options):
    """把用户输入的字母解析成 0-based 下标列表；无法解析返回 None。

    支持 'A'、'a'、'A,C'、'AC'、'A C' 等写法。
    """
    if raw is None:
        return None
    text = str(raw).strip().upper().replace("，", ",").replace("、", ",").replace(" ", "")
    if not text:
        return None
    picks = set()
    for part in text.split(","):
        if not part:
            continue
        for ch in part:
            if ch in LETTERS:
                idx = LETTERS.index(ch)
                if idx < n_options:
                    picks.add(idx)
    if not picks:
        return None
    return sorted(picks)


def filter_questions(bank, levels=None, difficulty=None, tags=None, only_ids=None):
    """按级别 / 难度 / 标签筛选题目。标签为「命中任一」语义。"""
    pool = []
    wanted = set(only_ids) if only_ids else None
    for q in bank["questions"]:
        if wanted is not None and q["id"] not in wanted:
            continue
        if levels and q["level"] not in levels:
            continue
        if difficulty and q["difficulty"] != difficulty:
            continue
        if tags and not (set(tags) & set(q["tags"])):
            continue
        pool.append(q)
    return pool


def pick_questions(pool, count=None, seed=None):
    """随机抽题（seed 可控，保证可复现）。"""
    if not count or count >= len(pool):
        return list(pool)
    rng = random.Random(seed)
    return rng.sample(list(pool), count)


def ask_question(q, index=None, total=None, max_retry=2):
    """显示一道题并读取用户答案，返回 0-based 下标列表（未作答返回 None）。"""
    print()
    print(render_question_brief(q, index, total))
    hint = "你的答案（单选填 A）" if q["type"] == "single" else "你的答案（多选，如 A,C）"
    tries = 0
    while True:
        try:
            raw = input("  %s > " % hint)
        except EOFError:
            print("  [输入已结束] 该题按未作答处理。")
            return None
        except KeyboardInterrupt:
            print("\n  [已中断] 该题按未作答处理。")
            return None
        picks = parse_letters(raw, len(q["options"]))
        if picks is None:
            print("  ✗ 输入无效：请填选项字母（如 A，或多选 A,C）。")
        elif q["type"] == "single" and len(picks) != 1:
            print("  ✗ 本题是单选题，请只填一个字母。")
        else:
            return picks
        tries += 1
        if tries >= max_retry:
            print("  [多次输入无效] 该题按未作答处理。")
            return None


def judge_and_explain(q, picks):
    """即时判定并打印解析。"""
    answer = list(q["answer"])
    correct = bool(picks) and sorted(picks) == answer
    print("  你的答案：%s" % letters_of(picks or [], len(q["options"])))
    print("  正确答案：%s" % letters_of(answer, len(q["options"])))
    if correct:
        print("  ✅ 正确！")
    elif not picks:
        print("  ⚠️  未作答。")
    else:
        print("  ❌ 错误。")
    if q.get("explanation"):
        print("  解析：%s" % q["explanation"])
    return correct


def run_interactive(bank, questions, mode, title="本轮答题报告"):
    """跑一轮交互答题，写入 progress.jsonl，返回 (结果列表, 记录列表)。"""
    results = []
    records = []
    total = len(questions)
    for i, q in enumerate(questions, 1):
        picks = ask_question(q, i, total)
        judge_and_explain(q, picks)
        rec = make_record(q, picks, mode)
        results.append((q, picks))
        records.append(rec)
    print()
    print(render_session_report(bank, results, mode, title=title))
    return results, records


# --------------------------------------------------------------------------
# 子命令实现
# --------------------------------------------------------------------------
def cmd_list(args):
    """list：列出各级别题量、标签与总题数。"""
    bank = load_bank(args.bank)
    meta = bank["meta"]
    qs = bank["questions"]
    print("题库：%s" % bank["path"])
    print("标题：%s ｜ 版本 %s ｜ 更新于 %s" % (meta["title"], meta["version"], meta["updated"]))
    print("-" * 68)
    print("%-5s %-16s %6s %14s  %s" % ("级别", "名称", "题量", "易/中/难", "章节"))
    tag_set = []
    per_level = {}
    for q in qs:
        lv = per_level.setdefault(q["level"], {"n": 0, "d": {1: 0, 2: 0, 3: 0}})
        lv["n"] += 1
        lv["d"][q["difficulty"]] = lv["d"].get(q["difficulty"], 0) + 1
        for t in q["tags"]:
            if t not in tag_set:
                tag_set.append(t)
    ordered = [lv["id"] for lv in meta["levels"]]
    for lid in ordered + sorted(set(per_level) - set(ordered)):
        info = per_level.get(lid)
        m = level_meta(bank, lid)
        if not info:
            print("%-5s %-16s %6d %14s  %s" % (lid, m["name"], 0, "-", "-"))
            continue
        d = info["d"]
        print("%-5s %-16s %6d %14s  %s" % (
            lid, m["name"], info["n"], "%d/%d/%d" % (d.get(1, 0), d.get(2, 0), d.get(3, 0)),
            "、".join(chapter_path(c) for c in level_chapters(bank, lid)) or "-"))
    print("-" * 68)
    print("总题数：%d ｜ 级别数：%d ｜ 标签数：%d" % (len(qs), len(per_level), len(tag_set)))
    single = sum(1 for q in qs if q["type"] == "single")
    multi = sum(1 for q in qs if q["type"] == "multi")
    print("题型：单选 %d ｜ 多选 %d" % (single, multi))
    print("标签清单：%s" % ("、".join(sorted(tag_set)) if tag_set else "（无）"))
    return 0


def cmd_start(args):
    """start：交互答题。"""
    bank = load_bank(args.bank)
    levels = parse_level_args(args.level)
    tags = split_csv(args.tags)
    pool = filter_questions(bank, levels=levels, difficulty=args.difficulty, tags=tags)
    if not pool:
        raise QuizError(
            "没有匹配的题目：级别=%s 难度=%s 标签=%s。\n"
            "  提示：先用 `list` 查看题库里的级别与标签。" % (
                ",".join(levels) if levels else "全部",
                args.difficulty if args.difficulty else "全部",
                ",".join(tags) if tags else "全部")
        )
    picked = pick_questions(pool, args.count, args.seed)
    print("题库：%s" % bank["path"])
    print("本轮抽题：%d 道（候选 %d 道，级别=%s，难度=%s，标签=%s，seed=%s）" % (
        len(picked), len(pool),
        ",".join(levels) if levels else "全部",
        args.difficulty if args.difficulty else "全部",
        ",".join(tags) if tags else "全部",
        args.seed if args.seed is not None else "随机")
    )
    results, records = run_interactive(bank, picked, "start", title="本轮答题报告")
    write_progress(args.data_dir, records)
    print()
    print("答题记录已追加：%s" % (Path(args.data_dir) / PROGRESS_FILE))
    return 0


def cmd_grade(args):
    """grade：非交互批改。"""
    bank = load_bank(args.bank)
    answers_path = Path(args.answers)
    if not answers_path.exists():
        raise QuizError("答案文件不存在：%s" % answers_path)
    try:
        raw = answers_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise QuizError("无法读取答案文件 %s：%s" % (answers_path, exc))
    try:
        answers = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise QuizError("答案文件 JSON 解析失败：%s（第 %d 行：%s）" % (answers_path, exc.lineno, exc.msg))
    if not isinstance(answers, dict):
        raise QuizError("答案文件格式错误：顶层必须是 JSON 对象，形如 {\"L1-001\": [0]}。")

    by_id = {q["id"]: q for q in bank["questions"]}
    results = []
    unknown = []
    for qid, picks in answers.items():
        q = by_id.get(str(qid))
        if q is None:
            unknown.append(str(qid))
            continue
        if isinstance(picks, int):
            picks = [picks]
        if not isinstance(picks, list):
            raise QuizError("答案文件格式错误：%s 的答案必须是 0-based 下标数组，例如 [0] 或 [1,2]。" % qid)
        norm = []
        for p in picks:
            try:
                norm.append(int(p))
            except (TypeError, ValueError):
                raise QuizError("答案文件格式错误：%s 的答案含非整数下标。" % qid)
        results.append((q, sorted(set(norm))))
    if unknown:
        print("⚠️ 答案文件里有题库中不存在的题目，已跳过：%s" % ", ".join(unknown))

    # 题库里有、但答案文件没写的题目 → 按未作答处理
    answered_ids = {q["id"] for q, _ in results}
    for q in bank["questions"]:
        if q["id"] not in answered_ids:
            results.append((q, []))
    results.sort(key=lambda item: item[0]["id"])

    records = [make_record(q, ua, "grade") for q, ua in results]
    print("批改文件：%s" % answers_path)
    print(render_session_report(bank, results, "grade", title="批改报告"))
    write_progress(args.data_dir, records)
    print()
    print("答题记录已追加：%s" % (Path(args.data_dir) / PROGRESS_FILE))
    return 0


def cmd_report(args):
    """report：掌握度报告。"""
    bank = load_bank(args.bank)
    data_dir = Path(args.data_dir)
    records, bad = read_jsonl(data_dir / PROGRESS_FILE)
    if bad:
        print("⚠️ progress.jsonl 有 %d 行无法解析，已忽略。" % bad)
    print(render_mastery_report(bank, records, extra_notes=str(data_dir / PROGRESS_FILE)))
    return 0


def cmd_review(args):
    """review：只重做做错过的题。"""
    bank = load_bank(args.bank)
    data_dir = Path(args.data_dir)
    records, bad = read_jsonl(data_dir / PROGRESS_FILE)
    if bad:
        print("⚠️ progress.jsonl 有 %d 行无法解析，已忽略。" % bad)
    wrong_ids = []
    for r in records:
        if not r.get("correct"):
            qid = record_question_id(r)
            if qid and qid not in wrong_ids:
                wrong_ids.append(qid)
    if not wrong_ids:
        print("历史记录里没有做错的题：没有需要重做的内容。")
        print("提示：先运行 `python3 tools/omp-quiz.py start --level L1 --count 10` 做一轮题。")
        return 0

    levels = parse_level_args(args.level)
    pool = filter_questions(bank, levels=levels, only_ids=wrong_ids)
    if not pool:
        print("历史错题中没有匹配当前级别（--level %s）的题目。" % ",".join(levels))
        return 0
    print("历史错题共 %d 道，本次重做 %d 道。" % (len(wrong_ids), len(pool)))
    results, new_records = run_interactive(bank, pool, "review", title="错题重做报告")

    # 错题重做正确率单独统计
    redo = stat_records(new_records)
    print("── 错题重做专项统计 ──")
    print("重做题数：%d ｜ 重做正确：%d ｜ 重做正确率：%s"
          % (redo["total"], redo["correct"], fmt_pct(redo["correct"], redo["total"])))
    fixed = []
    still = []
    for q, ua in results:
        picks = sorted(ua) if ua else []
        (fixed if picks == list(q["answer"]) else still).append(q["id"])
    print("已订正：%s" % (", ".join(fixed) if fixed else "（无）"))
    print("仍需复习：%s" % (", ".join(still) if still else "（无）"))
    write_progress(args.data_dir, new_records)
    print()
    print("答题记录已追加：%s" % (data_dir / PROGRESS_FILE))
    return 0


def write_progress(data_dir, records):
    """把一批记录追加写入 progress.jsonl。"""
    path = Path(data_dir) / PROGRESS_FILE
    for rec in records:
        append_jsonl(path, rec)
    return path


def parse_level_args(values):
    """把 --level 的多次/逗号分隔写法摊平成列表。"""
    levels = []
    for value in values or []:
        for part in str(value).split(","):
            part = part.strip().upper()
            if part and part not in levels:
                levels.append(part)
    return levels


def split_csv(value):
    """把 'a,b' 拆成 ['a','b']（去空格、去重）。"""
    out = []
    for part in str(value or "").split(","):
        part = part.strip()
        if part and part not in out:
            out.append(part)
    return out


# --------------------------------------------------------------------------
# 反馈包：生成 + 解析
# --------------------------------------------------------------------------
# 反馈表里「键: 值」的中文键 → 内部字段名
FEEDBACK_KEY_ALIASES = {
    "本次学习级别": "level",
    "学习级别": "level",
    "级别": "level",
    "信心(1-5)": "confidence",
    "信心": "confidence",
    "最难知识点": "hardest_point",
    "是否需要更多例子": "need_more_examples",
    "最大的困惑点": "confusion",
    "哪一节看不懂": "unclear_section",
    "命令跑不通": "broken_command",
    "表述不清": "unclear_wording",
    "是否需要重测": "need_retest",
    "需要重测的级别": "retest_levels",
}
BOOL_FIELDS = {"need_more_examples", "need_retest"}
SUGGESTION_SECTIONS = ("改进建议", "建议", "下一轮")
FREETEXT_SECTIONS = ("自由反馈", "其它反馈", "其他反馈")


def normalize_key(key):
    """归一化反馈表的键名（去空格、统一括号/冒号）。"""
    k = str(key or "").strip()
    k = k.replace("（", "(").replace("）", ")").replace("：", ":")
    k = re.sub(r"\s+", "", k)
    return k


def parse_bool(value):
    """把「是/否/需要/不需要/y/n/true/false」解析成布尔值；无法判断返回 None。"""
    v = str(value or "").strip().lower()
    if v in ("是", "y", "yes", "true", "需要", "要", "ok"):
        return True
    if v in ("否", "n", "no", "false", "不需要", "不用", "无"):
        return False
    return None


def yes_no(value):
    """布尔值 → 中文「是/否」；非布尔原样返回。"""
    if value is True:
        return "是"
    if value is False:
        return "否"
    return value


def parse_feedback_md(text):
    """解析反馈包 Markdown → 结构化 dict。

    识别「## 小节」标题、「- 键: 值」条目，以及「改进建议」小节里的条目、
    「自由反馈」小节里的正文。
    """
    data = {"suggestions": [], "free_text": "", "raw_fields": {}}
    section = ""
    free_lines = []
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("#"):
            section = re.sub(r"^#+\s*", "", line).strip()
            continue
        stripped = line.strip()
        if not stripped:
            continue
        bullet = re.match(r"^[-*+]\s+(.*)$", stripped)
        content = bullet.group(1).strip() if bullet else stripped
        m = re.match(r"^([^:：]{1,24})[:：]\s*(.*)$", content)
        key = normalize_key(m.group(1)) if m else ""
        value = m.group(2).strip() if m else ""
        field = FEEDBACK_KEY_ALIASES.get(key)
        if field:
            data[field] = value
            data["raw_fields"][field] = value
            if field in BOOL_FIELDS:
                parsed = parse_bool(value)
                data[field] = parsed if parsed is not None else value
            continue
        if any(word in section for word in SUGGESTION_SECTIONS) and content:
            if content.strip() not in ("-", "－", "—", "无", "暂无", "N/A", "n/a"):
                data["suggestions"].append(content)
        elif any(word in section for word in FREETEXT_SECTIONS):
            free_lines.append(content)
    if free_lines:
        data["free_text"] = "\n".join(free_lines).strip()
    return data


def feedback_round_files(feedback_dir):
    """列出已有反馈包（按轮次号排序）。"""
    files = []
    for p in Path(feedback_dir).glob("round-*.md"):
        m = re.match(r"round-(\d+)\.md$", p.name)
        if m:
            files.append((int(m.group(1)), p))
    files.sort(key=lambda kv: kv[0])
    return files


def next_round_number(feedback_dir):
    """下一轮轮次号。"""
    files = feedback_round_files(feedback_dir)
    return (files[-1][0] + 1) if files else 1


def round_boundary(feedback_dir, current_round):
    """本轮起点时间戳：上一份反馈包的 mtime（没有则为 None → 全量）。"""
    files = [p for n, p in feedback_round_files(feedback_dir) if n != current_round]
    if not files:
        return None
    return max(p.stat().st_mtime for p in files)


def render_feedback_package(bank, records, round_no, feedback_dir, out_path):
    """生成反馈包 Markdown 文本。"""
    stats = stat_records(records)
    tag_chapters = build_tag_chapter_map(bank)
    by_id = {q["id"]: q for q in bank["questions"]}

    wrong_items = []
    seen = set()
    for r in records:
        if r.get("correct"):
            continue
        qid = record_question_id(r)
        if qid in seen:
            continue
        seen.add(qid)
        wrong_items.append(r)

    lines = []
    lines.append("# omp 教程学习反馈 · 第 %d 轮" % round_no)
    lines.append("")
    lines.append("> 由 `python3 tools/omp-quiz.py export-feedback` 自动生成。")
    lines.append("> 请填写第 3~6 节，保存后运行：")
    lines.append("> `python3 tools/omp-quiz.py iterate --feedback %s`" % out_path)
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. 本次统计（工具自动生成，请勿修改）")
    lines.append("")
    lines.append("- 答题次数：%d" % stats["total"])
    lines.append("- 答对：%d ｜ 答错：%d ｜ 正确率：%s"
                 % (stats["correct"], stats["wrong"], fmt_pct(stats["correct"], stats["total"])))
    if stats["per_level"]:
        for lid in sorted(stats["per_level"]):
            lv = stats["per_level"][lid]
            lines.append("- 级别 %s（%s）：正确率 %s，覆盖 %d 题"
                         % (lid, level_meta(bank, lid)["name"],
                            fmt_pct(lv["correct"], lv["attempts"]), lv["coverage"]))
    if stats["per_tag"]:
        ranked = sorted(stats["per_tag"].items(),
                        key=lambda kv: (kv[1]["wrong"] / kv[1]["attempts"], kv[1]["wrong"]),
                        reverse=True)
        lines.append("- 错误率最高的标签：%s" % "、".join(
            "`%s`(%s)" % (tag, fmt_pct(i["wrong"], i["attempts"])) for tag, i in ranked[:5]))
    lines.append("")

    lines.append("## 2. 错题回顾（工具自动生成，请勿修改）")
    lines.append("")
    if not wrong_items:
        lines.append("（本轮没有错题）")
    else:
        for i, r in enumerate(wrong_items, 1):
            q = by_id.get(record_question_id(r))
            if not q:
                continue
            chapters = tag_chapters.get(q["tags"][0], []) if q["tags"] else []
            lines.append("%d. **%s**（级别 %s ｜ 难度 %d ｜ 标签：%s）" % (
                i, q["id"], q["level"], q["difficulty"], "、".join(q["tags"]) or "—"))
            lines.append("   - 题干：%s" % q["stem"])
            lines.append("   - 你的选择：%s ｜ 正确答案：%s" % (
                letters_of(record_picks(r), len(q["options"])),
                letters_of(q["answer"], len(q["options"]))))
            lines.append("   - 解析：%s" % (q["explanation"] or "（题库未提供解析）"))
            if chapters:
                lines.append("   - 对应章节：%s" % "、".join(chapter_path(c) for c in chapters))
    lines.append("")

    lines.append("## 3. 学习者自评（请填写）")
    lines.append("")
    lines.append("- 本次学习级别: ")
    lines.append("- 信心（1-5）: ")
    lines.append("- 最难知识点: ")
    lines.append("- 是否需要更多例子: ")
    lines.append("- 最大的困惑点: ")
    lines.append("")

    lines.append("## 4. 对教程的具体意见（请填写）")
    lines.append("")
    lines.append("- 哪一节看不懂: ")
    lines.append("- 命令跑不通: ")
    lines.append("- 表述不清: ")
    lines.append("")

    lines.append("## 5. 给下一轮的改进建议（每行一条，可留空）")
    lines.append("")
    lines.append("- ")
    lines.append("- ")
    lines.append("")

    lines.append("## 6. 是否需要重测（请填写）")
    lines.append("")
    lines.append("- 是否需要重测: ")
    lines.append("- 需要重测的级别: ")
    lines.append("")

    lines.append("## 7. 自由反馈（请填写）")
    lines.append("")
    lines.append("")
    return "\n".join(lines) + "\n"


def cmd_export_feedback(args):
    """export-feedback：生成本轮反馈包。"""
    bank = load_bank(args.bank)
    data_dir = Path(args.data_dir)
    feedback_dir = Path(args.feedback_dir) if args.feedback_dir else DEFAULT_FEEDBACK_DIR
    records, bad = read_jsonl(data_dir / PROGRESS_FILE)
    if bad:
        print("⚠️ progress.jsonl 有 %d 行无法解析，已忽略。" % bad)
    if not records:
        print("⚠️ 还没有答题记录：反馈包会包含空的统计与错题区。")

    round_no = args.round if args.round else next_round_number(feedback_dir)
    out_path = Path(args.out) if args.out else (feedback_dir / ("round-%d.md" % round_no))

    boundary = round_boundary(feedback_dir, round_no)
    if boundary is not None:
        round_records = []
        for r in records:
            ts = parse_ts(r.get("timestamp"))
            if ts is None or ts >= boundary:
                round_records.append(r)
        if round_records:
            records = round_records

    text = render_feedback_package(bank, records, round_no, feedback_dir, out_path)
    atomic_write_text(out_path, text)
    print("反馈包已生成：%s" % out_path)
    print("统计口径：%d 条答题记录（第 %d 轮）" % (len(records), round_no))
    print("")
    print("请填写反馈包中的第 3~7 节，保存后执行：")
    print("  python3 tools/omp-quiz.py iterate --feedback %s" % out_path)
    return 0


# --------------------------------------------------------------------------
# iterate：生成补强建议 + 追加迭代台账
# --------------------------------------------------------------------------
def feedback_is_empty(data):
    """判断一份反馈是否「其实没填」（只有空占位）。"""
    if not data:
        return True
    if data.get("suggestions"):
        return False
    for key, value in data.items():
        if key in ("suggestions", "free_text", "raw_fields"):
            continue
        if value not in (None, "", False):
            return False
    return not (data.get("free_text") or "").strip()


def chapters_for_text(bank, tag_chapters, text):
    """从自由文本里识别提到的标签或章节，返回对应章节列表。

    识别规则：
      * 文本里出现标签名（如 ``iSH``、``install``）→ 该标签所属章节；
      * 文本里出现章节文件名或章号（如 ``01-安装与第一课.md``、``01 章``）→ 该章节。
    """
    text = str(text or "")
    low = text.lower()
    chapters = []
    for tag, chs in tag_chapters.items():
        if tag.lower() in low:
            for ch in chs:
                if ch not in chapters:
                    chapters.append(ch)
    for level in {q["level"] for q in bank["questions"]}:
        for ch in level_chapters(bank, level):
            stem = ch[:-3] if ch.endswith(".md") else ch
            number = stem.split("-")[0]
            if ch in text or stem in text or re.search(r"(?:第\s*)?%s\s*章" % re.escape(number), text):
                if ch not in chapters:
                    chapters.append(ch)
    return chapters


def build_suggestions(bank, records, feedback_data):
    """依据错题率 + 反馈生成补强建议列表。"""
    stats = stat_records(records)
    tag_chapters = build_tag_chapter_map(bank)
    by_id = {q["id"]: q for q in bank["questions"]}

    wrong_by_tag = {}
    for r in records:
        if r.get("correct"):
            continue
        for tag in record_tags(r):
            wrong_by_tag.setdefault(tag, []).append(r)

    suggestions = []
    for tag, info in weakest_tags(stats["per_tag"], limit=5):
        chapters = tag_chapters.get(tag, [])
        recs = wrong_by_tag.get(tag, [])
        ids = []
        for r in recs:
            qid = record_question_id(r)
            if qid and qid not in ids:
                ids.append(qid)
        levels = level_of_ids(bank, ids)
        stems = [by_id[q]["stem"] for q in ids if q in by_id]
        multi_wrong = [q for q in ids if q in by_id and by_id[q]["type"] == "multi"]
        revise = len(ids)
        add = max(1, min(4, int(round(len(ids) * 0.5)) + 1))
        content = []
        if chapters:
            content.append("在 %s 增加「%s」小节：把 %d 处高频错点整理成对照表"
                           % ("、".join(chapter_path(c) for c in chapters), tag, len(ids)))
        else:
            content.append("题库未给该标签映射章节，请在 %s 级别范围内补充「%s」要点"
                           % ("、".join(levels) if levels else "L1", tag))
        if stems:
            content.append("重点覆盖：%s" % "；".join(s[:46] for s in stems[:3]))
        if multi_wrong:
            content.append("多选题（%s）易错：补充「哪些不该选」的排除说明"
                           % ", ".join(multi_wrong[:3]))
        else:
            content.append("补 1 个可直接复制运行的最小示例（命令 + 预期输出）")
        suggestions.append(
            {
                "tag": tag,
                "chapters": chapters,
                "levels": levels,
                "ids": ids,
                "content": content,
                "revise": revise,
                "add": add,
                "source": "错题率",
            }
        )

    # 反馈驱动的建议（无法从标签推断的，单独列出）
    for item in (feedback_data.get("suggestions") or []):
        chapters = chapters_for_text(bank, tag_chapters, item)
        suggestions.append(
            {
                "tag": "（来自反馈）",
                "chapters": chapters,
                "levels": [],
                "ids": [],
                "content": [item if not chapters else
                            "%s（对应章节：%s）" % (item, "、".join(chapter_path(c) for c in chapters))],
                "revise": 0,
                "add": 1,
                "source": "学习者反馈",
            }
        )
    return suggestions, stats


def render_iteration_entry(round_no, stats, records, suggestions, feedback_data, feedback_path,
                           feedback_count, bank):
    """渲染一轮迭代台账条目。"""
    lines = []
    lines.append("---")
    lines.append("")
    lines.append("## 第 %d 轮 · %s" % (round_no, datetime.now().strftime("%Y-%m-%d %H:%M")))
    lines.append("")
    lines.append("### 暴露的问题")
    if not records:
        lines.append("- 本轮没有答题记录，无法定位弱项（请先运行 `start` / `grade`）。")
    else:
        wl = weakest_level(stats["per_level"])
        if wl:
            lines.append("- 级别 %s（%s）正确率 %s（%d/%d），覆盖 %d 道题 —— 整体最薄弱级别"
                         % (wl["id"], level_meta(bank, wl["id"])["name"],
                            fmt_pct(wl["correct"], wl["attempts"]),
                            wl["correct"], wl["attempts"], wl["coverage"]))
        for tag, info in weakest_tags(stats["per_tag"], limit=3):
            lines.append("- 标签 `%s` 错误率 %s（错 %d/%d 次）" % (
                tag, fmt_pct(info["wrong"], info["attempts"]), info["wrong"], info["attempts"]))
        hard = sorted(
            [r for r in records if not r.get("correct") and int(r.get("difficulty") or 1) >= 3],
            key=lambda r: record_question_id(r),
        )
        if hard:
            lines.append("- 难度偏高的错题：%s" % ", ".join(
                record_question_id(r) for r in hard[:8]))
    lines.append("")

    lines.append("### 补强建议")
    if not suggestions:
        lines.append("- 暂无可自动生成的建议：请先积累答题与反馈记录。")
    for i, s in enumerate(suggestions, 1):
        chapter_txt = "、".join(chapter_path(c) for c in s["chapters"]) or "（待定）"
        lines.append("%d. 【章节 %s ｜ 标签 `%s`】" % (i, chapter_txt, s["tag"]))
        for c in s["content"]:
            lines.append("   - 建议补充：%s" % c)
        if s["ids"]:
            lines.append("   - 关联错题：%s" % ", ".join(s["ids"]))
        lines.append("   - 预计改动：修订 %d 题 / 新增 %d 题" % (s["revise"], s["add"]))
    lines.append("")

    lines.append("### 变更题数")
    revise_total = sum(s["revise"] for s in suggestions)
    add_total = sum(s["add"] for s in suggestions)
    lines.append("- 修订 %d 题 / 新增 %d 题" % (revise_total, add_total))
    lines.append("")

    lines.append("### 反馈要点")
    if not feedback_data or feedback_is_empty(feedback_data):
        lines.append("- 本轮没有学习者反馈（`data/feedback.jsonl` 为空或反馈包未填写）。")
    else:
        if feedback_data.get("level"):
            lines.append("- 学习级别：%s" % feedback_data["level"])
        if feedback_data.get("confidence") not in (None, ""):
            lines.append("- 信心自评：%s / 5" % feedback_data["confidence"])
        if feedback_data.get("hardest_point"):
            lines.append("- 最难知识点：%s" % feedback_data["hardest_point"])
        if feedback_data.get("need_more_examples") not in (None, ""):
            lines.append("- 是否需要更多例子：%s" % yes_no(feedback_data["need_more_examples"]))
        if feedback_data.get("confusion"):
            lines.append("- 最大困惑点：%s" % feedback_data["confusion"])
        for key, label in (("unclear_section", "看不懂的章节"), ("broken_command", "跑不通的命令"),
                           ("unclear_wording", "表述不清的地方")):
            if feedback_data.get(key):
                lines.append("- %s：%s" % (label, feedback_data[key]))
        for item in (feedback_data.get("suggestions") or []):
            lines.append("- 建议：%s" % item)
        if feedback_data.get("need_retest") not in (None, ""):
            lines.append("- 是否需要重测：%s%s" % (
                yes_no(feedback_data["need_retest"]),
                ("（级别：%s）" % feedback_data["retest_levels"]) if feedback_data.get("retest_levels") else ""))
        if feedback_data.get("free_text"):
            lines.append("- 自由反馈：%s" % feedback_data["free_text"].replace("\n", " / "))
    if feedback_path:
        lines.append("- 反馈来源：%s" % feedback_path)
    lines.append("")

    lines.append("### 本轮统计")
    lines.append("- 答题 %d 次，答对 %d 次，正确率 %s"
                 % (stats["total"], stats["correct"], fmt_pct(stats["correct"], stats["total"])))
    lines.append("- 新增 progress 记录 %d 条，新增 feedback 记录 %d 条"
                 % (len(records), feedback_count))
    lines.append("")
    return "\n".join(lines)


def cmd_iterate(args):
    """iterate：读进度 + 反馈 → 生成补强建议 → 原子追加 iteration-log.md。"""
    bank = load_bank(args.bank)
    data_dir = Path(args.data_dir)
    log_path = Path(args.log) if args.log else DEFAULT_LOG
    feedback_dir = Path(args.feedback_dir) if args.feedback_dir else DEFAULT_FEEDBACK_DIR

    records, bad = read_jsonl(data_dir / PROGRESS_FILE)
    if bad:
        print("⚠️ progress.jsonl 有 %d 行无法解析，已忽略。" % bad)
    feedback_records, bad2 = read_jsonl(data_dir / FEEDBACK_FILE)
    if bad2:
        print("⚠️ feedback.jsonl 有 %d 行无法解析，已忽略。" % bad2)

    # 1) 定位反馈包
    feedback_path = Path(args.feedback) if args.feedback else None
    if feedback_path is None:
        files = feedback_round_files(feedback_dir)
        feedback_path = files[-1][1] if files else None
    feedback_data = {}
    new_feedback_record = None
    if feedback_path is not None:
        if not feedback_path.exists():
            raise QuizError("反馈文件不存在：%s" % feedback_path)
        text = feedback_path.read_text(encoding="utf-8")
        feedback_data = parse_feedback_md(text)
        sha = hashlib.sha1(text.encode("utf-8")).hexdigest()
        new_feedback_record = {
            "timestamp": now_iso(),
            "source_file": str(feedback_path),
            "source_sha1": sha,
            "level": feedback_data.get("level", ""),
            "confidence": feedback_data.get("confidence", ""),
            "hardest_point": feedback_data.get("hardest_point", ""),
            "need_more_examples": feedback_data.get("need_more_examples", ""),
            "confusion": feedback_data.get("confusion", ""),
            "unclear_section": feedback_data.get("unclear_section", ""),
            "broken_command": feedback_data.get("broken_command", ""),
            "unclear_wording": feedback_data.get("unclear_wording", ""),
            "need_retest": feedback_data.get("need_retest", ""),
            "retest_levels": feedback_data.get("retest_levels", ""),
            "suggestions": feedback_data.get("suggestions", []),
            "free_text": feedback_data.get("free_text", ""),
        }
        # 去重：同一份反馈内容不重复入库
        if any(r.get("source_sha1") == sha for r in feedback_records):
            new_feedback_record = None
        if feedback_is_empty(feedback_data):
            # 只有占位、没有实质内容 → 不入库，避免污染 feedback.jsonl
            new_feedback_record = None

    # 2) 解析后的反馈写入 data/feedback.jsonl
    feedback_count = 0
    if new_feedback_record is not None:
        append_jsonl(data_dir / FEEDBACK_FILE, new_feedback_record)
        feedback_count = 1
        feedback_records.append(new_feedback_record)

    # 3) 生成补强建议
    suggestions, stats = build_suggestions(bank, records, feedback_data)

    # 4) 原子追加迭代台账（读 → 重组 → 临时文件 → os.replace）
    old_text = read_text_safe(log_path)
    round_no = next_log_round(old_text)
    entry = render_iteration_entry(round_no, stats, records, suggestions, feedback_data,
                                   str(feedback_path) if feedback_path else None,
                                   feedback_count, bank)
    if old_text and not old_text.endswith("\n"):
        old_text += "\n"
    if old_text.strip():
        new_text = old_text + "\n" + entry
    else:
        new_text = ("# omp 入门教程 · 迭代台账（iteration log）\n\n"
                    "> 由 `tools/omp-quiz.py iterate` 自动追加维护。\n\n" + entry)
    atomic_write_text(log_path, new_text)

    print("=" * 60)
    print("  omp 迭代建议（第 %d 轮）" % round_no)
    print("=" * 60)
    if not suggestions:
        print("暂无可生成的建议（缺少答题或反馈数据）。")
    for i, s in enumerate(suggestions, 1):
        chapter_txt = "、".join(chapter_path(c) for c in s["chapters"]) or "（待定）"
        print("%d) 【%s｜%s】修订 %d 题 / 新增 %d 题" % (i, chapter_txt, s["tag"], s["revise"], s["add"]))
        for c in s["content"]:
            print("   - %s" % c)
    print("")
    print("迭代台账已原子追加：%s" % log_path)
    if feedback_count:
        print("反馈已结构化入库：%s" % (data_dir / FEEDBACK_FILE))
    elif feedback_path and not feedback_is_empty(feedback_data):
        print("反馈已存在历史库中（内容未变，未重复写入）：%s" % (data_dir / FEEDBACK_FILE))
    elif feedback_path:
        print("提示：反馈包还没有填写实质内容，未写入 feedback.jsonl。")
    else:
        print("提示：没有找到反馈包，可用 --feedback <文件> 指定。")
    return 0


def next_log_round(log_text):
    """从台账文本里推断下一轮轮次号。"""
    nums = [int(m) for m in re.findall(r"^##\s*第\s*(\d+)\s*轮", log_text or "", re.M)]
    return (max(nums) + 1) if nums else 1


# --------------------------------------------------------------------------
# 命令行
# --------------------------------------------------------------------------
EPILOG = """\
示例：
  python3 tools/omp-quiz.py list
  python3 tools/omp-quiz.py start --level L1 --count 10 --seed 42
  python3 tools/omp-quiz.py start --level L1,L2 --difficulty 2 --tags install,iSH
  python3 tools/omp-quiz.py grade --answers answers.json
  python3 tools/omp-quiz.py report
  python3 tools/omp-quiz.py review --level L1
  python3 tools/omp-quiz.py export-feedback
  python3 tools/omp-quiz.py iterate --feedback feedback/round-1.md

说明：
  * --bank / --data-dir 可放在子命令前后；不给时使用默认路径
    （题库 ../quiz/quiz-bank.json，数据目录 ../data，均相对脚本所在目录）。
  * 所有写操作都是「读 → 重组 → 临时文件 → os.replace」的原子写。
"""


def add_common_args(parser):
    """给子命令挂上 --bank / --data-dir（默认值 SUPPRESS，避免覆盖顶层解析结果）。"""
    parser.add_argument("--bank", default=argparse.SUPPRESS,
                        help="题库 JSON 路径（默认：../quiz/quiz-bank.json，相对脚本目录）")
    parser.add_argument("--data-dir", default=argparse.SUPPRESS,
                        help="数据目录（默认：../data，存放 progress.jsonl / feedback.jsonl）")


def build_parser():
    """构造 argparse 解析器。"""
    ap = argparse.ArgumentParser(
        prog="omp-quiz.py",
        description="omp (oh-my-pi) 入门教程 · 学习闭环工具链：答题 / 判卷 / 报告 / 反馈 / 迭代。",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("--bank", default=str(DEFAULT_BANK),
                    help="题库 JSON 路径（默认：../quiz/quiz-bank.json，相对脚本目录）")
    ap.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR),
                    help="数据目录（默认：../data，存放 progress.jsonl / feedback.jsonl）")

    subs = ap.add_subparsers(dest="command", metavar="<子命令>")

    # ---------------- list
    p_list = subs.add_parser(
        "list", parents=[], help="列出各级别题量、标签与总题数",
        description="列出题库里每个级别的题量、难度分布、章节映射与全部标签。",
        epilog="示例：\n  python3 tools/omp-quiz.py list\n",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(p_list)
    p_list.set_defaults(func=cmd_list)

    # ---------------- start
    p_start = subs.add_parser(
        "start", help="交互答题：抽题 → 逐题作答 → 即时判卷 → 错题聚类 → 学习建议",
        description="交互答题。逐题显示题干与选项，输入字母作答（多选用 A,C），"
                    "每题立即判卷并给出解析；结束时输出得分、错题清单、按 tags 聚类的"
                    "错题统计与下一轮学习建议，并把记录追加到 data/progress.jsonl。",
        epilog="示例：\n"
               "  python3 tools/omp-quiz.py start --level L1 --count 10\n"
               "  python3 tools/omp-quiz.py start --level L1,L2 --count 5 --seed 42\n"
               "  python3 tools/omp-quiz.py start --level L3 --difficulty 3 --tags session\n",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(p_start)
    p_start.add_argument("--level", action="append", metavar="L",
                         help="只练某个级别，可重复或逗号分隔，如 --level L1 --level L2 或 --level L1,L2")
    p_start.add_argument("--count", type=int, metavar="N",
                         help="随机抽 N 道题（默认全部匹配题）")
    p_start.add_argument("--seed", type=int, metavar="S",
                         help="随机种子，固定后可复现同一套抽题")
    p_start.add_argument("--difficulty", type=int, choices=[1, 2, 3], metavar="D",
                         help="只抽难度 D 的题（1 易 / 2 中 / 3 难）")
    p_start.add_argument("--tags", metavar="a,b",
                         help="只抽含这些标签之一的题，如 --tags install,iSH")
    p_start.set_defaults(func=cmd_start)

    # ---------------- grade
    p_grade = subs.add_parser(
        "grade", help="非交互批改：读 answers.json 出报告",
        description="按答案文件批量判卷。答案文件格式：{\"L1-001\": [0], \"L2-003\": [1,2]}，"
                    "键为题目 id，值为 0-based 下标数组。输出与 start 相同的报告，"
                    "记录以 mode=grade 写入 data/progress.jsonl。",
        epilog="示例：\n"
               "  python3 tools/omp-quiz.py grade --answers answers.json\n"
               "  echo '{\"L1-001\": [0]}' > answers.json && python3 tools/omp-quiz.py grade --answers answers.json\n",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(p_grade)
    p_grade.add_argument("--answers", required=True, metavar="FILE",
                         help="答案文件路径（JSON 对象）")
    p_grade.set_defaults(func=cmd_grade)

    # ---------------- report
    p_report = subs.add_parser(
        "report", help="掌握度报告：总体正确率 / 每级掌握度 / 标签错误率排行 / 复习建议",
        description="读取 data/progress.jsonl，输出总答题数、正确率、每个级别的掌握度"
                    "（正确率 + 覆盖题数）、按 tags 的错误率排行、最薄弱级别/标签，"
                    "并给出「标签 → docs 章节」的复习建议。",
        epilog="示例：\n  python3 tools/omp-quiz.py report\n",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(p_report)
    p_report.set_defaults(func=cmd_report)

    # ---------------- review
    p_review = subs.add_parser(
        "review", help="只重做历史做错的题，并单独统计重做正确率",
        description="从 data/progress.jsonl 里找出做错过的题目重新作答；"
                    "结束时单独给出「错题重做正确率」与已订正 / 仍需复习的题目清单。",
        epilog="示例：\n"
               "  python3 tools/omp-quiz.py review\n"
               "  python3 tools/omp-quiz.py review --level L1\n",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(p_review)
    p_review.add_argument("--level", action="append", metavar="L",
                          help="只重做某个级别（可重复或逗号分隔）")
    p_review.set_defaults(func=cmd_review)

    # ---------------- export-feedback
    p_fb = subs.add_parser(
        "export-feedback", help="生成反馈包 Markdown（feedback/round-<N>.md）",
        description="生成本轮反馈包：本次统计 + 错题回顾 + 自评表（信心/难度/是否需要更多例子/"
                    "最困惑的点）+ 自由反馈区 + 给教程作者的改进建议条目。"
                    "填完后用 `iterate --feedback <file>` 吸收。",
        epilog="示例：\n"
               "  python3 tools/omp-quiz.py export-feedback\n"
               "  python3 tools/omp-quiz.py export-feedback --round 2\n",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(p_fb)
    p_fb.add_argument("--round", type=int, metavar="N", help="指定轮次号（默认自动递增）")
    p_fb.add_argument("--out", metavar="FILE", help="指定输出文件路径")
    p_fb.add_argument("--feedback-dir", metavar="DIR",
                      help="反馈包目录（默认：../feedback，相对脚本目录）")
    p_fb.set_defaults(func=cmd_export_feedback)

    # ---------------- iterate
    p_it = subs.add_parser(
        "iterate", help="依据错题率 + 反馈生成补强建议，并原子追加 iteration-log.md",
        description="读取 data/progress.jsonl + data/feedback.jsonl + 最近（或 --feedback 指定）的"
                    "反馈包，按错题率与反馈内容生成补强建议（哪一章、哪个标签、补什么、"
                    "预计新增/修订哪几题），并以「读 → 重组 → 临时文件 → os.replace」原子写"
                    "追加到项目根目录 iteration-log.md；同时把反馈解析成结构化记录写入 "
                    "data/feedback.jsonl。",
        epilog="示例：\n"
               "  python3 tools/omp-quiz.py iterate\n"
               "  python3 tools/omp-quiz.py iterate --feedback feedback/round-1.md\n",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(p_it)
    p_it.add_argument("--feedback", metavar="FILE", help="要吸收的反馈包（默认：feedback/ 下最新一份）")
    p_it.add_argument("--log", metavar="FILE", help="迭代台账路径（默认：项目根目录 iteration-log.md）")
    p_it.add_argument("--feedback-dir", metavar="DIR",
                       help="反馈包目录（默认：../feedback，相对脚本目录）")
    p_it.set_defaults(func=cmd_iterate)

    return ap


def main(argv=None):
    """命令行入口：把 QuizError 转成中文提示 + 非 0 退出码。"""
    ap = build_parser()
    args = ap.parse_args(argv)
    if not getattr(args, "command", None):
        ap.print_help()
        return 0
    try:
        return args.func(args)
    except QuizError as exc:
        print("错误：%s" % exc, file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\n已取消。", file=sys.stderr)
        return 130
    except BrokenPipeError:
        return 0
    except Exception as exc:  # noqa: BLE001 - 兜底：给中文提示，不裸奔栈
        print("内部错误：%s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        print("（这是工具本身的 bug，请把下面的调用栈反馈给教程维护者）", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 3


if __name__ == "__main__":
    sys.exit(main())
