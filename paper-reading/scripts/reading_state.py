"""Explicit, bounded saves for a single paper. Never infer consent from saved text."""
import argparse
import hashlib
import re
from datetime import date
from pathlib import Path
import tempfile
import sys

from quick_report import digest, occupied, replace_file, QUICK, DEEP

DRAFT = "Discussion_Draft.md"
SCORE = "Score.md"
IDEAS = "Research_Ideas.md"
IDEAS_HEADER = "# 科研想法\n\n"
TOPICS = ("待解决问题", "科研想法")
PROGRESS_FIELD = re.compile(
    r"^(?:(?:当前|上次|建议|下一次|下次|已完成|已读|用户|AI|阅读|读前|读后)\s*)*"
    r"(?:页码|PDF\s*页码|章节|位置|范围|评分|路径|模式|进度|读法|起点|阅读计划|问答记录|修改清单)\s*[:：]"
    r"|^(?:读到|已读到|下次从|从第\s*\d+\s*[页章]继续)")


def location(folder, name):
    if not folder.is_dir() or folder.is_symlink() or folder.absolute() != folder.resolve():
        raise ValueError("请选择真实的单篇目录")
    path = folder / name
    if occupied(path) and (path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1):
        raise ValueError("记录文件不能是链接或目录")
    return path


def checked(path, expected):
    if not expected or digest(path) != expected:
        raise ValueError("文件已变化或缺少校验值，请重新检查")


def write_record(path, body, cap, expected=None):
    if cap is not None and len("".join(body.split())) > cap:
        raise ValueError(f"含标题超过 {cap} 字，请先精简")
    raw = body.encode("utf8")
    if expected is None:
        with path.open("xb") as stream:
            stream.write(raw)
    else:
        checked(path, expected)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            new = Path(tmp) / path.name
            new.write_bytes(raw)
            checked(path, expected)
            replace_file(new, path)
    result = hashlib.sha256(raw).hexdigest()
    checked(path, result)
    return result


def header(source):
    if (not source.is_file() or source.is_symlink() or source.suffix.lower() != ".pdf"
            or source.name.lower() in ("quick_reading.pdf", "deep_reading.pdf")):
        raise ValueError("请指定论文原件")
    return "# 讨论进度\n\n原文 SHA-256 " + digest(source) + "\n\n"


def inspect(folder, source):
    path = location(folder, DRAFT)
    raw = path.read_bytes()
    text = raw.decode("utf8")
    if not text.startswith(header(source)):
        raise ValueError("临时记录与原文不一致")
    return hashlib.sha256(raw).hexdigest(), text


def topic_summary(summary):
    """Accept just thematic lists. The author must still review meaning and attribution."""
    rows = {}
    current = None
    for line in summary.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("## "):
            current = line[3:].strip()
            if current not in TOPICS or current in rows:
                raise ValueError("只可各列一次待解决问题和科研想法")
            rows[current] = []
            continue
        if current is None or not line.startswith("- "):
            raise ValueError("请在主题标题下每行用 - 列一个问题或想法")
        item = line[2:].strip()
        if not item or PROGRESS_FIELD.match(item.replace("**", "")):
            raise ValueError("不保存位置、评分或进度字段，只列未解决问题和想法")
        rows[current].append("- " + item)
    if not rows or not all(rows.values()):
        raise ValueError("只保留有实际条目的主题")
    return "\n\n".join("## " + title + "\n\n" + "\n".join(items)
                       for title, items in rows.items())


def save(folder, source, summary, *, requested=False, expected=None, migrate_confirmed=False):
    if not requested or not summary.strip():
        raise ValueError("需用户选择保存进度并提供非空摘要")
    path = location(folder, DRAFT)
    if occupied(path):
        previous, old = inspect(folder, source)
        if previous != expected:
            raise ValueError("先检查旧记录并合并")
        try:
            topic_summary(old[len(header(source)):])
        except ValueError:
            if not migrate_confirmed:
                raise ValueError("旧记录含其他内容，先说明精简范围并取得确认") from None
    return write_record(path, header(source) + topic_summary(summary) + "\n", 2000, expected)


def export_ideas(folder, body, *, requested=False, replace_confirmed=False, expected=None):
    if not requested:
        raise ValueError("须明确要求独立导出科研想法")
    path = location(folder, IDEAS)
    if occupied(path):
        if not replace_confirmed or not expected:
            raise ValueError("已有科研想法文件，须先确认本次替换")
        checked(path, expected)
        if not path.read_text(encoding="utf-8-sig").startswith(IDEAS_HEADER):
            raise ValueError("同名文件格式不符，保留原文件")
    elif replace_confirmed or expected:
        raise ValueError("旧文件不存在，请重新核对导出位置")
    body = body.strip()
    sections = re.split(r"(?m)^##[ \t]+", body)
    if (len(sections) < 2 or sections[0] or re.search(r"(?m)^#\s", body)
            or any(not title.strip() or not detail.strip()
                   for title, _, detail in (s.partition("\n") for s in sections[1:]))):
        raise ValueError("每个科研想法需要一个二级标题及非空正文")
    return write_record(path, IDEAS_HEADER + body + "\n", None, expected)


def clean(folder, source, expected, *, finished=False, confirmed=False):
    if not (finished and confirmed and expected):
        raise ValueError("全篇结束、检查并确认删除后才可清理")
    if inspect(folder, source)[0] != expected:
        raise ValueError("临时记录已变化，请重新核对和确认")
    path = location(folder, DRAFT)
    checked(path, expected)
    path.unlink()


def score(folder, ai, before, after, completed, comment, *, finished=False,
          replace_confirmed=False, expected=None):
    if not finished:
        raise ValueError("尚未确认结束本篇阅读")
    path = location(folder, SCORE)
    present = {name for name in QUICK + DEEP if occupied(location(folder, name))}
    if present not in (set(QUICK), set(DEEP)) or any(not (folder/name).stat().st_size for name in present):
        raise ValueError("需要且只允许一套完整书面报告")
    def fmt(n, user=True):
        if n == ("未提供" if user else "未核实"):
            return n
        if str(n) not in ("1", "2", "3", "4", "5"):
            raise ValueError("评分应为 1–5 的整数")
        return f"{n}/5"
    done = date.fromisoformat(completed)
    if not comment.strip() or len(comment.strip().splitlines()) != 1:
        raise ValueError("请提供一句简短评价")
    body = (f"# 论文阅读评分\n\n- AI 读前评分：{fmt(ai, False)}\n"
            f"- 用户读前评分：{fmt(before)}\n- 用户读后评分：{fmt(after)}\n"
            f"- 阅读完成日期：{done.isoformat()}\n\n## 最终评价\n\n{comment.strip()}\n")
    if occupied(path):
        if not (replace_confirmed and expected and
                path.read_text(encoding="utf8").startswith("# 论文阅读评分\n")):
            raise ValueError("已有评分，未确认更正或旧文件不匹配")
    return write_record(path, body, 200, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    ideas = sub.add_parser("ideas", help="按明确要求单独导出科研想法")
    ideas.add_argument("folder", type=Path)
    ideas.add_argument("body", type=Path)
    ideas.add_argument("--requested", action="store_true", required=True)
    ideas.add_argument("--replace-confirmed", action="store_true")
    ideas.add_argument("--expected")
    for cmd in ("save", "inspect", "clean", "score"):
        p = sub.add_parser(cmd)
        p.add_argument("folder", type=Path)
        if cmd != "score":
            p.add_argument("source", type=Path)
        if cmd != "inspect":
            p.add_argument("--expected", required=cmd == "clean")
        if cmd in ("score", "clean"):
            p.add_argument("--finished", action="store_true", required=True)
        if cmd == "score":
            for item in ("ai", "before", "after", "date", "comment"):
                p.add_argument("--"+item, required=True)
            p.add_argument("--replace-confirmed", action="store_true")
        if cmd == "clean":
            p.add_argument("--confirmed", action="store_true", required=True)
        if cmd == "save":
            p.add_argument("summary", type=Path)
            p.add_argument("--migrate-confirmed", action="store_true")
            p.add_argument("--requested", action="store_true", required=True)
    a = parser.parse_args()
    if a.cmd == "ideas":
        print(export_ideas(a.folder, a.body.read_text(encoding="utf-8-sig"), requested=a.requested,
                           replace_confirmed=a.replace_confirmed, expected=a.expected))
    elif a.cmd == "score":
        print(score(a.folder, a.ai, a.before, a.after, a.date, a.comment,
                    finished=a.finished, replace_confirmed=a.replace_confirmed, expected=a.expected))
    elif a.cmd == "inspect":
        print(*inspect(a.folder, a.source), sep="\n")
    elif a.cmd == "clean":
        clean(a.folder, a.source, a.expected, finished=a.finished, confirmed=a.confirmed)
        print("已删除核对过的临时讨论记录")
    else:
        print(save(a.folder, a.source, a.summary.read_text(encoding="utf-8-sig"),
                   requested=a.requested, expected=a.expected, migrate_confirmed=a.migrate_confirmed))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
