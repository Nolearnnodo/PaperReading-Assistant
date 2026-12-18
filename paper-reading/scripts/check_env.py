"""Offline diagnostic. Does not install packages, open papers or render a PDF."""
import argparse
import json
import shutil
import sys


def probe():
    checks = {"Python >= 3.9": sys.version_info >= (3, 9)}
    try:
        from PIL import Image, ImageFont, ImageDraw, PngImagePlugin
        checks["Pillow"] = hasattr(Image, "Resampling") and hasattr(ImageDraw.ImageDraw, "textbbox")
    except (OSError, ImportError):
        checks["Pillow"] = False
    try:
        from draw_figure import font
        font(16)
        checks["chart_font"] = True
    except (OSError, ImportError, ValueError):
        checks["chart_font"] = False
    for tool in ("pdfinfo", "pdftoppm", "pdfimages", "xelatex"):
        checks[tool] = bool(shutil.which(tool))
    return checks


def describe(checks):
    missing = [k for k, ok in checks.items() if not ok and k != "chart_font"]
    tips = []
    if not checks["Python >= 3.9"]:
        tips.append("Use Python 3.9 or later.")
    if not checks["Pillow"]:
        tips.append("Install requirements.txt with this Python interpreter.")
    if not checks["chart_font"]:
        tips.append("For charts, pass --font with a local CJK font.")
    if not checks["xelatex"]:
        tips.append("Install XeLaTeX with ctex and Fandol, or deliver a Markdown draft.")
    if not all(checks[t] for t in ("pdfinfo", "pdftoppm", "pdfimages")):
        tips.append("Add the Poppler CLI tools to PATH. Do not move the source PDF.")
    return {"python": sys.version.split()[0], "checks": checks, "missing": missing,
            "tips": tips, "not_tested": ["TeX packages and rendering", "network", "Zotero",
                                            "image generation", "client file permissions"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="exit 1 on missing report dependencies")
    args = parser.parse_args()
    data = describe(probe())
    print(json.dumps(data, indent=2))
    return int(args.strict and bool(data["missing"]))


if __name__ == "__main__":
    sys.exit(main())
