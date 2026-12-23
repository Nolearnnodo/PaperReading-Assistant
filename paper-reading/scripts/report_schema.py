"""Quick report outline and Markdown checks. No files are changed here."""
import re
from datetime import date
from check_structure import templates

FIELDS = ("论文标题", "论文类型", "研究方向", "阅读版本", "作者与团队", "核心成员学术背景",
          "发表时间", "发表刊物或会议", "刊会评级", "展示形式与获奖", "当前引用量",
          "论文标识与链接", "开源资源", "论文阅读日期", "报告生成日期", "预计阅读用时")
MAIN = ("论文档案", "研究背景与问题定义", "核心思想与技术方案", "实验设计与结果分析",
        "批判性评价与科研启发", "核心收获", "参考资料")
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^\s()]+)\)")
IMAGE = re.compile(r"!\[([^\]]+)\]\((assets/[A-Za-z0-9_-]+\.(?:png|jpg|jpeg))\)")
SCREENSHOT = re.compile(r"原文截图（PDF 第 ([1-9]\d*) 页(?:，[^）]+)?）。\S.*")
EMPTY_REF = "未核实到可列出的相关工作。"


LEGACY_REQUIRED = {
    "3.1": ("实验目的", "数据集与任务", "对比基线", "模型规模与训练配置", "训练成本与硬件"),
    "3.2": ("主要实验结果",),
    "3.3": ("泛化与鲁棒性",),
    "4.3": ("实验公平性",),
    "4.4": ("研究假设", "验证方案"),
}


# Each evidence section has a heading and the questions that must be answered.
# Optional facts (e.g. GPU hours) are not mandatory fields.
EVIDENCE = {
    "Methodology": ("实验设计与结果分析",
        ("Setup and Controls｜实验设置与对照", "实验目的", "数据集与任务", "对比基线"),
        ("Main Results｜主要实验结果", "主要实验结果"),
        ("Ablations and Checks｜消融与补充验证", "验证范围"), "实验公平性"),
    "Survey": ("文献覆盖与综合分析",
        ("Literature Coverage｜文献覆盖与证据来源", "文献范围", "证据来源"),
        ("Synthesis｜综合研究发现", "综合发现"),
        ("Disagreements and Gaps｜研究分歧与证据缺口", "证据缺口"), "选文偏差"),
    "Benchmark": ("评测设计与能力分析",
        ("Evaluation Protocol｜评测协议与参评对象", "评测协议", "参评对象"),
        ("Evaluation Results｜主要评测结果", "评测结果"),
        ("Validity and Limits｜评测有效性与局限", "评测局限"), "评测可比性"),
    "Dataset": ("数据质量与应用验证",
        ("Distribution and Quality Control｜数据分布与质量控制", "数据分布", "质量控制"),
        ("Quality and Utility｜数据质量与应用效果", "质量证据"),
        ("Bias and Scope｜偏差与适用边界", "适用边界"), "数据代表性"),
    "System": ("系统验证与性能分析",
        ("Deployment and Workload｜部署环境与工作负载", "部署环境", "工作负载"),
        ("Performance and Cost｜系统性能与资源开销", "性能与开销"),
        ("Scaling and Reliability｜扩展性与可靠性", "运行边界"), "负载可比性"),
    "Theory": ("理论结果与证明分析",
        ("Assumptions｜基本假设与成立条件", "基本假设", "成立条件"),
        ("Theorem and Proof｜核心定理与证明思路", "理论结论", "证明思路"),
        ("Limits and Counterexamples｜理论边界与反例", "理论边界"), "假设适用性"),
    "Empirical Study": ("研究设计与实证发现",
        ("Design and Controls｜研究对象与变量控制", "研究对象", "变量控制"),
        ("Findings｜主要实证发现", "实证发现"),
        ("Robustness and Confounding｜稳健性与混杂因素", "混杂因素"), "推断有效性"),
    "Position Paper": ("论据与观点分析",
        ("Supporting Evidence｜核心论据与证据来源", "核心论据", "证据来源"),
        ("Argument and Conclusions｜主要论证与结论", "论证与结论"),
        ("Counterarguments｜反方观点与争议", "争议边界"), "论证充分性"),
}


def requirements(kind):
    spec = EVIDENCE[kind.split("（")[0]]
    return {**{f"3.{n}": spec[n][1:] for n in range(1, 4)},
            "4.3": (spec[4],), "4.4": ("研究假设", "验证方案")}


def sections(kind, *, symbols=False, legacy=False):
    labels = dict(templates()[kind])
    titles = list(MAIN)
    sub = [[], ["Background｜研究背景", "Motivation｜研究动机", labels["1.2"]],
           [labels[f"2.{i}"] for i in range(1, 6)],
           [labels["3.1"], labels["3.2"], "Additional Findings｜非主要实验成果"],
           ["Strengths｜主要优势", "Limitations｜论文局限", labels["4.1"], labels["4.2"]], [], []]
    if symbols or legacy:
        sub[2].append("Mathematical Formulation｜数学表达与符号对照")
    if not legacy:
        spec = EVIDENCE[kind.split("（")[0]]
        titles[3] = spec[0]
        sub[3] = [part[0] for part in spec[1:4]]
        sub[4][2] = "Critical Assessment｜" + spec[4]
    for i, title in enumerate(titles):
        yield f"## {i}. {title}"
        for j, label in enumerate(sub[i], 1):
            yield f"### {i}.{j} {label}"


def outline(kind, *, symbols=False):
    required = requirements(kind)
    out = ["# {论文原题}"]
    for h in sections(kind, symbols=symbols):
        out.append(h)
        if h.startswith("## 0."):
            values = {"论文类型": kind, "报告生成日期": date.today().isoformat(),
                      "论文阅读日期": "未提供", "预计阅读用时": "8–10 分钟"}
            out.append("| 项目 | 内容 |\n| --- | --- |\n" + "\n".join(
                f"| {name} | {values.get(name, '{待填}')} |" for name in FIELDS))
        elif h.split()[1] in required:
            out.extend(f"**{label}**　{{待填}}" for label in required[h.split()[1]])
        elif h.startswith("### 2.2 "):
            out += ["{待填}", "![原文截图（PDF 第 1 页，{待填}）。{待填}](assets/source.png)"]
        elif h.startswith("### 2.6"):
            out += ["{待填}", "| 符号 | 含义 |\n| --- | --- |\n| $x$ | {待填} |"]
        elif h.startswith("## 6."):
            out.append("- [标题](https://example.org) {待填}")
        elif h.startswith(("###", "## 5.")):
            out.append("{待填}")
    return "\n\n".join(out) + "\n"


def cells(line):
    return [c.strip() for c in line.strip()[1:-1].split("|")]


def blocks(text):
    """Limited dialect shared by length check and PDF rendering."""
    lines = text.splitlines()
    table = []
    for raw in [*lines, ""]:
        line = raw.strip()
        if line.startswith("|") and line.endswith("|"):
            table.append(cells(line))
            continue
        if table:
            if (len(table) < 3 or not 2 <= len(table[0]) <= 5 or
                    not all(re.fullmatch(r":?-{3,}:?", c) for c in table[1]) or
                    any(len(row) != len(table[0]) for row in table)):
                raise ValueError("表格应有 2–5 列、表头、分隔行、数据行，列数须相同")
            yield "table", [table[0], *table[2:]]
            table = []
        if not line:
            continue
        if line.startswith("#"):
            yield "heading", line
        elif line.startswith("[原文截图"):
            link = IMAGE.fullmatch("!" + line)
            if not link or not SCREENSHOT.fullmatch(link[1]) or not link[2].endswith(".png"):
                raise ValueError("原文截图链接须独占一行并附页码及解读")
            yield "source_link", link.groups()
        elif line.startswith("!["):
            if not IMAGE.fullmatch(line):
                raise ValueError("图须独占一行且使用 ![图注](assets/fig-1.png)")
            yield "figure", IMAGE.fullmatch(line).groups()
        elif line.startswith("$$"):
            if not line.endswith("$$") or len(line) <= 4:
                raise ValueError("独立公式使用同一行的 $$...$$")
            yield "formula", line[2:-2]
        elif line == "<!-- experiment-data -->":
            yield "exclude", ""
        elif line.startswith(("<", chr(96)*3, ">", "|")) or "![" in line:
            raise ValueError("请按报告 Markdown 规范撰写：" + line[:50])
        else:
            yield "text", line


def measure(text, *, deep=False):
    total, section, skip = 0, -1, False
    for tag, body in blocks(text):
        if skip and tag != "table":
            raise ValueError("experiment-data 标记后必须紧接实验数据表")
        if tag == "heading":
            if body.startswith("## "):
                section = int(body.split()[1].rstrip("."))
            continue
        if tag == "exclude":
            if section != (4 if deep else 3):
                raise ValueError("实验表格标记仅用于实验章")
            skip = True
            continue
        if skip:
            skip = False
            continue
        if section not in ((1, 2, 3, 4, 5, 6, 8) if deep else range(1, 6)):
            continue
        if tag == "table":
            body = "".join("".join(row) for row in body)
        if tag == "source_link":
            continue
        if tag == "figure":
            if deep:
                continue
            body = body[0]
        body = LINK.sub(r"\1", body).removeprefix("- ").replace("**", "").replace("$", "")
        total += len("".join(body.split()))
    if skip:
        raise ValueError("缺少实验数据表")
    return total


def validate(text):
    data = list(blocks(text))
    if not data or not text.strip().startswith("# ") or "{待填}" in text or "{论文原题}" in text:
        raise ValueError("缺少标题或仍有占位符")
    if re.search(r"TL\s*;?\s*DR|读前评分|初始评分|最终评分|阅读价值重评|进一步阅读建议|阅读价值\s*\d/5", text, re.I):
        raise ValueError("分数、重评和后续读法只在对话中提供，报告不含 TL;DR")
    if len(data) < 3 or data[2][0] != "table":
        raise ValueError("缺少论文档案表")
    table = data[2][1][1:]
    if (any(len(row) != 2 or not row[1] for row in table) or
            tuple(row[0] for row in table) != FIELDS):
        raise ValueError("请保留论文档案全部字段并逐行填写")
    if table[0][1] != text.strip().splitlines()[0][2:].strip():
        raise ValueError("标题与论文档案中的原题不一致")
    kind = table[1][1].split("；")[0].strip()
    if kind not in templates():
        raise ValueError("论文类型使用分类模板全称，次类型用全角分号分隔")
    heads = [x for tag,x in data if tag == "heading"]
    legacy = "### 3.3 Additional Findings｜非主要实验成果" in heads
    required = LEGACY_REQUIRED if legacy else requirements(kind)
    has_math = any(h.startswith("### 2.6 ") for h in heads)
    expected = list(sections(kind, symbols=has_math, legacy=legacy))
    discussion = "## 6. 阅读讨论与科研思考"
    refs_heading = expected[-1]
    if discussion in heads:
        refs_heading = "## 7. 参考资料"
        expected[-1:] = [discussion, refs_heading]
        notes = text.split(discussion, 1)[1].split(refs_heading, 1)[0]
        if not notes.strip():
            raise ValueError("快读讨论不能为空")
    if heads[1:] != expected:
        raise ValueError("章节标题或顺序与模板不一致，请用 template 查看")
    h, refs, symbols = "", [], False
    has_screenshot = False
    found = {key: [] for key in required}
    survey_sources = set()
    for i,(tag,x) in enumerate(data):
        if tag == "heading":
            h = x
            if h.startswith(("### ", "## 5.")) and data[i+1][0] == "heading":
                raise ValueError("空小节：" + h)
        elif tag == "figure" and x[0].startswith("原文截图"):
            if not h.startswith(("### 1.", "### 2.", "### 3.", "### 4.", "## 5.")):
                raise ValueError("原文截图应插在正文第 1–5 部分")
            if not SCREENSHOT.fullmatch(x[0]) or not x[1].endswith(".png"):
                raise ValueError("请使用 ![原文截图（PDF 第 2 页，Figure 1）。中文解读](assets/source.png)")
            has_screenshot = True
        elif tag == "text" and h.startswith("### ") and h.split()[1] in required:
            key = h.split()[1]
            if not legacy and kind.startswith("Survey") and key == "3.2":
                extra = re.match(r"^(?:- )?\*\*(作者实测|被引研究)\*\*(.*)$", x)
                if extra:
                    if not extra[2].strip(" ：:　"):
                        raise ValueError("3.2 缺少内容：" + extra[1])
                    survey_sources.add(extra[1])
            for label in required[key]:
                match = re.fullmatch(r"(?:- )?\*\*" + label + r"\*\*[\s：:]*([^\s：:].*)", x)
                if match and (legacy or match[1].strip("。 .") not in ("", "不适用", "未披露", "未核实", "无")):
                    found[key].append(label)
        elif tag == "table" and h.startswith("### 2.6") and x[0][:2] == ["符号", "含义"]:
            symbols = all(row[0] and row[1] for row in x[1:])
        elif h == refs_heading:
            if tag != "text":
                raise ValueError("每条参考资料单独一行")
            refs.append(x)
    if "作者实测" in survey_sources and "被引研究" not in survey_sources:
        raise ValueError("3.2 综述含作者实测时须另列被引研究，区分来源")
    for key, labels in required.items():
        missing = [s for s in labels if s not in found[key]]
        if missing:
            raise ValueError(f"{key} 缺少必填项或内容：" + "、".join(missing))
    if tuple(found["4.4"]) not in (required["4.4"], required["4.4"] * 2):
        raise ValueError("4.4 需要 1–2 组研究假设及验证方案")
    if not has_screenshot:
        raise ValueError("正文须嵌入至少一张原文截图，请先用 crop 从论文 PDF 裁图")
    if has_math and not symbols:
        raise ValueError("2.6 需要符号与含义对照表")
    if refs != [EMPTY_REF]:
        if len(refs) != len(set(refs)):
            raise ValueError("重复的参考资料")
        if not 1 <= len(refs) <= 10:
            raise ValueError("参考资料最多 10 项")
        for line in refs:
            m = LINK.match(line.removeprefix("- "))
            if not m or not line.removeprefix("- ")[m.end():].strip() or "example.org" in line:
                raise ValueError("参考资料须有有效论文链接和关联说明")
            if len(re.findall(r"[。！？]+", line.removeprefix("- ")[m.end():])) > 2:
                raise ValueError("关联说明限 1–2 句")
    return measure(text)
