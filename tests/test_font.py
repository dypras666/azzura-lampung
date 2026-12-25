"""Checks the built TTF. Run after sources/build.py: python tests/test_font.py"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

import uharfbuzz as hb
from fontTools.ttLib import TTFont

from glyphs import BASE, LETTERS, PUNCTUATION, SIGNS

PATH = ROOT / "fonts" / "AzzuraLampung-Regular.ttf"
FONT = TTFont(PATH)
HB = hb.Font(hb.Face(hb.Blob.from_file_path(str(PATH))))
LETTER = [chr(BASE + i) for i in range(len(LETTERS))]
SIGN = {n: (chr(BASE + len(LETTERS) + i), kind) for i, (n, kind, _) in enumerate(SIGNS)}


def boxes(string):
    """Bounding box of every glyph after shaping."""
    buf = hb.Buffer()
    buf.add_str(string)
    buf.guess_segment_properties()
    hb.shape(HB, buf)
    x, out = 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        g = FONT["glyf"][FONT.getGlyphName(info.codepoint)]
        dx, dy = x + pos.x_offset, pos.y_offset
        out.append((g.xMin + dx, g.yMin + dy, g.xMax + dx, g.yMax + dy))
        x += pos.x_advance
    return out


class Lampung(unittest.TestCase):
    def test_every_character_has_a_glyph(self):
        count = len(LETTERS) + len(SIGNS) + len(PUNCTUATION)
        self.assertEqual(count, 37)
        for code in range(BASE, BASE + count):
            self.assertGreater(FONT["glyf"][FONT.getBestCmap()[code]].numberOfContours, 0)

    def test_woff2_has_the_same_characters(self):
        self.assertEqual(TTFont(PATH.with_suffix(".woff2")).getBestCmap(), FONT.getBestCmap())

    def test_signs_clear_every_letter(self):
        for letter in LETTER:
            for name, (sign, kind) in SIGN.items():
                a, b = boxes(letter + sign)
                with self.subTest(letter=hex(ord(letter)), sign=name):
                    if kind in ("above", "final"):
                        self.assertGreater(b[1], a[3])
                    elif kind == "below":
                        self.assertLess(b[3], a[1])
                    else:
                        self.assertGreater(b[0], a[2])
                    if kind != "right":
                        self.assertTrue(a[0] < (b[0] + b[2]) / 2 < a[2])

    def test_vowel_and_final_stand_side_by_side(self):
        for letter in LETTER:
            for v, (vowel, vk) in SIGN.items():
                for f, (final, fk) in SIGN.items():
                    if vk == "above" and fk == "final":
                        _, a, b = boxes(letter + vowel + final)
                        with self.subTest(letter=hex(ord(letter)), signs=v + "+" + f):
                            self.assertGreater(b[0], a[2])

    def test_nothing_is_clipped(self):
        hhea = FONT["hhea"]
        for letter in LETTER:
            for sign, _ in SIGN.values():
                for box in boxes(letter + sign):
                    self.assertLessEqual(box[3], hhea.ascent)
                    self.assertGreaterEqual(box[1], hhea.descent)


if __name__ == "__main__":
    unittest.main()
