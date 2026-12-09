#!/usr/bin/env python3
"""Bhangmeter Quarter — verification.

1. Coordinate diff stock Mukta vs Quarter for EVERY glyph:
   - Devanagari targets: changed points may ONLY be y 630 -> 582, on a
     headline contour (or the uni1CEE exception contour). Point counts and
     flags identical. NO point at y <= 566 may change anywhere.
   - Latin A-Z a-z 0-9: original contours byte-identical, plus exactly one
     added contour = rectangle (0,566)-(adv,582).
   - Every other glyph: coordinates identical (composites compared by
     component records).
2. Below-band ink: for every thinned glyph, pathops area of the glyph
   clipped to y < 566 must be IDENTICAL stock vs Quarter (the removed
   material is only the top of the bar). Uses the fixed replay (all
   qCurveTo points passed through).
3. Band state after build: no headline contour retains a point at y=630;
   sample glyphs' bar tops now at 582, undersides still at 566.
"""
import json, string
import pathops
from fontTools.ttLib import TTFont

BASE = "/home/hatch/workspace/bhangmeter-font"
SRC = f"{BASE}/mukta-proof/Mukta-Regular.ttf"
NEW = f"{BASE}/quarter-v0/BhangmeterQuarter-Regular.ttf"
UNDER, OLD_TOP, NEW_TOP = 566, 630, 582

stock = TTFont(SRC); new = TTFont(NEW)
sg, ng_ = stock["glyf"], new["glyf"]
cmap = stock.getBestCmap(); order = stock.getGlyphOrder()
assert order == new.getGlyphOrder()
assert stock["hmtx"].metrics == new["hmtx"].metrics, "hmtx changed!"

targets = set()
for cp, name in cmap.items():
    if (0x0900 <= cp <= 0x097F) or (0xA8E0 <= cp <= 0xA8FF) or (0x1CD0 <= cp <= 0x1CFF):
        targets.add(name)
for name in order:
    if ".dv" in name:
        targets.add(name)
targets.discard(".notdef")
latin62 = {cmap[ord(c)] for c in string.ascii_uppercase + string.ascii_lowercase + string.digits}
log = json.load(open(f"{BASE}/quarter-v0/build-log.json"))
thinned = set(log["thinned_point_move"]) | set(log["exception_glyphs"])

problems = []
moved_points = 0
band_state = {"still_630_on_headline": [], "sample": {}}

def contours_of(font_glyf, name):
    g = font_glyf[name]
    if g.numberOfContours <= 0:
        return None
    if g.isComposite():
        return ("composite", [(c.glyphName, c.x, c.y, c.flags) for c in g.components])
    coords, ends, flags = g.getCoordinates(font_glyf)
    out, start = [], 0
    for e in ends:
        out.append([(coords[i], flags[i]) for i in range(start, e + 1)])
        start = e + 1
    return out

for name in order:
    a, b = contours_of(sg, name), contours_of(ng_, name)
    if name in latin62:
        adv = stock["hmtx"][name][0]
        rect = [((0, UNDER), 1), ((0, NEW_TOP), 1), ((adv, NEW_TOP), 1), ((adv, UNDER), 1)]
        if a is None or b is None or len(b) != len(a) + 1:
            problems.append(f"{name}: latin contour count {None if a is None else len(a)} -> {None if b is None else len(b)}")
            continue
        if a != b[:-1]:
            problems.append(f"{name}: latin original contours changed")
        got = [(tuple(p), fl) for p, fl in b[-1]]
        if got != rect:
            problems.append(f"{name}: added contour is not the band rectangle: {got}")
        continue
    if a != b:
        if name not in targets:
            problems.append(f"{name}: NON-TARGET glyph changed")
            continue
        if a is None or b is None or isinstance(a, tuple) or isinstance(b, tuple) or len(a) != len(b):
            problems.append(f"{name}: contour structure changed")
            continue
        for ci, (ca, cb) in enumerate(zip(a, b)):
            if len(ca) != len(cb):
                problems.append(f"{name} contour {ci}: point count changed")
                continue
            onys_a = [p[1] for p, fl in ca if fl & 1]
            is_hl = (OLD_TOP in onys_a and UNDER in onys_a) or (name == "uni1CEE" and OLD_TOP in onys_a and 564 in onys_a)
            for (pa, fa), (pb, fb) in zip(ca, cb):
                if fa != fb:
                    problems.append(f"{name} contour {ci}: flag changed at {pa}")
                if pa != pb:
                    if pa[1] == OLD_TOP and pb == (pa[0], NEW_TOP) and is_hl:
                        moved_points += 1
                    else:
                        problems.append(f"{name} contour {ci}: illegal move {pa} -> {pb} (headline={is_hl})")
                    if pa[1] <= UNDER:
                        problems.append(f"{name} contour {ci}: UNDERSIDE/BELOW point moved {pa} -> {pb}")

print(f"coordinate diff: {moved_points} points moved (all must be 630->582 on headline contours)")
print(f"problems: {len(problems)}")
for p in problems[:30]:
    print("  !", p)

# ---- band state on samples + no 630 left on headline contours
for name in ["Ka.dv", "Ta.dv", "Ha.dv", "Ma.dv", "Sa.dv", "Shirorekha.dv"]:
    cs = contours_of(ng_, name)
    tops = sorted({p[1] for c in cs for p, fl in c if fl & 1})
    band_state["sample"][name] = {"oncurve_ys_near_top": [y for y in tops if y >= 540]}
for name in thinned:
    cs = contours_of(ng_, name)
    for c in cs:
        onys = [p[1] for p, fl in c if fl & 1]
        if OLD_TOP in onys and NEW_TOP in onys:
            band_state["still_630_on_headline"].append(name)
print("sample band state:", json.dumps(band_state["sample"]))
print("headline contours still reaching 630:", sorted(set(band_state["still_630_on_headline"])))

# ---- below-band ink identity (pathops, fixed replay)
def clipped_area(font, name, ymax):
    gs = font.getGlyphSet()
    p = pathops.Path()
    gs[name].draw(pathops.PathPen(p, gs))
    x0, y0, x1, y1 = p.bounds
    rect = pathops.Path()
    rect.moveTo(x0 - 100, -3000); rect.lineTo(x1 + 100, -3000)
    rect.lineTo(x1 + 100, ymax); rect.lineTo(x0 - 100, ymax); rect.close()
    return pathops.op(p, rect, pathops.PathOp.INTERSECTION).area

area_mismatch = []
for name in sorted(thinned):
    a1 = clipped_area(stock, name, UNDER)
    a2 = clipped_area(new, name, UNDER)
    if a1 != a2:
        area_mismatch.append((name, a1, a2))
print(f"below-band (y<{UNDER}) ink area identical for {len(thinned) - len(area_mismatch)}/{len(thinned)} thinned glyphs")
for m in area_mismatch[:20]:
    print("  ! area mismatch:", m)

json.dump({"moved_points": moved_points, "problems": problems,
           "band_state": band_state, "area_mismatch": area_mismatch},
          open(f"{BASE}/quarter-v0/verify-report.json", "w"), indent=1, ensure_ascii=False)
print("verify-report.json written")
