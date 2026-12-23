"""Render the report Markdown dialect with XeLaTeX, offline."""
from pathlib import Path
import re
import shutil
import subprocess
from report_schema import blocks, LINK
from deep_schema import MAIN

PREAMBLE = r"""
\documentclass[UTF8,fontset=fandol,zihao=-4,a4paper]{ctexart}
\usepackage[margin=22mm,top=24mm,bottom=23mm,headheight=15pt]{geometry}
\usepackage{amsmath,amssymb,graphicx,booktabs,longtable,array,needspace,fancyhdr}
\usepackage[table]{xcolor}
\usepackage[unicode,colorlinks]{hyperref}
\definecolor{ink}{HTML}{163346}
\definecolor{sea}{HTML}{006D72}
\definecolor{pale}{HTML}{EDF5F6}
\definecolor{muted}{HTML}{496371}
\hypersetup{urlcolor=sea,linkcolor=ink}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small\color{sea}\sffamily PAPER READING\quad / \quad 快读报告}
\fancyhead[R]{\small\color{muted}\sffamily QUICK READING}
\fancyfoot[R]{\small\color{muted}阅读笔记\quad\textbar\quad\thepage}
\renewcommand{\headrulewidth}{0.3pt}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}
\setlength{\tabcolsep}{4pt}\renewcommand{\arraystretch}{1.21}
\setlength{\emergencystretch}{3em}
\raggedbottom
\ctexset{section={format={\raggedright\Large\bfseries},beforeskip=12pt,afterskip=6pt}}
\newcount\prphysical
\AddToHook{shipout/before}{\global\advance\prphysical by 1}
\newwrite\prpages
\immediate\openout\prpages=main.prpages
\begin{document}
\color{ink}\fontsize{11}{17}\selectfont
"""
ESC = {c: "\\" + c for c in r"#$%&_{}"}
ESC.update({"\\":r"\textbackslash{}", "^":r"\textasciicircum{}", "~":r"\textasciitilde{}",
            "→":r"$\rightarrow$", "≤":r"$\leq$", "≥":r"$\geq$", "×":r"$\times$",
            "−":"-", "｜":r"\enspace\textbar\enspace{}"})
COMMANDS = set(("frac dfrac tfrac sqrt text mathbb mathcal mathrm mathbf mathit mathsf "
                "operatorname boldsymbol left right big Big langle rangle vert Vert mid "
                "sum prod int lim min max arg exp log ln sin cos tan det sup inf "
                "alpha beta gamma delta epsilon varepsilon zeta eta theta kappa lambda mu nu xi "
                "pi rho sigma tau phi varphi psi omega Gamma Delta Theta Lambda Xi Pi Sigma "
                "Phi Psi Omega ell in notin subset subseteq cup cap emptyset forall exists "
                "le leq ge geq neq approx sim propto equiv pm mp cdot ldots cdots dots "
                "times div to mapsto rightarrow Rightarrow infty nabla partial "
                "bar hat widehat tilde widetilde vec overline underbrace top perp "
                "quad qquad binom colon triangleq mathop limits mathrm star ast").split())


def escape(s):
    return "".join(ESC.get(c, c) for c in s)


def math(s):
    if any(c in s for c in ("^^", "#", "&", "~", "$")) or re.search(r"(?<!\\)%", s):
        raise ValueError("公式含不支持的控制符")
    for cmd in re.findall(r"\\([a-zA-Z]+|.)", s):
        if cmd not in COMMANDS and cmd not in {",", "!", " ", ";", ":", "{", "}", "%", "|", "_"}:
            raise ValueError("公式命令不在安全列表中：" + cmd)
    return s


def inline(s):
    parts, start = [], 0
    for m in re.finditer(LINK.pattern + r"|\$([^$]+)\$|\*\*(.+?)\*\*", s):
        parts.append(escape(s[start:m.start()]))
        label, url, equation, bold = m.groups()
        if url:
            if re.search(r"[\\{}^]", url):
                raise ValueError("链接含不支持的字符")
            parts.append(r"\href{" + escape(url) + "}{" + escape(label) + "}")
        elif equation:
            parts.append("$" + math(equation) + "$")
        else:
            parts.append(r"\textbf{" + inline(bold) + "}")
        start = m.end()
    return "".join(parts) + escape(s[start:])


def table(rows):
    n = len(rows[0])
    ratios = {2:[.23,.77],3:[.30,.35,.35],4:[.31,.23,.23,.23],5:[.24,.19,.19,.19,.19]}[n]
    widths = "".join(r">{\raggedright\arraybackslash}p{\dimexpr" + str(w) +
                     r"\linewidth-2\tabcolsep\relax}" for w in ratios)
    out = [r"\begingroup\small\begin{longtable}{" + widths + "}", r"\toprule\rowcolor{pale}"]
    for i, row in enumerate(rows):
        out.append(" & ".join(inline(c) for c in row) + r" \\")
        if i == 0:
            out.append(r"\midrule\endhead")
        elif i < len(rows) - 1:
            out.append(r"\arrayrulecolor{pale}\hline")
    return "\n".join(out + [r"\bottomrule\end{longtable}\endgroup"])


def page_budget(deep):
    return (6, 12, 15, 20) if deep else (5, 4, 6, 8)


def body_stats(records, deep):
    """Use shipout numbers, independent of the cover, TOC and page counter resets."""
    last, low, high, limit = page_budget(deep)
    spans = {}
    previous = 1
    lines = iter(records.splitlines())
    for n in range(1, last + 1):
        pair = []
        for marker in ("start", "end"):
            line = next(lines, "").split()
            if len(line) != 3 or line[:2] != [marker, str(n)] or not line[2].isdigit() or int(line[2]) < previous:
                raise ValueError("正文分页记录缺失或顺序异常，页数未核验")
            previous = int(line[2])
            pair.append(previous)
        spans[n] = pair
    if next(lines, None) is not None:
        raise ValueError("正文分页记录重复")
    first, end = spans[1][0], spans[last][1]
    count = end - first + 1
    if count > limit:
        raise ValueError(f"正文 {count} 页（PDF 第 {first}–{end} 页），超过 {limit} 页上限。"
                         f"各章起止页 {spans}。请局部合并重复论述和次要图表后重新排版。")
    return {"body_pages": count, "body_span": [first, end], "chapter_spans": spans,
            "target_pages": [low, high], "max_pages": limit}


def page_marker(marker, chapter):
    # Deferred write is evaluated as the page is shipped, not when TeX reads the line.
    return rf"\write\prpages{{{marker} {chapter} \the\prphysical}}"


def render(text, work, pdf):
    deep = "## 0. " + MAIN[0] in text.splitlines()
    chapter, last = 0, page_budget(deep)[0]
    style = PREAMBLE
    if deep:
        style = style.replace("快读报告", "精读报告").replace("QUICK READING", "DEEP READING")
        style = style.replace(r"\begin{document}", r"""
\setcounter{tocdepth}{1}
\hypersetup{bookmarksopen=true,bookmarksdepth=2}
\begin{document}""")
    out, num, nt = [style], 0, 0
    for tag, x in blocks(text):
        if tag == "heading":
            heading, label = x.split(" ", 1)
            if deep and heading == "#":
                out.append(r"""\begin{titlepage}\thispagestyle{empty}
\noindent{\color{sea}\rule{\linewidth}{2pt}}\par
{\color{muted}\sffamily RESEARCH NOTES \quad / \quad DEEP READING}\par
\vspace*{.19\textheight}{\sffamily\bfseries\color{sea}\LARGE 论文精读报告\par}
\vspace{1cm}{\raggedright\bfseries\fontsize{24}{31}\selectfont """ + escape(label) + r"""\par}
\vfill{\color{muted}研究动机 \quad / \quad 核心机制 \quad / \quad 证据分析 \quad / \quad 阅读讨论}\par
\end{titlepage}\tableofcontents\clearpage""")
            elif heading == "#":
                out.append(r"{\raggedright\color{ink}\sffamily\bfseries\LARGE " + escape(label) + r"\par}")
            elif heading == "##":
                if 1 <= chapter <= last:
                    out.append(page_marker("end", chapter))
                chapter = int(label.split(".")[0])
                if not deep and label.startswith("1."):
                    out.append(r"\clearpage")
                out.append((r"\Needspace{10\baselineskip}" if deep else r"\Needspace{5\baselineskip}") +
                           r"\section*{\color{sea}" + escape(label) + "}")
                if 1 <= chapter <= last:
                    out.append(page_marker("start", chapter))
                if deep:
                    out.append(r"\addcontentsline{toc}{section}{" + escape(label.replace("｜"," / ")) + "}")
            else:
                if deep:
                    out.append(r"\Needspace{5\baselineskip}\phantomsection\addcontentsline{toc}{subsection}{" +
                               escape(label.replace("｜"," / ")) + "}")
                out.append(r"\Needspace{4\baselineskip}\par\medskip{\bfseries\color{ink}" +
                           escape(label) + r"\par}\nobreak")
        elif tag == "table":
            if deep:
                nt += 1
                out.append(r"\Needspace{6\baselineskip}{\small\color{sea}表 " + str(nt) + r"}\par\nobreak")
            out.append(table(x))
        elif tag == "source_link":
            caption, path = x
            out.append(r"{\small\color{sea}\href{" + escape(path) + "}{" + escape(caption) + r"（查看原图）}}\par")
        elif tag == "figure":
            caption, name = x
            num += 1
            if deep:
                caption = f"图 {num}　{caption}"
            fig = "plot" + str(num) + Path(name).suffix
            shutil.copyfile(pdf.parent / name, work / fig)
            out.append(r"\par\begin{minipage}{\linewidth}\centering" + "\n" +
                       r"\includegraphics[width=.96\linewidth,height=.37\textheight,keepaspectratio]{" +
                       fig + r"}\par\small\color{muted}" + escape(caption) + r"\end{minipage}\par")
        elif tag == "formula":
            out.append(r"\begin{equation}" + math(x) + r"\end{equation}" if deep else r"\[" + math(x) + r"\]")
        elif tag == "text":
            if deep and x.startswith("**独立判断**"):
                out.append(r"\Needspace{5\baselineskip}")
            if deep and x.startswith("**作者主张**"):
                out.append(r"\Needspace{6\baselineskip}\par\medskip\noindent"
                           r"\textcolor{sea}{\rule{3pt}{1em}}\enspace " + inline(x) + r"\par\nobreak")
                continue
            if deep and x == "**阅读导航**":
                out.append(r"\Needspace{24\baselineskip}")
            if deep and x.startswith(("**作者观点**", "**独立分析**", "**关键结论**")):
                color = "muted" if x.startswith("**作者观点**") else "sea"
                out.append(r"\par\begingroup\setlength{\fboxsep}{7pt}\noindent\colorbox{pale}{\parbox{\dimexpr\linewidth-14pt\relax}{\color{" +
                           color + "}" + inline(x) + r"}}\par\endgroup")
                continue
            out.append((r"\textcolor{sea}{\textbullet}\enspace " if x.startswith("- ") else "") +
                       inline(x.removeprefix("- ")) + r"\par")
    tex = work / "main.tex"
    tex.write_text("\n".join(out + [r"\end{document}"]), encoding="utf8")
    for _ in range(3 if deep else 2):
        result = subprocess.run(["xelatex", "-no-shell-escape", "-halt-on-error", "-interaction=batchmode",
                                 "main.tex"], cwd=work, capture_output=True, timeout=120)
        log = tex.with_suffix(".log").read_text(encoding="utf8", errors="replace") if tex.with_suffix(".log").exists() else ""
        if result.returncode:
            raise ValueError(log[-1900:] or result.stderr.decode(errors="replace")[-1000:])
    issues = [s for s in log.splitlines() if "Missing character:" in s or "Overfull " in s]
    if issues:
        raise ValueError("检查缺字或越界：" + "\n".join(issues[:5]))
    stats = body_stats(tex.with_suffix(".prpages").read_text(encoding="ascii"), deep)
    shutil.copyfile(tex.with_suffix(".pdf"), pdf)
    return stats
