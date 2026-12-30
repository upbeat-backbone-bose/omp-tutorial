#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 omp 学习控制台（单文件 HTML）。

用法：
    python3 tools/build-console.py                      # 用默认题库与模板
    python3 tools/build-console.py --bank quiz/quiz-bank.json
    python3 tools/build-console.py --template tools/console.template.html --out tools/console.html

做什么：
  1. 读取题库 JSON（默认 ../quiz/quiz-bank.json，相对脚本目录）；
  2. 读取模板 console.template.html（默认同目录）；
  3. 把题库 **内嵌** 进模板的 __QUIZ_BANK_JSON__ 占位符
     （避免用 file:// 打开时 fetch 被 CORS 拦）；
  4. 原子写出单文件 console.html（默认 tools/console.html），可直接在浏览器内预览。

仅使用 Python 3 标准库。
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
DEFAULT_BANK = PROJECT_ROOT / "quiz" / "quiz-bank.json"
DEFAULT_TEMPLATE = SCRIPT_DIR / "console.template.html"
DEFAULT_OUT = SCRIPT_DIR / "console.html"
PLACEHOLDER = "__QUIZ_BANK_JSON__"


class BuildError(Exception):
    """面向用户的可读错误。"""


def atomic_write_text(path, text, encoding="utf-8"):
    """原子写文本：临时文件 → fsync → os.replace（与 omp-quiz.py 同一套写法）。"""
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


def load_bank(path):
    """读取并校验题库 JSON。"""
    path = Path(path)
    if not path.exists():
        raise BuildError(
            "题库文件不存在：%s\n"
            "  提示：默认路径为 %s（相对脚本目录）；可用 --bank <路径> 指定其它题库。" % (path, DEFAULT_BANK)
        )
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise BuildError("无法读取题库文件 %s：%s" % (path, exc))
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise BuildError(
            "题库 JSON 解析失败：%s\n  第 %d 行第 %d 列：%s" % (path, exc.lineno, exc.colno, exc.msg)
        )
    if not isinstance(data, dict):
        raise BuildError("题库格式错误：%s 的顶层必须是 JSON 对象。" % path)
    questions = data.get("questions")
    if not isinstance(questions, list) or not questions:
        raise BuildError("题库格式错误：%s 的 questions 必须是非空数组。" % path)
    meta = data.get("meta") or {}
    levels = []
    for lv in (meta.get("levels") or []):
        if isinstance(lv, dict) and lv.get("id"):
            levels.append(lv)
    return {"meta": meta, "questions": questions, "levels": levels}


def embed_json(obj):
    """把对象转成可安全嵌入 <script> 的 JSON 字面量。

    关键处理：
      * ``</script>`` → ``<\\/script>``（否则会提前闭合 script 标签）；
      * U+2028 / U+2029 → \\u2028 / \\u2029（旧 JS 引擎里的行分隔符陷阱）；
      * 保留中文（ensure_ascii=False），不转义 HTML 特殊字符以外的内容。
    """
    text = json.dumps(obj, ensure_ascii=False)
    text = text.replace("</", "<\\/")
    text = text.replace("<!--", "<\\!--")
    text = text.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return text


def build(bank_path, template_path, out_path):
    """构建单文件控制台，返回 (输出路径, 题数, 字节数)。"""
    bank = load_bank(bank_path)
    template_path = Path(template_path)
    if not template_path.exists():
        raise BuildError("模板文件不存在：%s" % template_path)
    try:
        html = template_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise BuildError("无法读取模板文件 %s：%s" % (template_path, exc))
    if PLACEHOLDER not in html:
        raise BuildError(
            "模板里找不到占位符 %s：%s\n  提示：模板中需要有一行 const QUIZ_BANK = %s;"
            % (PLACEHOLDER, template_path, PLACEHOLDER)
        )
    payload = embed_json(bank)
    html = html.replace(PLACEHOLDER, payload)
    atomic_write_text(out_path, html)
    return out_path, len(bank["questions"]), len(html.encode("utf-8"))


def main(argv=None):
    """命令行入口。"""
    ap = argparse.ArgumentParser(
        prog="build-console.py",
        description="把题库内嵌进模板，生成单文件网页学习控制台 console.html。",
        epilog="示例：\n"
               "  python3 tools/build-console.py\n"
               "  python3 tools/build-console.py --bank quiz/quiz-bank.json --out tools/console.html\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("--bank", default=str(DEFAULT_BANK),
                    help="题库 JSON 路径（默认：../quiz/quiz-bank.json，相对脚本目录）")
    ap.add_argument("--template", default=str(DEFAULT_TEMPLATE),
                    help="HTML 模板路径（默认：同目录 console.template.html）")
    ap.add_argument("--out", default=str(DEFAULT_OUT),
                    help="输出文件路径（默认：同目录 console.html）")
    args = ap.parse_args(argv)
    try:
        out, count, size = build(args.bank, args.template, args.out)
    except BuildError as exc:
        print("错误：%s" % exc, file=sys.stderr)
        return 2
    except OSError as exc:
        print("错误：写入 %s 失败：%s" % (args.out, exc), file=sys.stderr)
        return 3
    print("控制台已生成：%s" % out)
    print("内嵌题库：%d 题 ｜ 文件大小：%.1f KB" % (count, size / 1024.0))
    print("预览：用浏览器直接打开 console.html 即可。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
