"""Draws specimen.png: every character, and syllables shaped by HarfBuzz."""
import sys
from pathlib import Path

import freetype
import uharfbuzz as hb
from PIL import Image, ImageDraw, ImageFont

from glyphs import BASE, LETTERS, PUNCTUATION, SIGNS

ROOT = Path(__file__).resolve().parent.parent
TTF = ROOT / "fonts" / "AzzuraLampung-Regular.ttf"
NAMES = [n for n, _ in LETTERS] + [n for n, _, _ in SIGNS] + [n for n, _ in PUNCTUATION]
CODE = {n: chr(BASE + i) for i, n in enumerate(NAMES)}


def text(*names):
    return "".join(CODE.get(n, n) for n in names)


def draw(img, x, y, string, size, ink=(17, 17, 17)):
    """Shape `string`, draw it with its baseline at y, and return the end x."""
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(TTF))))
    buf = hb.Buffer()
    buf.add_str(string)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    face = freetype.Face(str(TTF))
    face.set_pixel_sizes(0, size)
    k = size / 1000
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        face.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        g, b = face.glyph, face.glyph.bitmap
        if b.width:
            mask = Image.frombytes("L", (b.width, b.rows), bytes(b.buffer), "raw", "L", b.pitch)
            img.paste(ink, (round(x + pos.x_offset * k) + g.bitmap_left, round(y - pos.y_offset * k) - g.bitmap_top), mask)
        x += pos.x_advance * k
    return x


def width(string, size):
    return draw(Image.new("RGB", (1, 1)), 0, 0, string, size)


SYLLABLES = [("ki", "i"), ("ku", "u"), ("ke", "e"), ("ko", "o"), ("ke (bicek)", "eBicek"), ("kai", "ai"), ("kau", "au"),
             ("kar", "r"), ("kang", "ng"), ("kan", "n"), ("kah", "h"), ("k", "nengen")]
WORDS = [("lampung", ("la", "ma", "nengen", "pa", "u", "ng")), ("kaganga", ("ka", "ga", "nga")),
         ("bing", ("ba", "i", "ng")), ("tun", ("ta", "u", "n")), ("ser", ("sa", "eBicek", "r")), ("goh", ("ga", "o", "h"))]


def main():
    img = Image.new("RGB", (1500, 1740), "white")
    d, label = ImageDraw.Draw(img), ImageFont.load_default(22)
    top = 130
    for cols, size, step, items in (
            (10, 130, 190, [(n, CODE[n]) for n, _ in LETTERS]),
            (6, 130, 230, [(n, text("ka", s)) for n, s in SYLLABLES]),
            (6, 120, 230, [(n, CODE[n]) for n, _ in PUNCTUATION]),
            (3, 170, 250, [(n, text(*w)) for n, w in WORDS])):
        for i, (name, string) in enumerate(items):
            x, y = img.width / cols * (i % cols + .5), top + i // cols * step
            draw(img, x - width(string, size) / 2, y, string, size)
            d.text((x, y + 75), name, font=label, fill=(110, 110, 110), anchor="mm")
        top += -(-len(items) // cols) * step + 50
    img.save(ROOT / "specimen.png")


if __name__ == "__main__":
    sys.exit(main())
