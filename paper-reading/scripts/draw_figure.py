"""Render a cited horizontal comparison or process diagram from plain JSON."""
import argparse
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont


def font(size, supplied=None):
    candidates = [supplied] if supplied else ["msyh.ttc", "PingFang.ttc", "NotoSansCJK-Regular.ttc",
                                             "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]
    for name in candidates:
        try:
            return ImageFont.truetype(str(name), size)
        except OSError:
            pass
    raise ValueError("请通过 --font 指定支持中英文的字体文件")


def short(value):
    if not isinstance(value, str) or not value.strip() or "\n" in value or "{待填}" in value:
        raise ValueError("图中标题、标签和依据须为非空短句")
    return value.strip()


def draw(spec, output, font_path=None):
    if output.suffix.lower() != ".png" or output.exists():
        raise ValueError("请指定新的 PNG 文件")
    if not isinstance(spec,dict) or spec.get("type") not in ("bars", "steps"):
        raise ValueError("type 需为 bars 或 steps")
    bars = spec["type"] == "bars"
    keys = {"type","title","source","items"} | ({"unit"} if bars else set())
    if set(spec) != keys or not isinstance(spec["items"],list) or not 2 <= len(spec["items"]) <= 7:
        raise ValueError("请检查图表字段及项目数（2–7）")
    rows = spec["items"]
    h = (285 if bars else 226) + len(rows) * (128 if bars else 142)
    canvas = Image.new("RGB", (1440,h), "white")
    pen = ImageDraw.Draw(canvas)
    ink, teal, muted = "#112F40", "#007B70", "#3E586C"
    def label(x,y,words,width,size,color=ink):
        face = font(size,font_path)
        words = short(words)
        if pen.textlength(words,font=face) > width:
            raise ValueError("图中文字过宽，请缩短：" + words)
        pen.text((x,y),words,font=face,fill=color,anchor="lm")

    label(54,69,spec["title"],1330,47)
    label(54,h-50,spec["source"],1330,28,muted)
    pen.line((54,h-96,1380,h-96),fill="#B9CFCE",width=2)
    if bars:
        unit = short(spec["unit"])
        values = []
        for row in rows:
            if not isinstance(row,list) or len(row)!=2:
                raise ValueError("每项为 [标签, 数值字符串]")
            raw = short(row[1])
            try:
                value = Decimal(raw)
            except InvalidOperation as exc:
                raise ValueError("数值格式错误") from exc
            if not value.is_finite() or value < 0 or (unit in ("%","％") and value>100):
                raise ValueError("请检查单位与非负有限值")
            values.append(value)
        high = max(values)
        if not high:
            raise ValueError("全零数据请使用表格")
        label(54,142,"单位 "+unit+"    /    从零起算",1300,28,muted)
        for i, ((name,raw),value) in enumerate(zip(rows,values)):
            y = 235 + 128*i
            label(54,y,name,340,36)
            extent = round(730 * float(value/high))
            if extent:
                pen.rectangle((418,y-29,417+extent,y+29), fill=teal if i==0 else "#51718B")
            label(438+extent,y,raw+unit,220,34)
        pen.line((416,182,416,y+51),fill=muted,width=3)
    else:
        for i,row in enumerate(rows):
            if not isinstance(row,list) or len(row)!=2:
                raise ValueError("每项为 [步骤, 说明]")
            y = 182+142*i
            if i:
                pen.line((104,y-94,104,y-55),fill=teal,width=5)
                pen.polygon([(92,y-65),(116,y-65),(104,y-49)],fill=teal)
            pen.rounded_rectangle((54,y-49,1380,y+49),radius=12,fill="#EDF6F5")
            label(78,y,f"{i+1:02}",75,33,teal)
            label(173,y,row[0],380,37)
            label(570,y,row[1],790,32,muted)
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("xb") as f:
        canvas.save(f, format="PNG")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--font",type=Path)
    args = p.parse_args()
    try:
        draw(json.loads(args.spec.read_text(encoding="utf-8-sig")),args.output,args.font)
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
