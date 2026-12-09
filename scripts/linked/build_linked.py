#!/usr/bin/env python3
"""Bhangmeter Linked v0.0-experimental — build script.

Directive (Y. A., 2026-12-09 03:05 EST), the final experiment of the
night: CONNECTORS. Start from Bhangmeter Quarter and, for the English
characters that do NOT cross above the topline, draw a straight
perpendicular (vertical) connector from the topline down to the point
of the character closest to the topline. Ties (several points at the
same maximum height — u, v, w are his examples) resolve to the
RIGHTMOST point.

MEASUREMENT (analyze_linked.py, results in analysis.json):
  A glyph is INCLUDED iff its body ink — all contours except the
  Quarter bar rectangle — has its true outline maximum (on-curve points
  and quadratic curve extrema both checked) strictly below the band's
  bottom edge, y < 566.
  INCLUDED (17): a c e g m n o p q r s u v w x y z
    - the x-height letters: tops at y 470-477 (Mukta x-height 468 +
      overshoot). Connector drops ~89-96 units to the band.
  EXCLUDED (45): A-Z (cap height 630, some 639), 0-9 (630-639),
    b d h k l (ascenders at y 710 — they overshoot even the cap
    height), f (715), t (620 — enters and crosses the whole band),
    and — measured, worth noting — i and j: their DOTS top out at
    y 700, passing clean through the band and sitting above it. The
    dotted letters cross above the topline by their dots, so by the
    rule as stated they get no connector.

CONNECTOR GEOMETRY: one vertical rectangle per included glyph,
thickness 16 — the same as the topline ("thin-as-topline") — centred
on the connection x (cx-8 .. cx+8), spanning y = body ymax .. 582,
i.e. from the letter's closest point UP through the band's bottom
edge (566) to the band's top edge (582), so it merges into the bar
with no seam. Bottom edge sits exactly on the body's topmost point.

TIES: candidate points within 0.75 units of the outline maximum count
as tied; the rightmost wins. Every included glyph's maximum in fact
lands on on-curve points (no fractional extrema needed). The flat-top
letters tie across both corners of a stem/arch top; u, v, w, x, y tie
across both stems/peaks — in each case the connector lands on the
OUTER (right) corner of the rightmost stem/peak, half over the stem,
half over the counter-side air. That is the rule as stated, applied
literally; the README flags the look.

Devanagari: completely untouched (coordinate-verified). Latin originals
byte-identical plus exactly one connector contour per included glyph
(coordinate-verified in verify_linked.py). Family renamed
"Bhangmeter Linked" ("Mukta" is Ek Type's name, not used). Derivation
+ Ek Type copyright in the name table, README.md and OFL.txt.
Source chain: Mukta (SIL OFL 1.1) -> Bhangmeter Quarter -> this build.
"""
import json, shutil, string
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen

BASE = "/home/hatch/workspace/bhangmeter-font"
SRC = f"{BASE}/quarter-v0/BhangmeterQuarter-Regular.ttf"
OUT_TTF = f"{BASE}/linked-v0/BhangmeterLinked-Regular.ttf"
OUT_WOFF2 = f"{BASE}/linked-v0/BhangmeterLinked-Regular.woff2"
BAND_LO, BAND_HI, THICK = 566, 582, 16

analysis = json.load(open(f"{BASE}/linked-v0/analysis.json"))
font = TTFont(SRC)
glyf = font["glyf"]
cmap = font.getBestCmap()
glyphSet = font.getGlyphSet()

changed = []
for ch, r in analysis.items():
    if not r["included"]:
        continue
    name = r["glyph"]
    glyph = glyf[name]
    assert not glyph.isComposite(), name
    cx = int(round(r["connect_x"]))
    y0 = int(round(r["body_ymax"]))
    pen = TTGlyphPen(glyphSet)
    glyph.draw(pen, glyf)
    # connector rectangle, same winding as the Quarter bar contour
    pen.moveTo((cx - THICK // 2, y0))
    pen.lineTo((cx - THICK // 2, BAND_HI))
    pen.lineTo((cx + THICK // 2, BAND_HI))
    pen.lineTo((cx + THICK // 2, y0))
    pen.closePath()
    ng = pen.glyph()
    ng.recalcBounds(glyf)
    glyf[name] = ng
    changed.append({"char": ch, "glyph": name, "connect_x": cx,
                    "from_y": y0, "to_y": BAND_HI,
                    "rect": [cx - THICK // 2, y0, cx + THICK // 2, BAND_HI]})
    print(f"{ch}: connector x={cx} ({cx-THICK//2}..{cx+THICK//2}), y {y0}..{BAND_HI}")

nm = font["name"]
fam = "Bhangmeter Linked"
for nid, val in [(1, fam), (2, "Regular"), (3, "Bhangmeter Linked Regular v0.0-experimental"),
                 (4, "Bhangmeter Linked Regular"), (6, "BhangmeterLinked-Regular"),
                 (16, fam), (17, "Regular")]:
    nm.setName(val, nid, 3, 1, 0x409)
    nm.setName(val, nid, 1, 0, 0)
note = ("Version 0.0-experimental; Bhangmeter Linked = Bhangmeter Quarter plus "
        "connectors: every Latin "
        "letter whose body stays below the quarter line (band y 566-582) gets one "
        "straight vertical drop, 16 units thick, from the line down to the body's "
        "closest point (rightmost point when several tie at the top). Derived from "
        "Mukta by Girish Dalvi and Yashodeep Gholap, Ek Type, under SIL OFL 1.1, "
        "via Bhangmeter Quarter.")
nm.setName(note, 5, 3, 1, 0x409)
nm.setName(note, 5, 1, 0, 0)
font["head"].fontRevision = 0.0

font.save(OUT_TTF)
print("saved", OUT_TTF)
font.flavor = "woff2"
font.save(OUT_WOFF2)
print("saved", OUT_WOFF2)

shutil.copy(f"{BASE}/quarter-v0/OFL.txt", f"{BASE}/linked-v0/OFL.txt")
json.dump({"source": SRC, "band": [BAND_LO, BAND_HI], "connector_thickness": THICK,
           "connector_span": "body ymax .. 582 (through the band bottom 566, merging into the bar)",
           "changed": changed},
          open(f"{BASE}/linked-v0/build-log.json", "w"), indent=1)
print("log written")
