#!/usr/bin/env python3
"""Bhangmeter N Linked — analysis + build (v0.0-experimental).

From N Quarter: for Latin glyphs whose BODY ink (all contours except
the quarter bar rectangle) stays strictly below the band's bottom edge
(y < 551), add ONE vertical connector: thickness 18 (the quarter
line's own thickness), centred on the body's highest point, ties ->
RIGHTMOST highest point (true outline extrema: on-curve points and
quadratic curve extrema both checked; tie tolerance 0.75 units, as in
the Mukta Linked analysis). The connector spans body ymax -> 569 (up
through the band, merging into the bar). Devanagari untouched.
"""
import json, string, sys
sys.path.insert(0, "/home/hatch/workspace/bhangmeter-font/noto-variants")
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from common import OUTD, rename, save_both

SRC = f"{OUTD}/BhangmeterNQuarter-Regular.ttf"
OUT = f"{OUTD}/BhangmeterNLinked-Regular.ttf"
BAND_LO, BAND_HI, THICK = 551, 569, 18
TIE_TOL = 0.75

NOTE = ("Bhangmeter N Linked 0.0-experimental: Bhangmeter N Quarter plus "
        "one perpendicular connector (18 units, the line's own thickness) "
        "from the topline down to the highest point of every Latin letter "
        "whose body stays below the line — rightmost point on ties. "
        "Derived from Noto Sans Devanagari and Noto Sans (Copyright The "
        "Noto Project Authors) under the SIL Open Font License 1.1. "
        "Experimental.")

font = TTFont(SRC)
glyf = font["glyf"]
cmap = font.getBestCmap()

def contours_of(name):
    g = glyf[name]
    coords, ends, flags = g.getCoordinates(glyf)
    out, start = [], 0
    for e in ends:
        out.append([(coords[i][0], coords[i][1], bool(flags[i] & 1))
                    for i in range(start, e + 1)])
        start = e + 1
    return out

def is_bar(contour, adv):
    if len(contour) != 4 or not all(p[2] for p in contour):
        return False
    xs = sorted(p[0] for p in contour); ys = sorted(p[1] for p in contour)
    return xs == [0, 0, adv, adv] and ys == [BAND_LO, BAND_LO, BAND_HI, BAND_HI]

def segments(contour):
    pts = list(contour)
    if not pts[0][2]:
        if pts[-1][2]:
            pts = [pts[-1]] + pts[:-1]
        else:
            mx = ((pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2)
            pts = [(mx[0], mx[1], True)] + pts
    segs, cur, i, n = [], pts[0], 0, len(pts)
    while i < n - 1:
        nxt = pts[i + 1]
        if nxt[2]:
            segs.append(("line", cur, nxt)); cur = nxt; i += 1
        else:
            nxt2 = pts[(i + 2) % n]
            end = nxt2 if nxt2[2] else ((nxt[0] + nxt2[0]) / 2,
                                        (nxt[1] + nxt2[1]) / 2, True)
            segs.append(("quad", cur, nxt, end)); cur = end; i += 2
    if cur != pts[0]:
        segs.append(("line", cur, pts[0]))
    return segs

def top_candidates(contour):
    cand = []
    for s in segments(contour):
        if s[0] == "line":
            _, a, b = s
            cand += [(a[0], a[1], "on-curve"), (b[0], b[1], "on-curve")]
        else:
            _, a, c, b = s
            cand += [(a[0], a[1], "on-curve"), (b[0], b[1], "on-curve")]
            d = a[1] - 2 * c[1] + b[1]
            if d != 0:
                t = (a[1] - c[1]) / d
                if 0 < t < 1:
                    y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t ** 2 * b[1]
                    x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t ** 2 * b[0]
                    cand.append((x, y, "curve-extremum"))
    return cand

rows = {}
for ch in string.ascii_uppercase + string.ascii_lowercase + string.digits:
    name = cmap[ord(ch)]
    adv = font["hmtx"][name][0]
    cons = contours_of(name)
    bars = [c for c in cons if is_bar(c, adv)]
    body = [c for c in cons if not is_bar(c, adv)]
    assert len(bars) == 1, (ch, len(bars))
    cand = [p for c in body for p in top_candidates(c)]
    ymax = max(p[1] for p in cand)
    ties = sorted({(round(x, 1), round(y, 1), k) for x, y, k in cand
                   if ymax - y <= TIE_TOL}, key=lambda p: -p[0])
    rows[ch] = {"glyph": name, "advance": adv, "body_ymax": round(ymax, 1),
                "included": ymax < BAND_LO,
                "tie_points": [{"x": x, "y": y, "kind": k} for x, y, k in ties],
                "connect_x": ties[0][0]}
    r = rows[ch]
    print(f"{ch}  ymax={r['body_ymax']:7.1f}  "
          f"{'INCLUDE' if r['included'] else 'exclude'}  -> x={r['connect_x']}")

json.dump(rows, open(f"{OUTD}/linked-analysis.json", "w"), indent=1)

# ---------------------------------------------------------------- build
glyphSet = font.getGlyphSet()
changed = []
for ch, r in rows.items():
    if not r["included"]:
        continue
    name = r["glyph"]
    glyph = glyf[name]
    assert not glyph.isComposite(), name
    cx = int(round(r["connect_x"]))
    y0 = int(round(r["body_ymax"]))
    pen = TTGlyphPen(glyphSet)
    glyph.draw(pen, glyf)
    pen.moveTo((cx - THICK // 2, y0))
    pen.lineTo((cx - THICK // 2, BAND_HI))
    pen.lineTo((cx + THICK // 2, BAND_HI))
    pen.lineTo((cx + THICK // 2, y0))
    pen.closePath()
    ng = pen.glyph()
    ng.recalcBounds(glyf)
    glyf[name] = ng
    changed.append(name)
print(f"connectors added: {len(changed)}")

rename(font, "Bhangmeter N Linked", "BhangmeterNLinked-Regular", NOTE)
save_both(font, OUT)
print("saved", OUT)
json.dump({"source": SRC, "band": [BAND_LO, BAND_HI], "thickness": THICK,
           "changed": changed,
           "included_chars": [c for c, r in rows.items() if r["included"]],
           "excluded_chars": [c for c, r in rows.items() if not r["included"]]},
          open(f"{OUTD}/build-log-linked.json", "w"), indent=1,
          ensure_ascii=False)
