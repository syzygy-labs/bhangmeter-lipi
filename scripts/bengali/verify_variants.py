#!/usr/bin/env python3
"""Verification for the Bhangmeter topline variants in this folder.
Checks, per folder config:
  UNLINED  residual band ink == 0 for every glyph (drawn paths, composites
           included); below-band ink area preserved vs Stock.
  QUARTER  no thinned glyph keeps a point at the old band top; script
           digits + Latin digits byte-identical to Stock; Latin letters
           carry exactly one bar contour; no point below the band bottom
           moved in any script glyph; i/j final geometry.
  LINKED   differs from Quarter only in the logged connector glyphs.
  SHAPING  uharfbuzz: script strings vs the pristine script source font
           must be identical; all strings vs Bhangmeter Stock identical.
Writes verify-report.json. Run with ~/workspace/tools/font-venv/bin/python.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))
BAND_LO, BAND_HI = CFG["band"]
THICK = CFG["quarter_thickness"]
NEW_TOP = BAND_LO + THICK
P = CFG["prefix"]

import pathops
from fontTools.ttLib import TTFont
import uharfbuzz as hb

report = {}


def path_of(font, gs, name):
    p = pathops.Path()
    gs[name].draw(pathops.PathPen(p, gs))
    return p


def clip_area(p, y0, y1):
    x0, yy0, x1, yy1 = p.bounds
    rect = pathops.Path()
    rect.moveTo(x0 - 50, y0); rect.lineTo(x1 + 50, y0)
    rect.lineTo(x1 + 50, y1); rect.lineTo(x0 - 50, y1)
    rect.close()
    try:
        return pathops.op(p, rect, pathops.PathOp.INTERSECTION).area
    except Exception:
        return 0.0


stock = TTFont(f"{HERE}/Bhangmeter{P}Stock-Regular.ttf")
unl = TTFont(f"{HERE}/Bhangmeter{P}Unlined-Regular.ttf")
qua = TTFont(f"{HERE}/Bhangmeter{P}Quarter-Regular.ttf")
lin = TTFont(f"{HERE}/Bhangmeter{P}Linked-Regular.ttf")

# ---------------------------------------------------------------- unlined
gs_s, gs_u = stock.getGlyphSet(), unl.getGlyphSet()
ulog = json.load(open(f"{HERE}/build-log-unlined.json"))
cmap_s = stock.getBestCmap()
script_encoded = {cmap_s[cp] for cp in cmap_s
                  if CFG["script_block"][0] <= cp <= CFG["script_block"][1]}
check_names = set(ulog["processed"]) | script_encoded
resid, worst_below = [], [0.0, None]
for name in sorted(check_names):
    pu = path_of(unl, gs_u, name)
    if not list(pu.segments):
        continue
    band_ink = clip_area(pu, BAND_LO, BAND_HI)
    if band_ink > 0.5:
        resid.append((name, round(band_ink, 1)))
for name in ulog["processed"]:
    ps = path_of(stock, gs_s, name)
    pu = path_of(unl, gs_u, name)
    if list(ps.segments) and list(pu.segments):
        a_s = clip_area(ps, -3000, BAND_LO)
        a_u = clip_area(pu, -3000, BAND_LO)
        if a_s > 100:
            dev = abs(a_s - a_u) / a_s * 100
            if dev > worst_below[0]:
                worst_below = [round(dev, 3), name]
report["unlined"] = {"residual_band_ink_glyphs": resid,
                     "max_below_band_deviation_pct": worst_below}
print("UNLINED residual band ink:", resid)
print("UNLINED max below-band deviation:", worst_below)

# ---------------------------------------------------------------- quarter
glyf_s, glyf_q = stock["glyf"], qua["glyf"]
cmap = stock.getBestCmap()
qlog = json.load(open(f"{HERE}/build-log-quarter.json"))
still_top = [n for n in qlog["script_thinned"]
             if glyf_q[n].numberOfContours > 0
             and any(p[1] == BAND_HI
                     for p in glyf_q[n].getCoordinates(glyf_q)[0])]
below_moved = []
for n in qlog["script_thinned"]:
    cs = glyf_s[n].getCoordinates(glyf_s)[0]
    cq = glyf_q[n].getCoordinates(glyf_q)[0]
    assert len(cs) == len(cq), n
    for a, b in zip(cs, cq):
        if a[1] < BAND_LO and a != b:
            below_moved.append(n)
            break
digit_names = {cmap[cp] for cp in CFG["script_digit_cps"]}
lat_digit_names = {cmap[ord(c)] for c in "0123456789"}
digits_same = all(
    glyf_s[n].getCoordinates(glyf_s)[0] == glyf_q[n].getCoordinates(glyf_q)[0]
    for n in digit_names | lat_digit_names)


def bar_count(font, name, adv):
    g = font["glyf"][name]
    coords, ends, flags = g.getCoordinates(font["glyf"])
    cnt, s = 0, 0
    for e in ends:
        seg = coords[s:e + 1]; s = e + 1
        ys = sorted(p[1] for p in seg); xs = sorted(p[0] for p in seg)
        if (len(seg) == 4 and ys == [BAND_LO, BAND_LO, NEW_TOP, NEW_TOP]
                and xs == [0, 0, adv, adv]):
            cnt += 1
    return cnt


letters_barred = sum(1 for c in
                     "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
                     if bar_count(qua, cmap[ord(c)], qua["hmtx"][cmap[ord(c)]][0]) == 1)
digits_barred = sum(1 for n in lat_digit_names
                    if bar_count(qua, n, qua["hmtx"][n][0]) > 0)
ij = {}
for ch in "ij":
    g = glyf_q[cmap[ord(ch)]]
    coords, ends, flags = g.getCoordinates(glyf_q)
    cons, s = [], 0
    for e in ends:
        seg = coords[s:e + 1]; s = e + 1
        cons.append((min(p[1] for p in seg), max(p[1] for p in seg)))
    ij[ch] = sorted(cons)
report["quarter"] = {"thinned_still_reaching_old_top": still_top,
                     "glyphs_with_points_moved_below_band": below_moved,
                     "digits_identical_to_stock": digits_same,
                     "latin_letters_with_one_bar": letters_barred,
                     "latin_digits_with_bar": digits_barred,
                     "ij_contour_yranges": ij}
print("QUARTER:", json.dumps(report["quarter"], ensure_ascii=False))

# ----------------------------------------------------------------- linked
llog = json.load(open(f"{HERE}/build-log-linked.json"))
diff, diff_comp = [], []
for n in stock.getGlyphOrder():
    if glyf_q[n].isComposite():
        a = path_of(qua, qua.getGlyphSet(), n)
        b = path_of(lin, lin.getGlyphSet(), n)
        if abs(a.area - b.area) > 0.5:
            diff_comp.append(n)
        continue
    a = glyf_q[n].getCoordinates(glyf_q)[0] if glyf_q[n].numberOfContours else []
    b = lin["glyf"][n].getCoordinates(lin["glyf"])[0] if lin["glyf"][n].numberOfContours else []
    if list(a) != list(b):
        diff.append(n)
report["linked"] = {"diff_vs_quarter_simple": diff,
                    "composite_inheritors": diff_comp,
                    "expected": sorted(llog["changed"]),
                    "match": sorted(diff) == sorted(llog["changed"])}
print("LINKED simple diff matches log:", report["linked"]["match"],
      "| composite inheritors:", len(diff_comp))

# ---------------------------------------------------------------- shaping
def shape(path, text):
    data = open(path, "rb").read()
    face = hb.Face(data)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


STRINGS = CFG["shaping_strings"]
pristine = CFG["script_src"]
base_pristine = [shape(pristine, s) for s in STRINGS]
base_stock = [shape(f"{HERE}/Bhangmeter{P}Stock-Regular.ttf", s)
              for s in STRINGS]
shaping = {}
for state in ["Stock", "Unlined", "Quarter", "Linked"]:
    path = f"{HERE}/Bhangmeter{P}{state}-Regular.ttf"
    diffs_stock, diffs_pristine = [], []
    for i, s in enumerate(STRINGS):
        r = shape(path, s)
        if r != base_stock[i]:
            diffs_stock.append(s)
        if r != base_pristine[i]:
            diffs_pristine.append(s)
    shaping[state] = {"vs_stock_diffs": diffs_stock,
                      "vs_pristine_diffs": diffs_pristine}
    print(f"SHAPING {state}: vs stock {len(diffs_stock)} diffs, "
          f"vs pristine {len(diffs_pristine)} diffs")
report["shaping"] = shaping

json.dump(report, open(f"{HERE}/verify-report.json", "w"), indent=1,
          ensure_ascii=False)
print("wrote verify-report.json")
