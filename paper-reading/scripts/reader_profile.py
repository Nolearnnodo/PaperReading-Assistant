"""Small, local reader preferences. Only the knowledge section supports automatic edits."""
import argparse
from pathlib import Path
import re
import sys

from reading_state import location, digest, checked, write_record

NAME = "Reader_Profile.md"
TITLE = "# 个人阅读配置"
SWITCH = "启用个人配置"
AUTO = "自动更新知识掌握程度"
KNOWLEDGE = "知识掌握程度"
PRIORITY = "已确认的阅读优先级建议"
DEFAULT = f"""{TITLE}

- {SWITCH}：否
- {AUTO}：是

## 研究方向

- 未指定

## 阅读与表达偏好

- 未指定

## 希望补充的知识

- 未指定

## {KNOWLEDGE}

- 暂无

## {PRIORITY}

- 暂无
"""


def initialize(folder):
    return write_record(location(folder, NAME), DEFAULT, None)


def flag(text, key):
    matches = re.findall(r"(?m)^- " + key + r"：(.*)$", text)
    if len(matches) != 1 or matches[0] not in ("是", "否"):
        raise ValueError("配置开关缺失或冲突")
    return matches[0] == "是"


def update(folder, section, items, expected, *, confirmed=False):
    path = location(folder, NAME)
    checked(path, expected)
    text = path.read_text(encoding="utf-8-sig")
    if not text.startswith(TITLE + "\n") or not flag(text, SWITCH):
        raise ValueError("个人配置未启用或格式不符")
    if section == KNOWLEDGE:
        if not flag(text, AUTO) and not confirmed:
            raise ValueError("知识自动更新已关闭")
    elif section != PRIORITY or not confirmed:
        raise ValueError("阅读优先级调整须在用户确认后执行")
    items = items.strip()
    lines = items.splitlines()
    if not lines or any(not re.fullmatch(r"- \S.*", line) or
                        line.startswith(("- " + SWITCH, "- " + AUTO)) for line in lines):
        raise ValueError("仅接收非空的单行列表条目")
    headings = list(re.finditer(r"(?m)^## " + section + r"$", text))
    if len(headings) != 1:
        raise ValueError("配置标题缺失或重复")
    start = headings[0].end()
    tail = text.find("\n#", start)
    rest = "" if tail < 0 else "\n" + text[tail:]
    return write_record(path, text[:start] + "\n\n" + items + rest + ("" if rest else "\n"),
                        None, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("init", "check", "knowledge", "priority"):
        cmd = sub.add_parser(action)
        cmd.add_argument("folder", type=Path)
        if action in ("knowledge", "priority"):
            cmd.add_argument("items", type=Path)
            cmd.add_argument("--expected", required=True)
            cmd.add_argument("--confirmed", action="store_true", required=action == "priority")
    args = parser.parse_args()
    if args.action == "init":
        print(initialize(args.folder))
    elif args.action == "check":
        path = location(args.folder, NAME)
        print(digest(path))
    else:
        section = KNOWLEDGE if args.action == "knowledge" else PRIORITY
        print(update(args.folder, section, args.items.read_text(encoding="utf-8-sig"),
                     args.expected, confirmed=args.confirmed))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
