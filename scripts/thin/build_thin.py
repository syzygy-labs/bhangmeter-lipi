#!/usr/bin/env python3
"""Bhangmeter Thin v0.1 — build script.

Concept (Y. A., 2026-12-09): ONE font file containing
  (1) Devanagari glyphs from Noto Sans Devanagari Regular with the shirorekha
      (headline) thickness HALVED, and
  (2) Latin glyphs from Noto Sans Regular carrying a headline bar at the SAME
      height and the SAME halved thickness, running above/through them
      (capitals/ascenders strike through — documented v0 behaviour, as in
      baseline-v0; no improvisation around collisions).

Band math (both source fonts UPM 1000, scale factor 1.0) — CORRECTED SPEC
(Y. A., 2026-12-09 01:33 EST; an earlier build used 586-622 and was rebuilt):
  Noto Sans Devanagari headline band measured from the file: y 551-622 (71 thick).
  Halved: keep the BOTTOM edge at 551, move the TOP edge 622 -> 587.
  New band everywhere: y 551-587, thickness 36.
  WHY the bottom edge is the fixed one: Devanagari glyphs hang from / connect
  to the headline at its BOTTOM edge (551), where their stems meet it. Thinning
  upward from the bottom would have broken every stem's connection to the bar.

Thinning rule (Devanagari): for every simple glyph, on every headline contour
(a contour whose maximum y is exactly 622 AND which has points at y == 551,
the band's bottom edge), move every point at y == 622 (the band's top edge)
down to y == 587. Bottom-edge points and everything below stay exactly where
they are. Points at y == 622 on contours without a 551 bottom edge (dandas,
head marks — not headline bars) are not touched. Composite glyphs are not
edited directly — they inherit the thinning from their components.

Latin merge: the Devanagari font already bundles a Latin set, but its outlines
and metrics differ from Noto Sans Regular (digits 551 vs 572 advance, different
punctuation spacing). Per spec, the Latin is taken FROM Noto Sans Regular:
glyph outlines + hmtx for A-Z a-z 0-9 and . , ; : ! ? ' ' - are copied over the
same glyph names in the Devanagari font (glyph order, cmap, GSUB/GPOS and all
Devanagari tables untouched — a glyph-level merge; fontTools' Merger would
keep the first font's glyphs for duplicate names, silently keeping the bundled
Latin instead of Noto Sans's). Then each letter/figure glyph gets ONE bar
contour: x = 0..advance, y = 551..587. No bar on punctuation or space.
Composite glyphs built from barred letters (Agrave, eacute, ...) inherit the
bar through their components — same behaviour as baseline-v0, noted in README.

Both sources are SIL OFL 1.1; the derivative keeps the licence and does not
use the reserved name "Noto". Family: "Bhangmeter Thin", version 0.1.
"""
import copy, json, string
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.pens.ttGlyphPen import TTGlyphPen

BASE = "/home/hatch/workspace/bhangmeter-font"
DEV_SRC = f"{BASE}/baseline-v0/refs/NotoSansDevanagari-Regular.ttf"
LAT_SRC = f"{BASE}/baseline-v0/refs/NotoSans-Regular.ttf"
OUT = f"{BASE}/thin-v1/BhangmeterThin-Regular.ttf"
LOG = f"{BASE}/thin-v1/build-log.json"

BOT, OLD_TOP, NEW_TOP = 551, 622, 587

dev = TTFont(DEV_SRC)
lat = TTFont(LAT_SRC)
glyf = dev["glyf"]

# ---------------------------------------------------------------- thinning
changed, skipped_no_bottom, offcurve_moved = [], [], []
points_moved_total = 0
for name in dev.getGlyphOrder():
    g = glyf[name]
    if g.isComposite() or g.numberOfContours <= 0:
        continue
    coords, ends, flags = g.getCoordinates(glyf)
    coords = list(coords); flags = list(flags)
    new = list(coords)
    start, touched, has_headline, has_top_only = 0, False, False, False
    for e in ends:
        seg = coords[start:e + 1]
        if seg and max(p[1] for p in seg) == OLD_TOP:
            if any(p[1] == BOT for p in seg):
                has_headline = True
                for i in range(start, e + 1):
                    x, y = coords[i]
                    if y == OLD_TOP:
                        new[i] = (x, NEW_TOP)
                        touched = True
                        points_moved_total += 1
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
      f"{points_moved_total} top-edge points moved {OLD_TOP}->{NEW_TOP} "
      f"(bottom edge {BOT} untouched)")
print(f"skipped (622-top contour but no 551 bottom edge — not a headline bar): "
      f"{skipped_no_bottom}")
print(f"glyphs where off-curve top-edge points were also moved: "
      f"{sorted(set(offcurve_moved))}")

# ---------------------------------------------------------------- latin merge
dcmap = dev.getBestCmap()
lat_targets = (string.ascii_uppercase + string.ascii_lowercase + string.digits
               + ".,;:!?'’-")
names = []
for ch in lat_targets:
    n = dcmap[ord(ch)]
    lg = lat["glyf"][n]
    assert not lg.isComposite() and not glyf[n].isComposite(), n
    glyf[n] = copy.deepcopy(lg)
    dev["hmtx"][n] = lat["hmtx"][n]
    names.append(n)
print(f"latin: outlines+hmtx copied from Noto Sans for {len(names)} glyphs")

# ---------------------------------------------------------------- latin bars
glyphSet = dev.getGlyphSet()
barred = []
for ch in string.ascii_uppercase + string.ascii_lowercase + string.digits:
    n = dcmap[ord(ch)]
    glyph = glyf[n]
    adv = dev["hmtx"][n][0]
    pen = TTGlyphPen(glyphSet)
    glyph.draw(pen, glyf)
    # rectangle in the same point order as baseline-v0 (matches outer winding)
    pen.moveTo((0, BOT))
    pen.lineTo((0, NEW_TOP))
    pen.lineTo((adv, NEW_TOP))
    pen.lineTo((adv, BOT))
    pen.closePath()
    ng = pen.glyph()
    ng.recalcBounds(glyf)
    glyf[n] = ng
    barred.append(n)
print(f"latin: bar contour (0..advance, {BOT}..{NEW_TOP}) added to {len(barred)} glyphs")

# ---------------------------------------------------------------- naming
note = ("Bhangmeter Thin 0.1: derived from Noto Sans Devanagari and Noto Sans "
        "under the SIL Open Font License 1.1. The Devanagari shirorekha is "
        "thinned from 71 to 36 units (band 551-622 -> 551-587, bottom edge "
        "fixed at 551 where the stems connect, top edge lowered); Latin "
        "glyphs from Noto Sans carry a bar at the same band. "
        "Experimental, not a finished font.")
name = dev["name"]
for nid, val in [(1, "Bhangmeter Thin"), (2, "Regular"),
                 (3, "0.1;Bhangmeter Thin Regular"),
                 (4, "Bhangmeter Thin Regular"), (6, "BhangmeterThin-Regular"),
                 (16, "Bhangmeter Thin"), (17, "Regular")]:
    name.setName(val, nid, 3, 1, 0x409)
    name.setName(val, nid, 1, 0, 0)
name.setName("Version 0.1", 5, 3, 1, 0x409)
name.setName("Version 0.1", 5, 1, 0, 0)
old_copy = name.getDebugName(0) or ""
name.setName(old_copy + " | " + note, 0, 3, 1, 0x409)
name.setName(old_copy + " | " + note, 0, 1, 0, 0)
name.setName(note, 10, 3, 1, 0x409)
name.setName(note, 10, 1, 0, 0)

dev.save(OUT)
print("saved", OUT)

json.dump({
    "band": {"old": [BOT, OLD_TOP], "new": [BOT, NEW_TOP],
             "thickness_old": OLD_TOP - BOT, "thickness_new": NEW_TOP - BOT,
             "fixed_edge": "bottom (551) — stems connect to the bar there"},
    "devanagari_thinned_simple_glyphs": changed,
    "points_moved": points_moved_total,
    "skipped_headline_no_bottom_edge": skipped_no_bottom,
    "offcurve_points_moved_glyphs": sorted(set(offcurve_moved)),
    "latin_copied_glyphs": names,
    "latin_barred_glyphs": barred,
}, open(LOG, "w"), indent=1, ensure_ascii=False)
print("log written", LOG)
