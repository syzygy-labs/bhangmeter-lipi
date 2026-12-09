#!/usr/bin/env python3
"""Bhangmeter Quarter v0.0-experimental — build script.

Directive (Y. A., 2026-12-09 02:45 EST): the middle path — a line on BOTH
scripts at ONE-QUARTER of the original thickness, running across the tops
of the English words too. Base: Mukta (Ek Type, OFL 1.1), the same base as
Bhangmeter Unlined (../mukta-bare-v0/).

BAND MATH — measured from Mukta-Regular.ttf itself:
  The Unlined build measured the headline band by ink profile as
  y 565-630 (thickness 65). The point geometry underneath that measurement:
  the bar's TOP-edge points sit at y = 630 and its BOTTOM-edge (underside)
  points sit at y = 566 (575 headline contours; exactly one, uni1CEE, has
  its underside at 564). There are no bar points at y = 565 — the four
  y=565 points in the file are unrelated off-curve points. So the band as
  drawn is 566-630 (64 thick by points, 65 by ink profile).

  THE BOTTOM-EDGE RULE (settled 2026-12-09, Y. A.'s correction on the Thin
  build): the bottom edge is the fixed edge — Devanagari stems connect to
  the headline at its underside, so thinning must take material off the
  TOP. Applied here: underside points at 566 DO NOT MOVE; top-edge points
  move 630 -> 582. New band: y 566-582, thickness 16 — exactly one quarter
  of the 64-unit drawn band (16.25 would be a quarter of the 65-unit ink
  measure). The spec's nominal "565-581" is this same band stated off the
  ink-profile numbers; the file's own underside coordinate (566) is what
  was kept fixed, so both edges sit 1 unit above the nominal figures and
  the thickness is exactly 16.

METHOD — Devanagari thinning (the deliberate point-move method of
thin-v1/build_thin.py, adapted to Mukta's construction):
  Mukta's Devanagari glyphs are ALL simple (no composites among the 829
  target glyphs), so components/inheritance do not come into it.
  A HEADLINE CONTOUR = a contour containing an on-curve point at y=630
  (bar top edge) AND an on-curve point at y=566 (bar underside) — the bar
  is part of the letter's own contour in Mukta, so the contour's max y may
  exceed 630 (e.g. vowelA.dv peaks at 639 above its bar segment); the rule
  is per-contour, not per-glyph-max. On every headline contour, move EVERY
  point at y == 630 (on- and off-curve) down to y == 582. Underside points
  and everything below are untouched — proven by coordinate diff in
  verify_quarter.py (no point at y <= 566 changes anywhere in the font).

  Classification of the 829 target glyphs (measured, see build-log.json):
   * 702 glyphs have >= 1 headline contour -> point-move.
   * uni1CEE: its bar-like top contour has its underside at y=564 instead
     of 566 (and one off-curve point at 630). Same move applied to that
     contour (all its y=630 points -> 582); its resulting band is 564-582
     (18 thick). Listed as the single exception.
   * 4 glyphs have points at y=630 but NO headline contour and are left
     UNTHINNED, because their 630s are not a bar:
       - Reph.dv, RephBindu.dv, RephChandrabindu.dv — a single on-curve
         point at y=630 where the reph hook (which rides ABOVE the
         headline, yMax 900) passes through that height. Not a bar edge.
       - uni1CF5 (Vedic sign Jihvamuliya) — an all-straight-line crown
         shape whose four peaks touch y=630; there is no underside and
         no horizontal bar run. Moving the peaks would flatten the sign.
     No glyph needed the boolean-subtraction fallback ([582, 630] rect):
     Mukta's construction did not defeat the point-move anywhere.
   * 122 glyphs have no point at y=630 at all (below-line forms, pure
     above-line marks) — nothing to thin.
  Shirorekha.dv (the standalone headline glyph) is a pure 566-630
  rectangle; it thins cleanly to 566-582 like everything else.

HINTING: the edited glyphs' stock TrueType instructions are STRIPPED.
The bytecode was written for the 630 top edge and, left in place, snaps
the thinned 582 edge a full pixel off at text sizes (measured: at 32px
the hinted Devanagari bar rendered its top row one pixel above the
unhinted Latin bar's; with programs stripped both render on the same
row). Edited glyphs therefore ship unhinted — the same consequence the
Unlined build documented for its pathops-rewritten glyphs. All other
glyphs keep their stock hinting.

LATIN BARS: Mukta's own Latin glyphs (already in the file) each get ONE
bar contour — a rectangle x = 0..advance, y = 566..582 — the same quarter
band as the Devanagari, so the line runs continuously across English words
at the same height and thickness. A-Z a-z 0-9 only; no bar on punctuation
or space. Mukta cap height is 630 and several figures peak at 639, so
capitals/digits/ascenders strike through the 582 top — expected v0
behaviour (documented in README), not improvised around. Composite Latin
glyphs (accented letters) inherit the bar from their components, as in
the Thin build.

Family renamed "Bhangmeter Quarter" ("Mukta" is Ek Type's name and is not
used). Derivation + Ek Type copyright are carried in the name table,
README.md and OFL.txt. Source: Mukta, SIL OFL 1.1.
"""
import json, string
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.pens.ttGlyphPen import TTGlyphPen

BASE = "/home/hatch/workspace/bhangmeter-font"
SRC = f"{BASE}/mukta-proof/Mukta-Regular.ttf"
OUT_TTF = f"{BASE}/quarter-v0/BhangmeterQuarter-Regular.ttf"
OUT_WOFF2 = f"{BASE}/quarter-v0/BhangmeterQuarter-Regular.woff2"
LOG = f"{BASE}/quarter-v0/build-log.json"

UNDER, OLD_TOP, NEW_TOP = 566, 630, 582   # band 566-582, thickness 16

font = TTFont(SRC)
glyf = font["glyf"]
order = font.getGlyphOrder()
cmap = font.getBestCmap()

targets = set()
for cp, name in cmap.items():
    if (0x0900 <= cp <= 0x097F) or (0xA8E0 <= cp <= 0xA8FF) or (0x1CD0 <= cp <= 0x1CFF):
        targets.add(name)
for name in order:
    if ".dv" in name:
        targets.add(name)
targets.discard(".notdef")
print(f"target Devanagari glyphs: {len(targets)} of {len(order)}")

UNTHINNED_SPECIAL = {
    "Reph.dv": "630 point is the reph hook passing through that height (glyph rides above the headline, yMax 900) — not a bar edge",
    "RephBindu.dv": "same reph-hook pass-through point at y=630 — not a bar edge",
    "RephChandrabindu.dv": "same reph-hook pass-through point at y=630 — not a bar edge",
    "uni1CF5": "all-line crown-shaped Vedic sign; its four y=630 points are shape peaks, no bar underside/run exists",
}
EXCEPTION = {"uni1CEE": "bar-like top contour with underside at y=564 (not 566); same point-move applied, band becomes 564-582 (18 thick)"}

# ---------------------------------------------------------------- thinning
changed, exception_done, unthinned_special, no_top = [], [], [], []
points_moved_total = 0
offcurve_moved = []
programs_stripped = []

for name in sorted(targets):
    g = glyf[name]
    if g.numberOfContours <= 0:
        no_top.append(name)
        continue
    if g.isComposite():
        raise AssertionError(f"unexpected composite target glyph {name}")
    coords, ends, flags = g.getCoordinates(glyf)
    coords = list(coords); flags = list(flags)
    new = list(coords)
    start, touched, has_630 = 0, False, False
    for e in ends:
        seg_idx = range(start, e + 1)
        onys = [coords[i][1] for i in seg_idx if flags[i] & 1]
        if OLD_TOP in onys:
            has_630 = True
        is_headline = (OLD_TOP in onys) and (UNDER in onys)
        is_exception = (name in EXCEPTION) and (OLD_TOP in onys) and (564 in onys)
        if is_headline or is_exception:
            for i in seg_idx:
                x, y = coords[i]
                if y == OLD_TOP:
                    new[i] = (x, NEW_TOP)
                    touched = True
                    points_moved_total += 1
                    if not (flags[i] & 1):
                        offcurve_moved.append(name)
        start = e + 1
    if touched:
        g.coordinates = GlyphCoordinates(new)
        g.endPtsOfContours = list(ends)
        g.flags = flags
        # strip stale hinting: the stock bytecode snaps the OLD 630 top
        # edge and mis-renders the thinned 582 edge (see module docstring)
        if hasattr(g, "program") and g.program and g.program.bytecode:
            from fontTools.ttLib.tables.ttProgram import Program
            g.program = Program()
            programs_stripped.append(name)
        g.recalcBounds(glyf)
        (exception_done if name in EXCEPTION else changed).append(name)
    elif name in UNTHINNED_SPECIAL:
        unthinned_special.append(name)
    elif not has_630:
        no_top.append(name)
    else:
        raise AssertionError(f"{name}: has y=630 points but matched no class")

print(f"devanagari thinned (point-move): {len(changed)} glyphs, "
      f"{points_moved_total} top-edge points moved {OLD_TOP}->{NEW_TOP} "
      f"(underside {UNDER} untouched)")
print(f"exception glyph: {exception_done}")
print(f"unthinned special (630 but no bar): {unthinned_special}")
print(f"no y=630 at all (nothing to thin): {len(no_top)}")
print(f"glyphs with off-curve top-edge points moved: {sorted(set(offcurve_moved))}")
print(f"hinting programs stripped on edited glyphs: {len(programs_stripped)}")
assert len(changed) + len(exception_done) + len(unthinned_special) + len(no_top) == len(targets)

# ---------------------------------------------------------------- latin bars
glyphSet = font.getGlyphSet()
barred = []
for ch in string.ascii_uppercase + string.ascii_lowercase + string.digits:
    n = cmap[ord(ch)]
    glyph = glyf[n]
    assert not glyph.isComposite(), n
    adv = font["hmtx"][n][0]
    pen = TTGlyphPen(glyphSet)
    glyph.draw(pen, glyf)
    # rectangle, same point order as thin-v1 (matches outer winding)
    pen.moveTo((0, UNDER))
    pen.lineTo((0, NEW_TOP))
    pen.lineTo((adv, NEW_TOP))
    pen.lineTo((adv, UNDER))
    pen.closePath()
    ng = pen.glyph()
    ng.recalcBounds(glyf)
    glyf[n] = ng
    barred.append(n)
print(f"latin: bar contour (0..advance, {UNDER}..{NEW_TOP}) added to {len(barred)} glyphs")

# ---------------------------------------------------------------- naming
nm = font["name"]
fam = "Bhangmeter Quarter"
for nid, val in [(1, fam), (2, "Regular"), (3, "Bhangmeter Quarter Regular v0.0-experimental"),
                 (4, "Bhangmeter Quarter Regular"), (6, "BhangmeterQuarter-Regular"),
                 (16, fam), (17, "Regular")]:
    nm.setName(val, nid, 3, 1, 0x409)
    nm.setName(val, nid, 1, 0, 0)
note = ("Version 0.0-experimental; the middle path: Mukta's Devanagari headline "
        "thinned to one-quarter thickness (band y 566-630 -> 566-582, bottom edge "
        "fixed at 566 where the stems connect, top edge lowered) and the same "
        "16-unit line added across the Latin letters and figures. Derived from "
        "Mukta by Girish Dalvi and Yashodeep Gholap, Ek Type, under SIL OFL 1.1.")
nm.setName(note, 5, 3, 1, 0x409)
nm.setName(note, 5, 1, 0, 0)
font["head"].fontRevision = 0.0

font.save(OUT_TTF)
print("saved", OUT_TTF)
font.flavor = "woff2"
font.save(OUT_WOFF2)
print("saved", OUT_WOFF2)

json.dump({
    "source": SRC,
    "band": {"stock_points": [UNDER, OLD_TOP], "stock_ink_measured": [565, 630],
             "new": [UNDER, NEW_TOP], "thickness_stock": OLD_TOP - UNDER,
             "thickness_new": NEW_TOP - UNDER,
             "fixed_edge": "bottom (underside points at y=566 in the file; the 565 figure is the Unlined build's ink-profile strip measure) — no underside point moved"},
    "targets_count": len(targets),
    "thinned_point_move": changed,
    "points_moved": points_moved_total,
    "exception_glyphs": {k: EXCEPTION[k] for k in exception_done},
    "unthinned_special": {k: UNTHINNED_SPECIAL[k] for k in unthinned_special},
    "no_top_count": len(no_top), "no_top": sorted(no_top),
    "offcurve_points_moved_glyphs": sorted(set(offcurve_moved)),
    "hinting_programs_stripped": programs_stripped,
    "boolean_fallback_used": [],
    "latin_barred_glyphs": barred,
    "latin_bar": {"x": "0..advance", "y": [UNDER, NEW_TOP]},
}, open(LOG, "w"), indent=1, ensure_ascii=False)
print("log written", LOG)
