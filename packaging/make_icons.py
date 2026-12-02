"""Растеризует иконку assets/liftoverz.svg в файлы для сборок:

  assets/liftoverz.png  — 256x256: значок окна программы и пункт меню Linux;
  assets/liftoverz.ico  — 16...256 (кадры BMP): exe для Windows и установщик NSIS;
  assets/liftoverz.icns — 16...1024 с полями по сетке Apple: LiftOverZ.app.

Нужны cairosvg и Pillow:  pip install cairosvg pillow;  запуск:  python packaging/make_icons.py
В CI не запускается: готовые файлы лежат в репозитории, после правки SVG их нужно пересоздать.
"""
import io
import os
import re

import cairosvg
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

# Каждый размер рисуется из SVG отдельно (а не уменьшается из 256): мелкие значки остаются чёткими.
ICO_SIZES = [16, 20, 24, 32, 40, 48, 64, 128, 256]
ICNS_SIZES = [16, 32, 64, 128, 256, 512, 1024]
# В macOS плитка значка занимает 824 из 1024 точек (сетка Apple), в нашем SVG — 240 из 256.
MAC_SCALE = (824 / 1024) / (240 / 256)


def render(svg_text, size):
    png = cairosvg.svg2png(bytestring=svg_text.encode("utf-8"), output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def with_mac_margins(svg_text):
    """Уменьшает рисунок относительно центра, оставляя поля, принятые для значков macOS."""
    head = re.match(r"\s*<svg[^>]*>", svg_text)
    body = svg_text[head.end():svg_text.rindex("</svg>")]
    group = f'<g transform="translate(128 128) scale({MAC_SCALE:.4f}) translate(-128 -128)">'
    return head.group(0) + group + body + "</g></svg>"


def main():
    with open(os.path.join(ASSETS, "liftoverz.svg"), encoding="utf-8") as f:
        svg = f.read()

    render(svg, 256).save(os.path.join(ASSETS, "liftoverz.png"), optimize=True)

    ico = [render(svg, s) for s in ICO_SIZES]
    ico[-1].save(os.path.join(ASSETS, "liftoverz.ico"), format="ICO", sizes=[(s, s) for s in ICO_SIZES],
                 append_images=ico[:-1], bitmap_format="bmp")

    mac_svg = with_mac_margins(svg)
    icns = [render(mac_svg, s) for s in ICNS_SIZES]
    icns[-1].save(os.path.join(ASSETS, "liftoverz.icns"), format="ICNS", append_images=icns[:-1])

    for name in ("liftoverz.png", "liftoverz.ico", "liftoverz.icns"):
        path = os.path.join(ASSETS, name)
        print(f"{path}: {os.path.getsize(path)} bytes")


if __name__ == "__main__":
    main()
