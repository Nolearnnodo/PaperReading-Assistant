"""Offline visual poster. Public copy is curated separately from the full report."""
import base64
from html import escape
import io
import json
import re
from urllib.parse import urlsplit
from report_schema import blocks, SCREENSHOT

PANELS = {"problem": "研究问题", "insight": "关键洞察", "method": "机制",
          "results": "主要结果", "critique": "适用边界", "outlook": "研究启发"}
AUX = re.compile(r"(代码绘图|AI 概念示意)（依据 ([^（）\n]+)）。\S.*")


def poster_template():
    return {"layout": "visual", "public_reviewed": False, "byline": "{待填}", "keywords": "{待填}",
            "paper_url": "", "images": [
                {"file": "assets/deep-source.png", "caption": "{待填}"},
                {"file": "assets/comparison.png", "caption": "{待填}"}],
            **{key:"{待填}" for key in PANELS}, "equations": [], "takeaways": ["{待填}"] * 3}


def public_string(value):
    if not isinstance(value, str) or not value.strip() or "{待填}" in value:
        raise ValueError("请填写海报公开文字")
    return escape(value.strip())


def public_figures(text):
    """Only explicitly sourced images of the public part, never private chapter assets."""
    approved, private = {}, set()
    section = None
    for tag, x in blocks(text):
        if tag == "heading" and x.startswith("## "):
            section = x.split()[1]
        if tag not in ("figure", "source_link"):
            continue
        caption, name = x
        if section not in ("1.", "2.", "3.", "4.", "5."):
            private.add(name)
            continue
        shot = SCREENSHOT.fullmatch(caption)
        aux = AUX.fullmatch(caption)
        if shot:
            credit = ("原文截图", "PDF 第 " + shot[1] + " 页")
        elif aux:
            credit = (aux[1], aux[2])
        else:
            continue
        if name in approved and approved[name] != credit:
            raise ValueError("一张图不能标注互相矛盾的来源")
        approved[name] = credit
    return {k: v for k,v in approved.items() if k not in private}


def embed(src, root):
    from PIL import Image
    if src.is_symlink() or src.resolve().parent != root.resolve() / "assets":
        raise ValueError("非法海报图片路径")
    output = io.BytesIO()
    with Image.open(src) as picture:
        if picture.format not in ("PNG", "JPEG") or getattr(picture,"is_animated",False):
            raise ValueError("请使用静态 PNG 或 JPEG")
        rgba = picture.convert("RGBA")
        rgb = Image.new("RGB", rgba.size, "white")
        rgb.paste(rgba, mask=rgba.getchannel("A"))
        rgb.save(output, format="PNG")
    return base64.b64encode(output.getvalue()).decode("ascii")


def generate(text, path, root):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    keys = set(poster_template())
    legacy = isinstance(data,dict) and set(data) == keys - {"layout"}
    if (not isinstance(data,dict) or not (legacy or (set(data)==keys and data["layout"]=="visual"))
            or data["public_reviewed"] is not True):
        raise ValueError("需逐项审核公开字段，禁止加入个人讨论或未公开想法")
    if not all(isinstance(data[k],list) for k in ("images","takeaways","equations")):
        raise ValueError("图片、收获和公式必须为数组")
    if not ((1 if legacy else 2) <= len(data["images"]) <= 10
            and (3 if legacy else 1) <= len(data["takeaways"]) <= 5 and len(data["equations"]) <= 3):
        raise ValueError("新海报需 2–10 张图、1–5 条收获、最多 3 个公式")
    approved = public_figures(text)
    figures, copy = [], [data[k] for k in PANELS] + data["takeaways"] + data["equations"]
    title = public_string(text.strip().splitlines()[0][2:])
    byline, keywords = public_string(data["byline"]), public_string(data["keywords"])
    panels = {k: public_string(data[k]) for k in PANELS}
    eqs = "".join(f"<div class='math'>{public_string(x)}</div>" for x in data["equations"])
    points = "".join(f"<li>{public_string(x)}</li>" for x in data["takeaways"])
    seen, origins = set(), []
    for i,img in enumerate(data["images"], 1):
        if (not isinstance(img,dict) or set(img) != {"file","caption"}
                or not isinstance(img["file"],str) or img["file"] not in approved):
            raise ValueError("只能使用第 1–5 章中标明依据且没有在个人章节复用的图片")
        origin, location = approved[img["file"]]
        if legacy and origin != "原文截图":
            raise ValueError("旧海报只支持原文截图，请使用新版模板")
        if i <= 2 and origin == "AI 概念示意":
            raise ValueError("概念插图不能替代核心机制图或证据图")
        origins.append(origin)
        label = public_string(img["caption"])
        copy.append(img["caption"])
        payload = embed(root / img["file"], root)
        if payload in seen and not legacy:
            raise ValueError("请使用内容不同的图")
        seen.add(payload)
        credit = escape(location)
        if origin == "AI 概念示意":
            origin += " · 非实验结果"
        figures.append(f"""<figure>
<div class="credit"><b>FIG. {i:02d}</b><span>{origin} · {credit}</span></div>
<button type="button" aria-label="放大图 {i}"><img src="data:image/png;base64,{payload}" alt="{label}"></button>
<figcaption>{label}</figcaption></figure>""")
    if "原文截图" not in origins:
        raise ValueError("至少保留一张可回查的原文截图")
    count = sum(len("".join(x.split())) for x in copy)
    if legacy and not 800 <= count <= 1500:
        raise ValueError("旧海报文字应为 800–1500 字，请用新版模板生成短海报")
    if not legacy and (count > 600 or any(len("".join(x.split())) > 90 for x in copy)):
        raise ValueError("图文海报的说明合计最多 600 字，单项最多 90 字，优先以图表解释")
    url = data["paper_url"]
    if not isinstance(url,str) or (url and (urlsplit(url).scheme != "https" or not urlsplit(url).hostname
                                           or re.search(r"[\s\\]",url))):
        raise ValueError("原文链接须为公开 HTTPS 地址或留空")
    link = f'<a href="{escape(url)}" rel="noreferrer">论文原文 ↗</a>' if url else ""
    def panel(key):
        return f'<section><h2>{PANELS[key]}</h2><p>{panels[key]}</p></section>'
    extras = "".join(figures[2:])
    gallery = f'<div class="gallery">{extras}</div>' if extras else ""
    second = figures[1] if len(figures)>1 else ""
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'">
<title>{title}</title><style>{STYLE}</style></head>
<body><main>
<header><div class="line"><span>RESEARCH POSTER　 /　 论文图解</span><span>{keywords}</span></div>
<h1>{title}</h1><p>{byline}</p></header>
<div class="lead">{panel("problem")}{panel("insight")}</div>
<div class="pair"><article>{figures[0]}{panel("method")}{eqs}</article>
<article>{second}{panel("results")}</article></div>{gallery}
<div class="end">{panel("critique")}{panel("outlook")}<section><h2>核心收获</h2><ul>{points}</ul></section></div>
<footer><span>点击图像查看大图</span><nav>{link}<a href="Deep_Reading.pdf">本地精读报告 · PDF</a></nav></footer>
</main><dialog aria-label="查看大图"><button type="button" class="close">关闭 ×</button><img alt=""><p></p></dialog>
<script>
const box=document.querySelector("dialog"), full=box.querySelector("img");
document.querySelectorAll("figure button").forEach(b=>b.addEventListener("click",()=>{{
const img=b.querySelector("img");full.src=img.src;full.alt=img.alt;
box.querySelector("p").textContent=img.alt;box.showModal();
}}));box.addEventListener("click",()=>box.close());
</script></body></html>"""


STYLE = """
*{box-sizing:border-box}body{margin:0;background:#e7eeef;color:#163548;font:16px/1.58 'Segoe UI','Microsoft YaHei',sans-serif}
main{max-width:1660px;margin:auto;background:white;overflow-wrap:anywhere;border-top:6px solid #0b897a}
header{background:#112f40;color:#fff;padding:18px 3% 22px}
.line,footer,.credit{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center;font-size:13px}
.line{color:#92dfce;letter-spacing:1.4px}h1{font:600 clamp(26px,2.4vw,42px)/1.16 Georgia,serif;margin:12px 0 8px;text-wrap:balance}
header p{color:#c9dbe3;font-size:14px}p,figure,h2{margin:0}
.lead,.pair,.gallery,.end{display:grid;gap:clamp(20px,2vw,36px);margin:0 3%;padding:20px 0}
.lead{grid-template-columns:1fr 1fr;border-bottom:1px solid #d6e3e3}
.lead h2,.lead p,.pair h2,.pair p{display:inline}
h2{font-size:16px;color:#006e62;margin-right:12px}.lead section:last-child{font-weight:600}
.pair{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);align-items:start}
.credit{color:#476373;margin-bottom:10px}.credit b{letter-spacing:1.5px;color:#006e62}
button{font:inherit;cursor:zoom-in;border:none;width:100%;padding:0;background:white}
figure button{display:grid;place-items:center;background:#f5f8f8;border:1px solid #dae4e6;padding:12px}
img{display:block;width:100%;object-fit:contain}figure img{height:clamp(290px,27vw,460px)}
figcaption{font-size:14px;color:#486271;line-height:1.5;margin:10px 0}
.gallery{grid-template-columns:repeat(auto-fit,minmax(min(100%,395px),1fr));border-top:1px solid #c7dad9}
.gallery img{height:clamp(230px,20vw,340px)}
.math{font:italic 18px/1.5 Georgia,serif;text-align:center;margin-top:10px}
.end{margin:0;padding:20px 3%;grid-template-columns:1fr 1fr 1.2fr;background:#eef6f4}
.end h2{margin-bottom:5px}ul{margin:0;padding-left:1.25em}li::marker{color:#008273}
footer{padding:16px 3%;color:#446575}a{color:#006b63;margin-left:16px}
dialog{border:none;max-width:96vw;max-height:96vh;padding:15px}dialog::backdrop{background:#09212eda}
dialog img{width:auto;max-width:90vw;max-height:80vh;margin:auto}dialog p{text-align:center}.close{text-align:right;cursor:pointer;color:#00736c}
@media(max-width:900px){.lead,.pair,.end,.gallery{grid-template-columns:1fr;gap:16px}figure img{height:auto;max-height:65vh}}
@media print{body{font-size:10pt}.pair,.lead{grid-template-columns:1fr 1fr}figure,section{break-inside:avoid}header{color:#163548;background:white}.line,header p{color:#00736c}}
"""
