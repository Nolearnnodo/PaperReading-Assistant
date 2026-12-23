"""Check one response from a UTF-8 file or stdin without storing its contents."""
import argparse
from datetime import date
import re
from pathlib import Path
import sys


NAV = re.compile(r"(?m)^---[ \t]*\r?\n\s*📌\s*\*\*下一步\*\*[ \t]*\r?\n")
OLD_NAV = re.compile(r"(?m)^- \*\*下一步\*\*[^\S\r\n]*")


def split_navigation(text):
    """Only a single trailing navigation block is outside the body budget."""
    matches = list(NAV.finditer(text))
    if not matches:
        matches = list(OLD_NAV.finditer(text))
    if not matches:
        return text, None
    m = matches[0]
    note = text[m.end():].strip()
    if (len(matches) != 1 or not note or len("".join(note.split())) > 100
            or re.search(r"(?m)^(?:#{1,6}\s|---\s*$|- \*\*下一步\*\*)", note)):
        return text, ""
    return text[:m.start()].rstrip(), note


NOTE_HEADER = re.compile(
    r"\S(?:[^\r\n]*\S)? 发表刊物：\S(?:[^\r\n]*\S)? (?:[1-9][0-9]{3}|未核实|未提供) "
    r"阅读日期：([0-9]{4}-[0-9]{2}-[0-9]{2}|未提供|未核实) "
    r"个人打分：(?:[1-5]|未提供)->(?:[1-5]|未提供)"
)


def measure(text, mode="skim"):
    if mode == "note":
        lines = text.lstrip("\ufeff").splitlines()
        if len(lines) != 2:
            return 0, False
        header, text = lines
        match = NOTE_HEADER.fullmatch(header)
        if (not match or any(header.count(label) != 1 for label in ("发表刊物：", "阅读日期：", "个人打分："))
                or re.search(r"个人打分|个人评分|读前分|读后分|[1-5]\s*->\s*[1-5]", text)):
            return len("".join(text.split())), False
        if match[1][0].isdigit():
            try:
                date.fromisoformat(match[1])
            except ValueError:
                return len("".join(text.split())), False
    if mode == "skim":
        text, guide = split_navigation(text)
        if guide == "":
            return len("".join(text.split())), False
    count = sum(not c.isspace() for c in text.lstrip("\ufeff"))
    lower, upper = {"skim": (1500, 2500), "note": (1, 300)}[mode]
    valid = lower <= count <= upper
    if mode == "note":
        # Guard against obvious experiment dumps; impact and novelty need a human read.
        valid = valid and not re.search(
            r"\d(?:\.\d+)?\s*(?:[%％]|个百分点|/5\b)|(?:Table|Figure|表|图)\s*\d+"
            r"|(?:准确率|成功率|得分|提升|降低|提高|Recall|F1|AUC|EM)\s*(?:为|至|了|达|到|=|[:：])?\s*\d",
            text, re.I)
    return count, valid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("skim", "note"))
    parser.add_argument("file", nargs="?", type=Path, help="UTF-8 draft, defaults to stdin")
    args = parser.parse_args()
    data = args.file.read_bytes() if args.file else sys.stdin.buffer.read()
    count, valid = measure(data.decode("utf-8-sig"), args.mode)
    print(f"{args.mode}: {count} {'PASS' if valid else 'FAIL'}")
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
