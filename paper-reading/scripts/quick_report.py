"""Create a quick report only after the reader explicitly selects this mode."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from tempfile import TemporaryDirectory
from report_schema import SCREENSHOT, blocks, outline, templates, validate
from report_pdf import render, page_budget

QUICK = ("Quick_Reading.md", "Quick_Reading.pdf")
DEEP = ("Deep_Reading.md", "Deep_Reading.pdf", "Deep_Reading.html")
ASSETS = ("figure", "source_link")


def check_body(text, deep):
    if deep:
        from deep_schema import validate_deep
        return validate_deep(text)
    return validate(text)


def make_poster(text, poster, bundle):
    if poster is not None:
        from poster import generate
        (bundle / DEEP[2]).write_text(generate(text, poster, bundle), encoding="utf8")



def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for part in iter(lambda: handle.read(1048576), b""):
            h.update(part)
    return h.hexdigest()


def pdf_pages(path):
    info = subprocess.check_output(["pdfinfo", str(path)], timeout=30)
    m = re.search(rb"Pages:\s+(\d+)", info)
    if not m or int(m[1]) < 1:
        raise ValueError("无有效 PDF 页面")
    return int(m[1])


CROP_KEY = "paper-reading.crop.v1"


def raster_crop(source, page, box):
    """Render a region of the actual PDF, measured from the top left."""
    from PIL import Image
    x, y, right, bottom = box
    if not (0 <= x < right <= 1 and 0 <= y < bottom <= 1 and 1 <= page <= pdf_pages(source)):
        raise ValueError("页码或裁剪范围错误")
    with TemporaryDirectory() as tmp:
        stem = Path(tmp) / "page"
        subprocess.run(["pdftoppm", "-singlefile", "-png", "-r", "200", "-f", str(page),
                        "-l", str(page), str(source), str(stem)], check=True, timeout=90)
        with Image.open(stem.with_suffix(".png")) as image:
            bounds = tuple(round(t * side) for t, side in zip(box, image.size * 2))
            result = image.crop(bounds).convert("RGB")
            if not all(result.size) or all(lo == hi for lo, hi in result.getextrema()):
                raise ValueError("截图为空白，请重新选择区域")
            return result


def crop(source, page, box, output):
    from PIL.PngImagePlugin import PngInfo
    if output.suffix != ".png" or output.exists():
        raise ValueError("请指定新的 PNG 文件名")
    info = PngInfo()
    info.add_text(CROP_KEY, json.dumps({"sha256": digest(source), "page": page, "box": box}))
    image = raster_crop(source, page, box)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as out:
        image.save(out, format="PNG", pnginfo=info)


def pixel_id(image):
    return image.size, hashlib.sha256(image.convert("RGB").tobytes()).digest()


def check_screenshots(text, folder, source=None):
    """Validate saved PNGs. During publication also compare against fresh PDF crops."""
    from PIL import Image
    original = digest(source) if source is not None else None
    expected = set()
    for tag, pair in blocks(text):
        if tag not in ASSETS:
            continue
        caption, name = pair
        path = folder / name
        if not path.is_file():
            raise ValueError("缺失图片：" + name)
        match = SCREENSHOT.fullmatch(caption)
        if not match:
            continue
        with Image.open(path) as image:
            try:
                info = json.loads(image.info[CROP_KEY])
                page, box, sha = info["page"], info["box"], info["sha256"]
                if (image.format != "PNG" or image.mode != "RGB" or "transparency" in image.info
                        or not isinstance(box, list) or len(box) != 4
                        or not all(type(v) in (int, float) for v in box)):
                    raise ValueError()
            except (KeyError, ValueError, TypeError) as error:
                raise ValueError("缺少有效截图信息，请用 crop 重新裁图：" + name) from error
            if page != int(match[1]):
                raise ValueError("截图页码与图注不一致：" + name)
            pixels = pixel_id(image)
        if source is not None:
            if sha != original or pixels != pixel_id(raster_crop(source, int(match[1]), box)):
                raise ValueError("截图与当前原文不一致，请重新裁图：" + name)
        if tag == "figure":
            expected.add(pixels)
    if not expected:
        raise ValueError("正文缺少原文截图")
    return expected


def check_embedded(pdf, expected):
    """XeLaTeX embeds the RGB crops losslessly. Check the actual PDF before publishing."""
    from PIL import Image
    with TemporaryDirectory() as tmp:
        subprocess.run(["pdfimages", "-png", str(pdf), str(Path(tmp) / "img")],
                       check=True, timeout=90)
        missing = expected.copy()
        for path in Path(tmp).glob("img-*.png"):
            with Image.open(path) as image:
                missing.discard(pixel_id(image))
        if missing:
            raise ValueError("导出的 PDF 未完整嵌入原文截图，停止发布")


def replace_file(src, dst, *, create_only=False):
    """Retry transient Windows sharing violations, including during rollback."""
    for delay in (0.06, 0.18, 0.4, None):
        try:
            if create_only:
                if occupied(dst):
                    raise FileExistsError(dst)
                return src.rename(dst)
            return os.replace(src, dst)
        except PermissionError as exc:
            if delay is None or getattr(exc, "winerror", None) not in (5, 32, 33):
                raise
            time.sleep(delay)


def occupied(p):
    return os.path.lexists(p)


def copy_assets(draft, text, dest):
    root = draft.parent / "assets"
    for tag, pair in blocks(text):
        if tag not in ASSETS:
            continue
        src = draft.parent / pair[1]
        if (src.is_symlink() or root.is_symlink() or not src.is_file() or
                src.resolve().parent != draft.parent.resolve() / "assets"):
            raise ValueError("缺失图片或引用了外部目录：" + str(src))
        target = dest / pair[1]
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(src, target)


def verify(text, folder, names=QUICK):
    md = folder / names[0]
    if names == DEEP:
        html = (folder / names[2]).read_text(encoding="utf8")
        if not html.startswith("<!doctype html>") or "</html>" not in html or "data:image/png;base64," not in html:
            raise ValueError("离线海报不完整")
    if md.read_text(encoding="utf8") != text:
        raise ValueError("报告正文与草稿不一致")
    for tag, pair in blocks(text):
        if tag in ASSETS and not (folder / pair[1]).is_file():
            raise ValueError("缺失图片：" + pair[1])
    return pdf_pages(folder / names[1])


def archive_name(name):
    """Check new destinations only. Old dedicated directories stay in place."""
    fields = (name or "").rsplit("_", 2)
    if (len(fields) != 3 or any(not f or f != f.strip(" ._") for f in fields)
            or not re.fullmatch(r"[12][0-9]{3}|年份未核实", fields[1])
            or re.search(r'[\\/:*?"<>|\x00-\x1f]', name)
            or re.match(r"(?i)^(?:con|prn|aux|nul|com[1-9]|lpt[1-9])\.", name)):
        raise ValueError("请用 --folder 指定 工作名称_年份_会议或期刊，如 ReAct_2023_ICLR")
    return name


def checked_stats(stats, pages):
    # Test and third-party renderers may not provide a shipout log.
    if not isinstance(stats, dict) or "body_span" not in stats:
        return {"body_pages": "未核验"}
    if stats["body_span"][1] > pages:
        raise ValueError("正文页码超出 PDF 实际总页数，停止交付")
    return stats


def build(source, draft, *, folder=None, existing=False, export_root=None, archive=False, renderer=render, poster=None):
    if sum((bool(archive), bool(existing), export_root is not None)) != 1:
        raise ValueError("指定唯一的归档、已有目录或仅导出模式")
    if source.is_symlink() or source.suffix.lower() != ".pdf" or not source.is_file():
        raise ValueError("原文须为普通 PDF 文件")
    source, draft = source.absolute(), draft.absolute()
    text = draft.read_text(encoding="utf-8-sig")
    names = DEEP if poster is not None else QUICK
    if poster is not None:
        from deep_schema import localize_labels
        text = localize_labels(text)
    count = check_body(text, poster is not None)
    original = digest(source)
    pdf_pages(source)
    parent = Path(export_root).absolute() if export_root else source.parent
    if existing and folder is not None:
        raise ValueError("已有论文目录与新建目录选项互斥")
    target = source.parent if existing else parent / archive_name(folder)
    if not existing and occupied(target):
        raise FileExistsError("同名目录已存在，本次未归档：" + str(target))
    if source.name.lower() in ("quick_reading.pdf", "deep_reading.pdf"):
        raise ValueError("原文不能与报告同名")
    if existing and any(occupied(target / f) for f in QUICK + DEEP):
        raise FileExistsError("已有报告，未覆盖。请确认更新方式")
    if not existing:
        for group in (QUICK, DEEP):
            prior = source.parent / group[0]
            if any(occupied(source.parent / n) for n in group):
                if not prior.is_file() or prior.is_symlink() or (
                        prior.read_text(encoding="utf-8-sig").strip().splitlines()[:1]
                        == text.strip().splitlines()[:1]):
                    raise FileExistsError("原件同目录有同篇或不完整报告，先核查再更新")
    if not (existing or export_root) and source.stat().st_nlink != 1:
        raise ValueError("原文有其他硬链接，请使用仅导出模式")
    # Render in an isolated working directory. Publish only validated files.
    with TemporaryDirectory(prefix=".report-", dir=parent) as tmp:
        work = Path(tmp)
        bundle = work / "bundle"
        bundle.mkdir()
        copy_assets(draft, text, bundle)
        make_poster(text, poster, bundle)
        images = {p.relative_to(bundle): digest(p) for p in bundle.rglob("*") if p.is_file()}
        md = bundle / names[0]
        md.write_text(text, encoding="utf8")
        pdf = bundle / names[1]
        screenshots = check_screenshots(text, bundle, source)
        stats = renderer(text, work, pdf)
        check_embedded(pdf, screenshots)
        pages = verify(text, bundle, names)
        stats = checked_stats(stats, pages)
        checksum = digest(pdf)
        if digest(source) != original:
            raise ValueError("原文在生成期间发生变化，停止归档")
        if existing:
            assets = target / "assets"
            if occupied(assets) and (not assets.is_dir() or assets.is_symlink()
                                     or assets.resolve() != target.resolve() / "assets"):
                raise FileExistsError("assets 不是普通目录，停止发布")
            target_paths = sorted(p for p in bundle.rglob("*") if p.is_file())
            if any(occupied(target / p.relative_to(bundle)) for p in target_paths):
                raise FileExistsError("已有同名报告或图片，停止发布")
            created_assets = False
            created = []
            try:
                for path in target_paths:
                    new = target / path.relative_to(bundle)
                    if new.parent != target and not new.parent.exists():
                        new.parent.mkdir()
                        created_assets = True
                    with new.open("xb") as f, path.open("rb") as src:
                        created.append(new)
                        shutil.copyfileobj(src, f)
                verify(text, target, names)
                if digest(target / pdf.name) != checksum or any(digest(target / p) != h for p, h in images.items()):
                    raise ValueError("PDF 或图片校验失败")
            except Exception:
                for new in reversed(created):
                    new.unlink(missing_ok=True)
                if created_assets and not any(assets.iterdir()):
                    assets.rmdir()
                raise
        else:
            if occupied(target):
                raise FileExistsError(target)
            replace_file(bundle, target, create_only=True)
            verify(text, target, names)
            if digest(target / pdf.name) != checksum or any(digest(target / p) != h for p, h in images.items()):
                raise ValueError("PDF 或图片校验失败，原件未移动")
        if not existing and not export_root:
            final = target / source.name
            if occupied(final) or digest(source) != original:
                raise ValueError("报告已发布，原件路径冲突或内容变化，未移动原件")
            if os.name == "nt":
                source.rename(final)  # same volume, Windows refuses replacement
            else:
                os.link(source, final)
                if digest(final) != original or not final.samefile(source):
                    raise ValueError("原件校验失败，保留源路径")
                source.unlink()
            if digest(final) != original:
                raise ValueError("移动后原件校验失败，请检查 " + str(final))
            source = final
    return {**stats, "characters": count, "pages": pages, "folder": str(target), "original": str(source)}


def update(source, draft, target, *, confirmed=False, renderer=render, poster=None, upgrade=False, localize=False):
    """Replace a confirmed report pair; never move the source or keep version copies."""
    if not confirmed:
        raise ValueError("已有报告，须先取得用户明确确认")
    source, draft, target = source.absolute(), draft.absolute(), target.absolute()
    if not target.is_dir() or target.is_symlink():
        raise ValueError("请指定现有报告的真实目录")
    target = target.resolve()
    names = DEEP if poster is not None else QUICK
    if upgrade and names != DEEP:
        raise ValueError("升级需要完整精读报告及海报")
    old_names = QUICK if upgrade else names
    if any(occupied(target / n) for n in (DEEP if old_names == QUICK else QUICK)):
        raise FileExistsError("已有另一种报告，不能混合发布")
    previous = [target / n for n in old_names]
    md, pdf = previous[:2]
    if any(not f.is_file() or f.is_symlink() or f.stat().st_nlink != 1 for f in previous):
        raise ValueError("已有报告不完整或存在链接，不能自动替换")
    if (not source.is_file() or source.is_symlink() or source.suffix.lower() != ".pdf"
            or source.name.lower() in ("quick_reading.pdf", "deep_reading.pdf") or source.samefile(pdf)
            or draft.samefile(md) or draft.samefile(source)):
        raise ValueError("原文、临时草稿和已发布报告必须相互独立")
    tracked = {p: digest(p) for p in previous}
    old = md.read_text(encoding="utf-8-sig")
    new = draft.read_text(encoding="utf-8-sig")
    if names == DEEP and (upgrade or localize):
        from deep_schema import localize_labels
        new = localize_labels(new)
    count = check_body(new, names == DEEP)
    if upgrade:
        validate(old)
    if old.strip().splitlines()[:1] != new.strip().splitlines()[:1]:
        raise ValueError("原题不一致，请先核实论文身份")
    pdf_pages(source)
    original = digest(source)
    old_images = {target / x[1] for tag, x in blocks(old) if tag in ASSETS}
    new_images = {target / x[1] for tag, x in blocks(new) if tag in ASSETS}
    assets = target / "assets"
    if assets.is_symlink() or assets.resolve() != assets:
        raise ValueError("assets 不可指向其他目录")
    # Fresh crops can all match a different edition with the same title.
    # Bind the published evidence to this source before preparing a replacement.
    for path in old_images:
        if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError("旧报告图片缺失或链接异常，请先核对")
        tracked[path] = digest(path)
    old_shots = check_screenshots(old, target, source)
    check_embedded(pdf, old_shots)
    for image in new_images:
        if occupied(image):
            if (image not in old_images or image.is_symlink() or not image.is_file()
                    or image.stat().st_nlink != 1):
                raise FileExistsError("图片与现有文件冲突：" + image.name)

    with TemporaryDirectory(prefix=".check-report-", dir=target) as tmp:
        work = Path(tmp)
        bundle = work / "bundle"
        bundle.mkdir()
        copy_assets(draft, new, bundle)
        (bundle / names[0]).write_text(new, encoding="utf8")
        make_poster(new, poster, bundle)
        screenshots = check_screenshots(new, bundle, source)
        stats = renderer(new, work, bundle / names[1])
        check_embedded(bundle / names[1], screenshots)
        pages = verify(new, bundle, names)
        stats = checked_stats(stats, pages)
        if upgrade:
            # Do not modify any existing assets while converting.
            for image in new_images & old_images:
                if occupied(image) and digest(bundle / image.relative_to(target)) != tracked[image]:
                    raise ValueError("升级请为新图使用独立文件名")
        paths = sorted(new_images) + [target / n for n in reversed(names)]
        prepared = {dst: bundle / dst.relative_to(target) for dst in paths}
        checksums = {dst: digest(path) for dst, path in prepared.items()}
        if digest(source) != original or any(digest(f) != h for f,h in tracked.items()):
            raise ValueError("生成期间原文或报告发生变化，未覆盖")
        # Keep a private rollback copy only for the duration of the replacement.
        backup = Path(tempfile.mkdtemp(prefix=".recover-report-", dir=target))
        changed = []
        created_assets = False
        try:
            for dst in paths:
                if tracked.get(dst) == checksums[dst]:
                    continue
                if dst.parent == assets and not assets.exists():
                    assets.mkdir()
                    created_assets = True
                if dst in tracked:
                    saved = backup / dst.name
                    shutil.copy2(dst, saved)
                    if digest(saved) != tracked[dst]:
                        raise ValueError("文件已变化，停止更新")
                    replace_file(prepared[dst], dst)
                else:
                    with dst.open("xb") as f:
                        changed.append(dst)
                        with prepared[dst].open("rb") as src:
                            shutil.copyfileobj(src, f)
                    continue
                changed.append(dst)
            verify(new, target, names)
            if digest(source) != original or any(digest(f) != h for f,h in checksums.items()):
                raise ValueError("新报告校验失败")
            if upgrade:
                # Retire only the explicitly confirmed pair, after checking the new trio.
                for dst in previous:
                    if digest(dst) != tracked[dst]:
                        raise ValueError("快读报告已变化，停止升级")
                    replace_file(dst, backup / dst.name)
                    changed.append(dst)
        except BaseException:
            try:
                for dst in reversed(changed):
                    if dst in tracked:
                        replace_file(backup / dst.name, dst)
                    else:
                        dst.unlink(missing_ok=True)
                if created_assets and not any(assets.iterdir()):
                    assets.rmdir()
            except OSError as exc:
                raise OSError(f"自动恢复未完成，保留恢复资料：{backup}") from exc
            shutil.rmtree(backup)
            raise
        shutil.rmtree(backup)
    return {**stats, "characters": count, "pages": pages, "folder": str(target),
            "original": str(source), "updated": True}


def preflight(text, deep):
    last, low, high, limit = page_budget(deep)
    chapters = {}
    current = 0
    for tag, value in blocks(text):
        if tag == "heading" and value.startswith("## "):
            current = int(value.split()[1].rstrip("."))
            if 1 <= current <= last:
                chapters[current] = {"figures": 0, "table_rows": 0, "formulas": 0, "paragraphs": 0}
        if current not in chapters:
            continue
        info = chapters[current]
        if tag == "table":
            info["table_rows"] += len(value)
        elif tag in ("figure", "formula", "text"):
            info[{"figure": "figures", "formula": "formulas", "text": "paragraphs"}[tag]] += 1
    return {"body_pages": "未核验", "target_pages": [low, high], "max_pages": limit,
            "layout_inputs": chapters}


def main(deep=False):
    parser = argparse.ArgumentParser(description="精读报告" if deep else __doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("template")
    t.add_argument("type", help="Methodology, Survey, Benchmark, Dataset, System, Theory, Empirical Study, Position Paper")
    t.add_argument("draft", type=Path)
    if not deep:
        t.add_argument("--symbols", action="store_true", help="加入 2.6 公式说明和符号表")
    check = sub.add_parser("check")
    check.add_argument("draft", type=Path)
    check.add_argument("--source", type=Path, help="verify screenshot pixels against the paper PDF")
    c = sub.add_parser("crop")
    c.add_argument("source", type=Path)
    c.add_argument("page", type=int)
    c.add_argument("box", type=float, nargs=4)
    c.add_argument("output", type=Path)
    b = sub.add_parser("build")
    b.add_argument("source", type=Path)
    b.add_argument("draft", type=Path)
    b.add_argument("--folder", help="新建时必填 工作名称_年份_会议或期刊")
    mode = b.add_mutually_exclusive_group(required=True)
    mode.add_argument("--archive", action="store_true", help="MOVE the source after successful export")
    mode.add_argument("--existing", action="store_true", help="source is already in a dedicated folder")
    mode.add_argument("--export-root", type=Path, help="write reports here without moving the source")
    u = sub.add_parser("update", help="replace the existing report files after user confirmation")
    u.add_argument("source", type=Path)
    u.add_argument("draft", type=Path)
    u.add_argument("--report-dir", required=True, type=Path)
    u.add_argument("--confirmed", required=True, action="store_true",
                   help="use only after the reader confirms this particular update")
    if deep:
        from deep_schema import deep_outline, MODES
        from poster import poster_template, generate
        t.add_argument("--mode", required=True, choices=MODES, metavar="阅读模式", help=" 或 ".join(dict.fromkeys(MODES.values())))
        t.add_argument("--discussion", action="store_true")
        t.add_argument("--direction", action="store_true")
        for command in (t, check, b, u):
            command.add_argument("--poster", required=True, type=Path)
        u.add_argument("--localize", action="store_true", help="本次获准将旧版读法与来源标签改为中文")
        u.add_argument("--upgrade", action="store_true", help="replace a quick report after separate confirmation")
    args = parser.parse_args()
    poster = getattr(args, "poster", None)
    if args.command == "template":
        kind = next((k for k in templates() if k.split("（")[0] == args.type), None)
        if not kind:
            parser.error("未知论文类型")
        with args.draft.open("x", encoding="utf8") as f:
            f.write(deep_outline(kind, args.mode, args.discussion, args.direction) if deep else outline(kind, symbols=args.symbols))
        if deep:
            with poster.open("x", encoding="utf8") as f:
                json.dump(poster_template(), f, ensure_ascii=False, indent=2)
    elif args.command == "check":
        text = args.draft.read_text(encoding="utf-8-sig")
        count = check_body(text, deep)
        if deep:
            generate(text, poster, args.draft.parent)
        shots = check_screenshots(text, args.draft.parent, args.source)
        print(preflight(text, deep))
        print("characters:", count, "screenshots:", len(shots), "source checked:", bool(args.source))
    elif args.command == "update":
        print(update(args.source, args.draft, args.report_dir, confirmed=args.confirmed,
                     poster=poster, upgrade=getattr(args, "upgrade", False),
                     localize=getattr(args, "localize", False)))
    elif args.command == "crop":
        crop(args.source, args.page, args.box, args.output)
    else:
        print(build(args.source, args.draft, folder=args.folder, existing=args.existing,
                    export_root=args.export_root, archive=args.archive, poster=poster))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
