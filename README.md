# Azzura Lampung

An open font for the Lampung script (aksara Lampung, had Lampung) of Sumatra, Indonesia: 20 letters, 12 signs and 5 punctuation marks.

![All characters of the font](specimen.png)

## Use it

- **On a computer:** install [`AzzuraLampung-Regular.ttf`](fonts/AzzuraLampung-Regular.ttf) and choose "Azzura Lampung" in your program.
- **To type:** download this repository and open `index.html`. It turns Latin letters into Lampung script, which you can copy.
- **On a web page:**

  ```css
  @font-face { font-family: "Azzura Lampung"; src: url(AzzuraLampung-Regular.woff2) format("woff2"); }
  ```

- **As pictures:** `svg/` has one file per character, for places that cannot load a font, such as a GitHub page.

## Code points

Unicode does not have the Lampung script yet. A proposal is under review ([L2/26-194](https://unicode.org/L2/L2026/26194-lampungic.pdf)). Until it is accepted, this font uses the Private Use Area, so **the text is readable only where this font is available**. Elsewhere it shows as empty boxes.

The order follows [L2/16-073](https://unicode.org/L2/L2016/16073-lampung.pdf). When Unicode assigns code points, the font will get them too, and the private ones will keep working.

The current proposal has 19 letters. It leaves out some characters that schools teach since the reform of 1985 and that this font has: gha, the vowel signs e and o, the comma, the exclamation mark and the question mark. If it is accepted as it is, those will stay private.

| Code points | Characters |
|---|---|
| U+EF80–EF93 | ka ga nga pa ba ma ta da na ca ja nya ya a la ra sa wa ha gha |
| U+EF94–EF9A | vowel signs i, u, e, o, ê (bicek), ai, au |
| U+EF9B–EF9E | final r, ng, n, h |
| U+EF9F | nengen (no vowel) |
| U+EFA0–EFA4 | full stop, comma, exclamation mark, question mark, start of text |

Type a syllable as letter, vowel sign, final consonant. A vowel sign and a final consonant above the same letter stand side by side.

## Letter shapes

The shapes are the modern ones taught in schools. They were drawn from scratch as strokes, after comparing the charts in L2/16-073, [L2/22-058](https://www.unicode.org/L2/L2022/22058-lampung-cmt.pdf) and [Omniglot](https://omniglot.com/writing/lampungscript.htm). No outlines were taken from another font. They have not been reviewed by a teacher or scholar of the script yet: corrections are welcome as issues.

Lampung has no digits of its own in common use, so the font has none.

## Build

```sh
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python sources/build.py      # fonts/ and svg/
.venv/bin/python sources/specimen.py   # specimen.png
.venv/bin/python tests/test_font.py
```

`sources/glyphs.py` holds the drawings.

## Licence

[SIL Open Font License 1.1](OFL.txt): free to use, embed, change and share, also commercially. The font may not be sold on its own.
