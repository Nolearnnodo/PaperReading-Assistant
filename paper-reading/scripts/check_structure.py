"""Validate one full quick-read Markdown draft. Never writes a file."""
import argparse
from pathlib import Path
import re
import sys
from check_length import split_navigation

REFS = Path(__file__).resolve().parents[1] / "references"


def templates():
    source = (REFS / "paper-types.md").read_text(encoding="utf-8")
    result = {}
    for block in re.split(r"^## ", source, flags=re.M)[1:]:
        name = block.splitlines()[0].strip()
        result[name] = re.findall(r"^\| (\d\.\d) \| ([^|]+?) \|$", block, re.M)
    return result


def sections():
    source = (REFS / "interactive-skimming.md").read_text(encoding="utf-8")
    return re.findall(r"^\| (## \d\. [^|]+?) \|", source, re.M)


def validate(text):
    body, guide = split_navigation(text)
    if guide is None or not guide:
        return ["Missing or invalid next-step guidance"]
    if body != text and "📌" not in text[len(body):] and not guide.endswith(("？", "?")):
        return ["End legacy guidance with a question"]
    text = body
    lines = [line.strip() for line in text.lstrip("\ufeff").splitlines() if line.strip()]
    if len(lines) < 2 or not re.fullmatch(r"# .+", lines[0]):
        return ["Missing paper title"]
    kind = lines[1][len("**论文类型**"):].strip()
    formats = templates()
    if not lines[1].startswith("**论文类型**") or kind not in formats:
        return ["Missing or invalid primary paper type"]
    first = 2
    if len(lines) > 2 and lines[2].startswith("**次要类型**"):
        secondary = lines[2][len("**次要类型**"):].strip()
        if secondary not in formats or secondary == kind:
            return ["Invalid secondary paper type"]
        first += 1

    expected = []
    for index, section in enumerate(sections(), 1):
        expected.append(section)
        expected.extend(f"### {num} {label}" for num, label in formats[kind]
                        if num.startswith(f"{index}."))
    positions = [n for n in range(first, len(lines)) if re.match(r"^#{1,6}\s", lines[n])]
    headings = [lines[n] for n in positions]
    if not positions or positions[0] != first or headings != expected:
        for n, title in enumerate(expected):
            if n >= len(headings) or headings[n] != title:
                return [f"Heading {n + 1} should be {title}"]
        return ["Unexpected heading or text before section 1"]
    errors = []
    for start, end in zip(positions, positions[1:]):
        if lines[start].startswith("### ") and end == start + 1:
            errors.append("Empty subsection: " + lines[start])
    closing = lines[positions[-1] + 1:]
    labels = ("一句话贡献", "阅读价值重评", "是否值得深读")
    if len(closing) != 3 or any(not re.fullmatch(r"- \*\*" + label + r"\*\*\s*.+", line)
                                for label, line in zip(labels, closing)):
        errors.append("Expected three closing bullets before navigation")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path)
    file = parser.parse_args().file
    raw = file.read_bytes() if file else sys.stdin.buffer.read()
    errors = validate(raw.decode("utf-8-sig"))
    print("\n".join(errors) if errors else "Structure: PASS")
    sys.exit(int(bool(errors)))
