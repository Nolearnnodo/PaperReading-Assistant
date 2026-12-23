"""Typed deep-report templates and structural checks, independent of publication."""
import re
from datetime import date
from report_schema import FIELDS, LINK, EMPTY_REF, SCREENSHOT, blocks, measure, templates

FIRST = "先直出报告再阅读重点并开展分析讨论"
SELF = "先自主阅读原文并分析讨论，再生成报告"
MODES = {"A+C": FIRST, "B+C": SELF, FIRST: FIRST, SELF: SELF}
ORIGINS = {"User": "用户独立提出", "AI": "AI 独立提出", "Joint": "双方讨论形成"}


def localize_labels(text):
    """Convert only known fields in an approved draft, never arbitrary quoted text."""
    section = ""
    out = []
    for line in text.splitlines(keepends=True):
        if line.startswith(("## ", "### ")):
            section = line.split()[1]
        if section == "0.":
            line = re.sub(r"^(\| 阅读模式 \| )([AB]\+C)( \|)$",
                          lambda m: m[1] + MODES[m[2]] + m[3], line)
        if section == "7.4":
            line = re.sub(r"^(\*\*来源\*\*[ \t　]*)(User|AI|Joint)$",
                          lambda m: m[1] + ORIGINS[m[2]], line)
        out.append(line)
    return "".join(out)


MAIN = (
    "Paper Profile｜论文档案", "Background & Motivation｜研究背景与动机",
    "Related Work｜相关工作与技术演进", "Methodology｜核心思想与技术方案",
    "Experiments｜实验设计与结果分析", "Critical Thinking｜批判性评价",
    "Research Inspiration｜科研启发", "Reading Discussion & Research Reflections｜阅读讨论与科研思考",
    "Summary｜总结与核心收获", "References｜参考资料")
ARCHIVE = FIELDS + ("原文结构", "阅读模式", "技术关键词", "前置知识")
IDEA = ("产生日期", "研究缺口", "动机", "假设", "技术路线", "验证实验与对照",
        "预期现象", "否证条件", "已有工作核查", "风险")
CLAIMS = ["作者主张", "原文证据", "独立判断", "主要缺口"]
NAV = ["章节", "预计分钟", "阅读重点", "原文位置"]
EMPTY_DISCUSSION = "尚未开展阅读讨论。"
EMPTY_IDEA = "暂无可靠切入点。"
EXPERIMENTS = (
    "Experimental Objectives｜实验目的", "Datasets & Tasks｜数据集与任务",
    "Baselines｜对比基线", "Evaluation Metrics｜评价指标", "Experimental Settings｜实验配置",
    "Main Results｜主要实验结果", "Ablation Study｜消融实验", "Sensitivity Analysis｜敏感性分析",
    "Generalization & Robustness｜泛化与鲁棒性", "Efficiency Analysis｜效率与成本分析",
    "Case Study｜案例研究", "Failure Case Analysis｜失败案例分析", "Additional Experiments｜附录及补充实验")
EVIDENCE = {
    "Methodology": EXPERIMENTS,
    "Survey": ("Search Scope｜检索与覆盖", "Inclusion Rules｜纳入与排除", "Coverage Bias｜覆盖偏差",
               "Evidence Synthesis｜文献比较与主要发现", "Original Studies｜自有实证"),
    "Benchmark": ("Task Sampling｜任务采样", "Evaluation Setup｜评测配置与预算", "Ranking｜主要结果与排名",
                  "Judge Validity｜评分器有效性", "Contamination｜污染与饱和", "Error Analysis｜误差分析"),
    "Dataset": ("Data Profile｜规模与分布", "Quality Audit｜质量与偏差", "Agreement｜标注一致性",
                "Baseline Evaluation｜基线评测", "Transfer｜迁移与局限"),
    "System": ("Workloads｜工作负载与硬件", "Comparisons｜系统对照", "Performance｜性能与开销",
               "Scaling｜扩展性与瓶颈", "Reliability｜故障与可靠性"),
    "Theory": ("Conditions｜成立条件", "Proof Audit｜证明关键环节", "Bounds｜界与紧致性",
               "Counterexamples｜反例与边界", "Empirical Checks｜数值验证"),
    "Empirical Study": ("Design｜样本与控制", "Measures｜测量口径", "Effects｜效应与不确定性",
                        "Confounders｜混杂与因果解释", "Robustness｜稳健性检验"),
    "Position Paper": ("Premises｜论据来源", "Evidence｜核心论证", "Counterarguments｜反方观点",
                       "Implications｜推论与边界", "Tests｜可检验预测")}


def labels(kind):
    base = dict(templates()[kind])
    name = kind.split("（")[0]
    methods = tuple(base[f"2.{i}"] for i in range(1, 6))
    if name == "Methodology":
        methods = (base["2.1"], "Method Overview｜方法总览", base["2.3"], "Module Details｜核心模块详解",
                   "Mathematical Formulation｜数学建模与公式推导", base["2.4"], "Training & Inference｜训练与推理",
                   "Worked Example｜完整运行案例", "Complexity Analysis｜复杂度分析", base["2.5"])
    return {
        1: ("Research Background｜研究背景", "Prerequisites｜前置知识", "Motivation｜研究动机",
            base["1.2"], base["1.3"], "Research Objectives｜研究目标"),
        2: ("Technical Evolution｜技术演进", "Representative Methods｜代表性方法",
            "Limitations of Existing Methods｜已有方法的局限", "Relationship to Prior Work｜本文与已有工作的关系"),
        3: methods, 4: EVIDENCE[name],
        5: ("Strengths｜主要优势", "Author-Reported Limitations｜作者自述局限", "Independent Critique｜独立批判性分析",
            "Novelty Assessment｜创新性分析", "Experimental Fairness｜实验公平性",
            "Evidence Assessment｜结论与证据充分性", "Alternative Explanations｜替代解释",
            "Scope & Boundaries｜适用范围与边界"),
        6: ("Transferable Insights｜可迁移的研究思想", "Open Problems｜尚未解决的问题",
            "Research Opportunities｜潜在研究方向", "Research Hypotheses｜研究假设与验证方案",
            "Relevance to My Research｜与个人研究方向的联系"),
        7: ("Reading Questions｜阅读疑问与解答", "Personal Observations｜个人观察与科研直觉",
            "Critical Discussions｜关键争议与深入讨论", "Research Ideas from Discussion｜讨论中产生的研究想法",
            "Changes in Understanding｜认识的变化", "Unresolved Questions｜待解决问题"),
        8: ("Key Contributions｜核心贡献", "Key Takeaways｜核心收获", "Remaining Questions｜遗留问题")}


def sections(kind):
    subs = labels(kind)
    for i, name in enumerate(MAIN):
        yield f"## {i}. {name}"
        for j, sub in enumerate(subs.get(i, ()), 1):
            yield f"### {i}.{j} {sub}"


def table(keys, rows):
    def row(values):
        return "| " + " | ".join(values) + " |"
    return "\n".join(map(row, [keys, ["---"] * len(keys), *rows]))


def deep_outline(kind, mode, discussion=False, direction=False):
    out = ["# {论文原题}"]
    profile = {"论文标题": "{论文原题}", "论文类型": kind, "阅读模式": MODES[mode], "论文阅读日期": "未提供",
               "报告生成日期": date.today().isoformat(), "预计阅读用时": "{待填} 分钟"}
    for h in sections(kind):
        n = h.split()[1]
        if (n == "6.5" and not direction) or (n.startswith("7.") and n != "7." and not discussion):
            continue
        out.append(h)
        if n == "0.":
            out.append(table(("项目", "内容"), [(k, profile.get(k, "{待填}")) for k in ARCHIVE]))
            out.append("**阅读导航**")
            out.append(table(NAV, [(str(i), "{待填}", "{待填}", "{待填}") for i in range(1, 9)]))
        elif n == "3.2":
            out.extend(["{待填}", "![原文截图（PDF 第 1 页，{待填}）。{待填}](assets/deep-source.png)"])
        elif n == "5.6":
            out.extend(f"**{label}**　{{待填}}" for label in CLAIMS)
        elif n == "6.4":
            out.extend("**" + key + "**　{待填}" for key in IDEA)
        elif n == "7." and not discussion:
            out.append(EMPTY_DISCUSSION)
        elif n == "7.4":
            out.extend(["**来源**　{待填}", "**产生日期**　{待填}", "{待填}"])
        elif n == "9.":
            out.append("- [原题](https://example.org) {待填}")
        elif h.startswith("###"):
            out.append("{待填}")
    return "\n\n".join(out) + "\n"


def validate_ideas(rows):
    if rows == [("text", EMPTY_IDEA)]:
        return
    seen = []
    for tag, line in rows:
        if tag != "text":
            continue
        m = re.fullmatch(r"\*\*([^*]+)\*\*\s*(.*)", line)
        if m and m[1] in IDEA:
            if not m[2].strip():
                raise ValueError("研究想法不可留空")
            if m[1] == "产生日期":
                date.fromisoformat(m[2])
            seen.append(m[1])
    if not seen or tuple(seen) != IDEA * (len(seen) // len(IDEA)):
        raise ValueError("每项研究想法需产生日期及完整九项分析")


def validate_claims(rows):
    labels = []
    tables = 0
    for tag, value in rows:
        if tag == "table" and value[0] == CLAIMS:
            if any(not all(row) for row in value[1:]):
                raise ValueError("5.6 主张对照表有空项")
            tables += 1
        elif tag == "text":
            match = re.match(r"^(?:- )?\*\*(" + "|".join(CLAIMS) + r")\*\*(.*)$", value)
            if match:
                if not match[2].strip(" ：:\t　"):
                    raise ValueError("5.6 缺少内容：" + match[1])
                labels.append(match[1])
    if (not tables and not labels) or labels != CLAIMS * (len(labels) // 4):
        raise ValueError("5.6 每组按顺序完整填写作者主张、原文证据、独立判断、主要缺口")


def validate_deep(text):
    data = list(blocks(text))
    if not data or not re.fullmatch(r"# .+", text.strip().splitlines()[0]) or re.search(r"\{(?:待填|论文原题)\}", text):
        raise ValueError("缺少原题或仍有占位符")
    if re.search(r"(?:读前评分|读后评分|阅读价值重评|阅读价值\s*\d/5)", text):
        raise ValueError("评分留在对话和 Score.md")
    if len(data) < 4 or data[2][0] != "table":
        raise ValueError("缺少论文档案")
    fields = data[2][1][1:]
    if tuple(r[0] for r in fields) != ARCHIVE or any(len(r) != 2 or not r[1] for r in fields):
        raise ValueError("请逐项填写精读档案")
    meta = dict(fields)
    kind = meta["论文类型"].split("；")[0]
    if kind not in templates() or data[0][1] != "# " + meta["论文标题"] or meta["阅读模式"] not in MODES:
        raise ValueError("核对原题、类型和阅读模式")
    required = {f"{i}." for i in range(10)} | {"1.3","1.4","2.4","3.1","3.2","4.1","4.2",
                                               "5.3","5.4","5.6","6.1","6.4","8.1","8.2"}
    if kind.startswith("Methodology"):
        required.update(("3.10", "4.6"))
    allowed = list(sections(kind))
    current, pos, parts, shot = "", -1, {}, False
    for tag, value in data[1:]:
        if tag == "heading":
            if value not in allowed or allowed.index(value) <= pos:
                raise ValueError("小节标题、类型或顺序有误：" + value)
            pos = allowed.index(value)
            current = value.split()[1]
            parts[current] = []
        elif current:
            parts[current].append((tag, value))
            if tag == "figure" and value[0].startswith("原文截图"):
                if not SCREENSHOT.fullmatch(value[0]) or not value[1].endswith(".png"):
                    raise ValueError("原文截图需要真实页码和解读")
                if current[0] in "12345":
                    shot = True
    if required - parts.keys():
        raise ValueError("缺少必要章节：" + ", ".join(sorted(required - parts.keys())))
    for key, rows in parts.items():
        if not key.endswith(".") and not any(t in ("table","text","formula") for t,_ in rows):
            raise ValueError("空小节 " + key)
    if not shot:
        raise ValueError("第 1–5 章至少嵌入一张原文截图")
    nav = [x[1:] for t,x in parts["0."] if t == "table" and x[0] == NAV]
    if len(nav) != 1 or [r[0] for r in nav[0]] != list("12345678") or any(not all(r) for r in nav[0]):
        raise ValueError("阅读导航需覆盖第 1–8 章")
    minutes = [int(r[1]) for r in nav[0]]
    total = sum(minutes) - minutes[6]
    if min(minutes) < 0 or not 1 <= total <= 45 or not re.fullmatch(str(total)+r"\s*分钟", meta["预计阅读用时"]):
        raise ValueError("第 7 章时间另计，档案主体预计阅读用时应与导航一致且最多 45 分钟")
    validate_claims(parts["5.6"])
    validate_ideas(parts["6.4"])
    discussions = [k for k in parts if k.startswith("7.") and k != "7."]
    if (not discussions and parts["7."] != [("text", EMPTY_DISCUSSION)]) or (discussions and parts["7."]):
        raise ValueError("第 7 章保留真实讨论小节或标明尚未开展")
    if "7.4" in parts:
        lines = [x for t,x in parts["7.4"] if t == "text"]
        sources = [x for x in lines if x.startswith("**来源**")]
        dates = [x.split("**")[-1].strip() for x in lines if x.startswith("**产生日期**")]
        if not sources or len(sources) != len(dates) or not all(re.fullmatch(r"\*\*来源\*\*\s*(User|AI|Joint|用户独立提出|AI 独立提出|双方讨论形成)", v) for v in sources):
            raise ValueError("讨论想法需逐项标明来源和产生日期")
        for when in dates:
            if when != "未核实":
                date.fromisoformat(when)
    refs = parts["9."]
    if refs != [("text", EMPTY_REF)]:
        urls = set()
        if not refs:
            raise ValueError("缺少参考资料")
        for tag, line in refs:
            m = LINK.match(line.removeprefix("- ")) if tag == "text" else None
            if not m or m[2] in urls or "example.org" in line or not line.removeprefix("- ")[m.end():].strip():
                raise ValueError("参考文献须附不重复的论文链接和说明")
            urls.add(m[2])
    return measure(text, deep=True)
