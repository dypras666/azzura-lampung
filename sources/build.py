"""Builds the TTF, the WOFF2 and one SVG per character from glyphs.py."""
import math
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("SOURCE_DATE_EPOCH", "1798156800")  # same input, same bytes

import pathops
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path

from glyphs import BASE, LETTERS, PUNCTUATION, SIGNS

ROOT = Path(__file__).resolve().parent.parent
FAMILY, VERSION = "Azzura Lampung", "0.1.0"
WEIGHT, SIGN_WEIGHT, BEARING = 74, 64, 55
ABOVE, BELOW = 590, -175  # height of the sign anchors
SIGN_X = -330             # signs are drawn left of their origin, for programs that ignore GPOS


def sun():
    """Traditional start-of-text sign."""
    k, cx, cy, r = 0.5523, 250, 230, 95
    d = [f"M{cx+r} {cy} C{cx+r} {cy+k*r} {cx+k*r} {cy+r} {cx} {cy+r} C{cx-k*r} {cy+r} {cx-r} {cy+k*r} {cx-r} {cy} "
         f"C{cx-r} {cy-k*r} {cx-k*r} {cy-r} {cx} {cy-r} C{cx+k*r} {cy-r} {cx+r} {cy-k*r} {cx+r} {cy} Z"]
    for i in range(8):
        p = [(cx + q * math.cos(a), cy + q * math.sin(a))
             for q, a in ((r, i * math.pi / 4), (180, i * math.pi / 4 + .05), (240, i * math.pi / 4 + .4))]
        d.append("M%.1f %.1f Q%.1f %.1f %.1f %.1f" % (*p[0], *p[1], *p[2]))
    return " ".join(d)


def outline(d, weight):
    """Widen the strokes of path data `d` and merge them into one outline."""
    out = pathops.Path()
    for part in re.findall(r"M[^M]+", d):
        p = pathops.Path()
        parse_path(part, p.getPen())
        p.stroke(weight, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
        p.convertConicsToQuads()
        out = pathops.op(out, p, pathops.PathOp.UNION)
    rec = RecordingPen()
    out.draw(rec)
    return rec


def moved(rec, dx, dy=0):
    out = RecordingPen()
    rec.replay(TransformPen(out, (1, 0, 0, 1, dx, dy)))
    return out


def bounds(rec):
    pen = BoundsPen(None)
    rec.replay(pen)
    return pen.bounds


def spaced(rec):
    x0, _, x1, _ = bounds(rec)
    return moved(rec, BEARING - x0), round(x1 - x0 + 2 * BEARING)


def drawings():
    """name -> (outline, advance, kind), in code point order."""
    out = {}
    for name, d in LETTERS:
        out[name + ".lampung"] = (*spaced(outline(d, WEIGHT)), "letter")
    for name, kind, d in SIGNS:
        rec = outline(d, WEIGHT if kind == "right" else SIGN_WEIGHT)
        if kind == "right":
            out["sign_" + name + ".lampung"] = (*spaced(rec), kind)
        else:
            out["sign_" + name + ".lampung"] = (moved(rec, SIGN_X, BELOW if kind == "below" else ABOVE), 0, kind)
    for name, d in PUNCTUATION:
        out[name + ".lampung"] = (*spaced(outline(d or sun(), SIGN_WEIGHT)), "punctuation")
    return out


def features(glyphs):
    """Anchors that put the signs on the letters."""
    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;"]
    y = {"above": ABOVE, "final": ABOVE, "below": BELOW}
    lines += [f"markClass {n} <anchor {SIGN_X} {y[k]}> @{k};" for n, (_, _, k) in glyphs.items() if k in y]
    lines.append("feature mark {")
    for n, (_, adv, k) in glyphs.items():
        if k in ("letter", "right") or n == "dottedCircle":
            mid = adv / 2
            gap = 125 if k != "right" else 0
            lines.append(f"  pos base {n} <anchor {round(mid-gap)} {ABOVE}> mark @above "
                         f"<anchor {round(mid+gap)} {ABOVE}> mark @final <anchor {round(mid)} {BELOW}> mark @below;")
    lines.append("} mark;")
    names = lambda *ks: " ".join(n for n, g in glyphs.items() if g[2] in ks)
    lines.append(f"table GDEF {{ GlyphClassDef [{names('letter', 'right', 'punctuation')}], , [{names('above', 'final', 'below')}], ; }} GDEF;")
    return "\n".join(lines)


def notdef():
    return outline("M0 0 L400 0 L400 600 L0 600 Z", 40)


def dotted_circle():
    at = [(230 + 200 * math.cos(i * math.pi / 6), 230 + 200 * math.sin(i * math.pi / 6)) for i in range(12)]
    return outline(" ".join(f"M{x:.1f} {y:.1f} L{x+.5:.1f} {y:.1f}" for x, y in at), 40)


def main():
    glyphs = drawings()
    cmap = {BASE + i: n for i, n in enumerate(glyphs)}
    empty = RecordingPen()
    glyphs = {".notdef": (*spaced(notdef()), "other"), "space": (empty, 280, "other"),
              "dottedCircle": (*spaced(dotted_circle()), "punctuation"), **glyphs}
    cmap |= {0x20: "space", 0xA0: "space", 0x25CC: "dottedCircle"}

    glyf = {}
    for name, (rec, _, _) in glyphs.items():
        pen = TTGlyphPen(None)
        rec.replay(Cu2QuPen(pen, 0.6, reverse_direction=False))
        glyf[name] = pen.glyph()
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf)
    fb.setupHorizontalMetrics({n: (g[1], getattr(fb.font["glyf"][n], "xMin", 0) or 0) for n, g in glyphs.items()})
    fb.setupHorizontalHeader(ascent=900, descent=-300)
    home = "https://github.com/dypras666/azzura-lampung"
    fb.setupNameTable({
        "copyright": f"Copyright 2026 The Azzura Lampung Project Authors ({home})",
        "familyName": FAMILY, "styleName": "Regular", "uniqueFontIdentifier": f"{VERSION};AzzuraLampung-Regular",
        "fullName": f"{FAMILY} Regular", "version": f"Version {VERSION}", "psName": "AzzuraLampung-Regular",
        "vendorURL": home, "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org",
    })
    fb.setupOS2(version=4, sTypoAscender=900, sTypoDescender=-300, sTypoLineGap=0, usWinAscent=900, usWinDescent=300,
                sxHeight=460, sCapHeight=460, fsSelection=0x40 | 0x80, fsType=0, achVendID="AZZR")
    fb.setupPost(underlinePosition=-220, underlineThickness=60)
    addOpenTypeFeaturesFromString(fb.font, features(glyphs))
    fb.font["head"].fontRevision = 0.1

    fonts, svgs = ROOT / "fonts", ROOT / "svg"
    fonts.mkdir(exist_ok=True)
    svgs.mkdir(exist_ok=True)
    fb.save(fonts / "AzzuraLampung-Regular.ttf")
    fb.font.flavor = "woff2"
    fb.save(fonts / "AzzuraLampung-Regular.woff2")

    for code, name in cmap.items():
        if code < BASE:
            continue
        rec = glyphs[name][0]
        x0, y0, x1, y1 = bounds(rec)
        pad = 40
        pen = SVGPathPen(None, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        rec.replay(TransformPen(pen, (1, 0, 0, -1, pad - x0, y1 + pad)))
        (svgs / (name.removesuffix(".lampung") + ".svg")).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x1-x0+2*pad:.0f} {y1-y0+2*pad:.0f}">'
            '<style>path{fill:#111}@media(prefers-color-scheme:dark){path{fill:#eee}}</style>'
            f'<path d="{pen.getCommands()}"/></svg>\n')
    print(f"{len(cmap)} characters, {(fonts / 'AzzuraLampung-Regular.ttf').stat().st_size} bytes")


if __name__ == "__main__":
    sys.exit(main())
