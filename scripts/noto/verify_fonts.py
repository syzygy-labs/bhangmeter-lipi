#!/usr/bin/env python3
"""Verification for the four Bhangmeter N variants.

1. Coordinate/component diffs proving only intended changes:
   Stock vs sources; Unlined vs Stock; Quarter vs Stock; Linked vs Quarter.
2. Unlined: zero residual ink inside the removed band (551,622) for every
   processed glyph, and below-551 ink area identical to stock on a sample.
3. HarfBuzz shaping: all four variants vs stock Noto Sans Devanagari.
"""
import json, string, sys
sys.path.insert(0, "/home/hatch/workspace/bhangmeter-font/noto-variants")
import pathops
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from common import DEV_SRC, LAT_SRC, OUTD

R = {}
def glyph_sig(font, name):
    g = font["glyf"][name]
    if g.numberOfContours == 0:
        return ("empty",)
    if g.isComposite():
        return ("comp", tuple((c.glyphName, c.x, c.y, c.flags)
                              for c in g.components))
    coords, ends, flags = g.getCoordinates(font["glyf"])
    return ("simple", tuple(map(tuple, coords)), tuple(ends), tuple(flags))

dev = TTFont(DEV_SRC); lat = TTFont(LAT_SRC)
stock = TTFont(f"{OUTD}/BhangmeterNStock-Regular.ttf")
unl = TTFont(f"{OUTD}/BhangmeterNUnlined-Regular.ttf")
qrt = TTFont(f"{OUTD}/BhangmeterNQuarter-Regular.ttf")
lnk = TTFont(f"{OUTD}/BhangmeterNLinked-Regular.ttf")
order = stock.getGlyphOrder()
latin_names = set(json.load(open(f"{OUTD}/build-log-stock.json"))["latin_merged"])

# ---- 1a. Stock vs sources
bad = []
for n in order:
    if n in latin_names:
        if glyph_sig(stock, n) != glyph_sig(lat, n):
            bad.append(("stock-latin", n))
    else:
        if glyph_sig(stock, n) != glyph_sig(dev, n):
            bad.append(("stock-dev", n))
    if stock["hmtx"][n] != (lat if n in latin_names else dev)["hmtx"][n]:
        bad.append(("stock-hmtx", n))
R["stock_vs_sources_problems"] = bad
print("stock vs sources problems:", bad[:10], "count", len(bad))

# ---- 1b. Unlined vs Stock
log_u = json.load(open(f"{OUTD}/build-log-unlined.json"))
processed = set(log_u["processed"]); empty = set(log_u["became_empty"])
bad = []
for n in order:
    if n in processed:
        continue
    if glyph_sig(unl, n) != glyph_sig(stock, n):
        bad.append(n)
R["unlined_untouched_problems"] = bad
print("unlined: non-processed glyphs differing:", bad[:10], len(bad))

def drawn_path(font, name):
    gs = font.getGlyphSet()
    p = pathops.Path()
    gs[name].draw(pathops.PathPen(p, gs))
    return p

def band_ink(font, name, lo, hi):
    p = drawn_path(font, name)
    if not p.bounds:
        return 0.0
    x0, _, x1, _ = p.bounds
    rect = pathops.Path()
    rect.moveTo(x0 - 100, lo); rect.lineTo(x1 + 100, lo)
    rect.lineTo(x1 + 100, hi); rect.lineTo(x0 - 100, hi)
    rect.close()
    return pathops.op(p, rect, pathops.PathOp.INTERSECTION).area

resid = {}
for n in sorted(processed - empty):
    a = band_ink(unl, n, 551, 622)
    if a > 0:
        resid[n] = a
R["unlined_residual_band_ink"] = resid
print("unlined: glyphs with residual ink in (551,622):", resid)

# below-551 area identity on a sample (incl. composites via drawn paths)
sample = ["uni0915", "uni0924", "uni0928", "uni092E", "uni092A", "uni0939",
          "uni0938", "uni0905", "uni0917", "uni0926", "uni0915.uni093F",
          "uni0939.uni0942"]
areas = {}
for n in sample:
    if n not in order:
        continue
    a0 = band_ink(stock, n, -3000, 551)
    a1 = band_ink(unl, n, -3000, 551)
    areas[n] = {"stock": round(a0, 1), "unlined": round(a1, 1),
                "diff_pct": round(100 * abs(a0 - a1) / a0, 3) if a0 else 0.0}
R["unlined_below551_area_sample"] = areas
print("unlined below-551 area sample:", areas)

# ---- 1c. Quarter vs Stock
bad, illegal = [], []
log_q = json.load(open(f"{OUTD}/build-log-quarter.json"))
thinned = set(log_q["devanagari_thinned"]); barred = set(log_q["latin_barred"])
for n in order:
    s0, s1 = glyph_sig(stock, n), glyph_sig(qrt, n)
    if n in thinned:
        if s0[0] != "simple" or s1[0] != "simple":
            bad.append(("thinned-not-simple", n)); continue
        c0, c1 = s0[1], s1[1]
        if len(c0) != len(c1) or s0[2] != s1[2]:
            bad.append(("thinned-structure", n)); continue
        for (x0, y0), (x1, y1) in zip(c0, c1):
            if (x0, y0) != (x1, y1) and not (y0 == 622 and y1 == 569 and x0 == x1):
                illegal.append((n, (x0, y0), (x1, y1)))
    elif n in barred:
        if s1[0] != "simple" or len(s1[2]) != len(s0[2]) + 1:
            bad.append(("barred-structure", n))
    else:
        if s0 != s1:
            bad.append(("quarter-untouched", n))
R["quarter_structure_problems"] = bad[:20]
R["quarter_illegal_point_changes"] = illegal[:20]
print("quarter problems:", bad[:5], "illegal point changes:", illegal[:5])

# ---- 1d. Linked vs Quarter
analysis = json.load(open(f"{OUTD}/linked-analysis.json"))
bad = []
inc_names = {r["glyph"] for r in analysis.values() if r["included"]}
for n in order:
    s0, s1 = glyph_sig(qrt, n), glyph_sig(lnk, n)
    if n in inc_names:
        if s1[0] != "simple" or len(s1[2]) != len(s0[2]) + 1:
            bad.append(("linked-structure", n))
    elif s0 != s1:
        bad.append(("linked-untouched", n))
R["linked_problems"] = bad[:20]
print("linked problems:", bad[:5], "count", len(bad))

# ---- 2. Shaping
STRINGS = ["क्ष", "त्र", "ज्ञ", "हिन्दी", "क्षत्रिय त्रिशूल", "क्त", "द्य",
           "र्क", "ष्ट्र", "हिन्दी हमारी भाषा है",
           "कल shaam ko hum Dilli ja rahe hain",
           "मेरा phone घर पर रह गया, battery भी dead है",
           "कर्म धर्म अर्थ", "विद्यालय", "स्वतंत्रता", "प्रज्ञा", "द्वारका",
           "महाराष्ट्र",
           "सुबह की metro में आज फिर भीड़ थी, और मैं दरवाज़े के पास खड़ा phone पर news पढ़ रहा था।",
           "the quick brown fox jumps over the lazy dog"]

def shape(path, text):
    face = hb.Face(open(path, "rb").read())
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [(i.codepoint, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

base = [shape(DEV_SRC, s) for s in STRINGS]
R["shaping"] = {}
for label, f in [("stock", stock), ("unlined", unl), ("quarter", qrt),
                 ("linked", lnk)]:
    path = f"{OUTD}/BhangmeterN{label.capitalize()}-Regular.ttf"
    diffs = [STRINGS[i] for i, s in enumerate(STRINGS)
             if shape(path, s) != base[i]]
    R["shaping"][label] = {"strings": len(STRINGS), "diffs": diffs}
    print(f"shaping {label}: {len(STRINGS) - len(diffs)}/{len(STRINGS)} identical; diffs: {diffs}")

json.dump(R, open(f"{OUTD}/verify-report.json", "w"), indent=1,
          ensure_ascii=False)
print("verify-report.json written")
