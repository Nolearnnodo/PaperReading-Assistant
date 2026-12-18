"""Read known paper directories on demand. No persistent index or recursive scan."""
import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import sys
import unicodedata

from reading_state import DRAFT, SCORE, QUICK, DEEP, inspect, location, occupied


def read_scores(path):
    text = path.read_text(encoding="utf-8-sig")
    if not text.startswith("# 论文阅读评分\n"):
        raise ValueError("评分文件标题不符")
    values = {}
    for label in ("AI 读前评分", "用户读前评分", "用户读后评分", "阅读完成日期"):
        matches = re.findall(r"(?m)^- " + label + r"：([^\n]+)$", text)
        if len(matches) != 1:
            raise ValueError("评分字段缺失或重复")
        raw = matches[0].strip()
        if label == "阅读完成日期":
            values[label] = date.fromisoformat(raw).isoformat()
        elif re.fullmatch(r"[1-5]/5", raw):
            values[label] = int(raw[0])
        elif raw in ("未核实", "未提供"):
            values[label] = None
        else:
            raise ValueError("评分内容无效")
    return values


def status(folder, source=None):
    # File presence is a clue, not authorization or proof that the source matches.
    files = {n: location(folder, n) for n in QUICK + DEEP + (DRAFT, SCORE)}
    present = {n for n in QUICK + DEEP if occupied(files[n])}
    result = {"报告": "无", "临时记录": "无", "评分": None, "待核对": []}
    if present:
        if present not in (set(QUICK), set(DEEP)) or any(not files[n].stat().st_size for n in present):
            result["待核对"].append("报告残缺或两套并存")
        else:
            group = QUICK if set(QUICK) == present else DEEP
            result["报告"] = "快读" if group == QUICK else "精读"
            with files[group[0]].open(encoding="utf-8-sig") as stream:
                first = stream.readline().strip()
                if first.startswith("# ") and first[2:].strip():
                    result["原题"] = first[2:].strip()
                else:
                    result["待核对"].append("报告缺少原题")
                for line in stream:
                    if line.startswith("## 1."):
                        break
                    fields = [s.strip() for s in line.strip().strip("|").split("|", 1)]
                    if len(fields) == 2 and fields[0] in ("阅读版本", "研究方向", "论文标识与链接"):
                        result[fields[0]] = fields[1]
    if occupied(files[SCORE]):
        if result["报告"] == "无":
            result["待核对"].append("评分缺对应报告")
        try:
            result["评分"] = read_scores(files[SCORE])
        except ValueError:
            result["待核对"].append("评分格式或日期需核对")
    if occupied(files[DRAFT]):
        result["临时记录"] = "未验证"
        if source is not None:
            try:
                inspect(folder, source)
                result["临时记录"] = "原文校验通过"
            except (ValueError, OSError):
                result["待核对"].append("无法确认临时记录与原文一致")
    return result


def summary(folders):
    """Count completed reports once. Do not guess which copy of a repeated title is current."""
    by_title, omitted = {}, Counter()
    for folder in dict.fromkeys(folders):
        try:
            info = status(folder)
        except (OSError, ValueError):
            omitted["目录或文件不可用"] += 1
            continue
        if info["待核对"]:
            omitted["材料异常"] += 1
        elif not info["评分"]:
            omitted["缺少完成评分记录"] += 1
        else:
            key = " ".join(unicodedata.normalize("NFKC", info["原题"]).casefold().split())
            by_title.setdefault(key, []).append(info)
    rows = []
    for group in by_title.values():
        if len(group) == 1:
            rows.extend(group)
        else:
            omitted["同题多份待核对"] += len(group)
    records = [row["评分"] for row in rows]
    def distribution(key):
        return dict(Counter(str(rec[key]) if rec[key] is not None else "缺失" for rec in records))
    def change(key):
        diffs = [rec["用户读后评分"] - rec[key] for rec in records
                 if rec["用户读后评分"] is not None and rec[key] is not None]
        return {"配对数": len(diffs), "平均分差": round(sum(diffs) / len(diffs), 2) if diffs else None,
                "提高": sum(d > 0 for d in diffs), "持平": diffs.count(0), "降低": sum(d < 0 for d in diffs)}
    return {"完成篇数": len(rows), "未纳入目录": dict(omitted),
            "读法": dict(Counter(row["报告"] for row in rows)),
            "方向原始标签": dict(Counter(row.get("研究方向") or "未指定" for row in rows)),
            "评分分布": {k: distribution(k) for k in ("AI 读前评分", "用户读前评分", "用户读后评分")},
            "用户读后减读前": change("用户读前评分"), "用户读后减AI读前": change("AI 读前评分")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    single = commands.add_parser("status")
    single.add_argument("folder", type=Path)
    single.add_argument("--source", type=Path)
    history = commands.add_parser("summary")
    history.add_argument("folders", nargs="+", type=Path)
    args = parser.parse_args()
    data = status(args.folder, args.source) if args.action == "status" else summary(args.folders)
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
