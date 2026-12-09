#!/usr/bin/env python3
"""Bhangmeter N Quarter v0.0-experimental.

From N Stock:
  * Devanagari headline thinned to ONE QUARTER: 71 -> 18 thick.
    BOTTOM EDGE FIXED at 551 (where stems connect), top edge lowered
    622 -> 569. New band 551-569. Method: the thin-v1 point-move —
    on headline contours (max y == 622 AND a point at y == 551), move
    every point at y == 622 down to 569. Composite glyphs inherit from
    their components. If point-move finds no headline contour in a
    glyph that nevertheless has 622-top ink, that glyph is listed as
    a fallback candidate in the log (boolean fallback only if any).
  * Latin (Noto Sans glyphs as merged in N Stock): ONE bar contour
    per letter/figure, x = 0..advance, y = 551..569 — the same quarter
    band. Capitals (714) and ascenders strike through it: expected,
    standing iteration list.
"""
import json, string, sys
sys.path.insert(0, "/home/hatch/workspace/bhangmeter-font/noto-variants")
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.pens.ttGlyphPen import TTGlyphPen
from common import OUTD, rename, save_both

SRC = f"{OUTD}/BhangmeterNStock-Regular.ttf"
OUT = f"{OUTD}/BhangmeterNQuarter-Regular.ttf"
BOT, OLD_TOP, NEW_TOP = 551, 622, 569

NOTE = ("Bhangmeter N Quarter 0.0-experimental: Noto Sans Devanagari "
        "headline thinned to a quarter (71 -> 18 units; band 551-622 -> "
        "551-569, bottom edge fixed at 551 where the stems connect), and "
        "the same 18-unit line added across the Latin letters (Noto Sans) "
        "at the same height. Derived from Noto Sans Devanagari and Noto "
        "Sans (Copyright The Noto Project Authors) under the SIL Open "
        "Font License 1.1. Experimental.")

font = TTFont(SRC)
glyf = font["glyf"]
cmap = font.getBestCmap()
stock_log = json.load(open(f"{OUTD}/build-log-stock.json"))
latin_names = set(stock_log["latin_merged"])

# ---------------------------------------------------------------- thinning
changed, skipped_no_bottom, points_moved = [], [], 0
offcurve_moved = []
for name in font.getGlyphOrder():
    if name in latin_names:
        continue
    g = glyf[name]
    if g.isComposite() or g.numberOfContours <= 0:
        continue
    coords, ends, flags = g.getCoordinates(glyf)
    coords = list(coords); flags = list(flags)
    new = list(coords)
    start, touched, has_top_only = 0, False, False
    for e in ends:
        seg = coords[start:e + 1]
        if seg and max(p[1] for p in seg) == OLD_TOP:
            if any(p[1] == BOT for p in seg):
                for i in range(start, e + 1):
                    x, y = coords[i]
                    if y == OLD_TOP:
                        new[i] = (x, NEW_TOP)
                        touched = True
                        points_moved += 1
                        if not (flags[i] & 1):
                            offcurve_moved.append(name)
            else:
                has_top_only = True
        start = e + 1
    if touched:
        g.coordinates = GlyphCoordinates(new)
        g.endPtsOfContours = list(ends)
        g.flags = flags
        g.recalcBounds(glyf)
        changed.append(name)
    elif has_top_only:
        skipped_no_bottom.append(name)

print(f"devanagari: {len(changed)} simple glyphs thinned, "
      f"{points_moved} top-edge points moved {OLD_TOP}->{NEW_TOP}")
print(f"skipped (622-top contour, no 551 bottom — not a headline bar): "
      f"{skipped_no_bottom}")

# ---------------------------------------------------------------- latin bars
glyphSet = font.getGlyphSet()
barred = []
for ch in string.ascii_uppercase + string.ascii_lowercase + string.digits:
    n = cmap[ord(ch)]
    glyph = glyf[n]
    adv = font["hmtx"][n][0]
    pen = TTGlyphPen(glyphSet)
    glyph.draw(pen, glyf)
    pen.moveTo((0, BOT))
    pen.lineTo((0, NEW_TOP))
    pen.lineTo((adv, NEW_TOP))
    pen.lineTo((adv, BOT))
    pen.closePath()
    ng = pen.glyph()
    ng.recalcBounds(glyf)
    glyf[n] = ng
    barred.append(n)
print(f"latin: bar contour (0..advance, {BOT}..{NEW_TOP}) added to "
      f"{len(barred)} glyphs")

rename(font, "Bhangmeter N Quarter", "BhangmeterNQuarter-Regular", NOTE)
save_both(font, OUT)
print("saved", OUT)
json.dump({"source": SRC,
           "band": {"old": [BOT, OLD_TOP], "new": [BOT, NEW_TOP],
                    "thickness_old": 71, "thickness_new": 18},
           "devanagari_thinned": changed, "points_moved": points_moved,
           "skipped_no_bottom": skipped_no_bottom,
           "offcurve_moved_glyphs": sorted(set(offcurve_moved)),
           "latin_barred": barred, "boolean_fallback_used": []},
          open(f"{OUTD}/build-log-quarter.json", "w"), indent=1,
          ensure_ascii=False)
