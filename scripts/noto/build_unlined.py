#!/usr/bin/env python3
"""Bhangmeter N Unlined v0.0-experimental.

From N Stock: remove ONLY the Devanagari headline band, exactly
y 551-622, per glyph, via boolean difference (skia-pathops). Latin
untouched. This build SUPERSEDES bare-v0, which cut a wider strip
(y 545-640, margins above and below the true band) AND carried a
pathops replay bug: chained qCurveTo entries were replayed with only
their first two points, distorting glyphs by ~5% of ink area. Here the
replay passes ALL points of each qCurveTo entry to TTGlyphPen (the fix
proven in the Mukta Unlined build), the band is the exact measured
band with no margins, and below-band ink area is verified identical
to stock on a sample of glyphs (see verify_fonts.py).
"""
import json, sys
sys.path.insert(0, "/home/hatch/workspace/bhangmeter-font/noto-variants")
import pathops
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.pens.ttGlyphPen import TTGlyphPen
from common import OUTD, rename, save_both

SRC = f"{OUTD}/BhangmeterNStock-Regular.ttf"
OUT = f"{OUTD}/BhangmeterNUnlined-Regular.ttf"
BAND_LO, BAND_HI = 551, 622
X_PAD = 100

NOTE = ("Bhangmeter N Unlined 0.0-experimental: Noto Sans Devanagari with "
        "the headline (shirorekha) band y 551-622 deliberately removed "
        "glyph by glyph; Latin (Noto Sans, merged) untouched. Supersedes "
        "the bare-v0 experiment (wider strip + replay bug). Derived from "
        "Noto Sans Devanagari and Noto Sans (Copyright The Noto Project "
        "Authors) under the SIL Open Font License 1.1. Experimental.")

font = TTFont(SRC)
glyf = font["glyf"]
gs = font.getGlyphSet()
order = font.getGlyphOrder()
stock_log = json.load(open(f"{OUTD}/build-log-stock.json"))
latin_names = set(stock_log["latin_merged"])

targets = [n for n in order
           if n not in latin_names and n != ".notdef"
           and glyf[n].numberOfContours != 0]
print(f"targets: {len(targets)} of {len(order)} glyphs")

# pass A: draw pristine outlines
paths = {}
for name in targets:
    p = pathops.Path()
    try:
        gs[name].draw(pathops.PathPen(p, gs))
    except Exception as e:
        print("DRAW FAIL", name, e)
        continue
    paths[name] = p
print(f"paths drawn: {len(paths)}")

conic_seen = set()

def replay(out_path):
    # FIXED replay: qCurveTo receives ALL points of the chained entry
    # (bare-v0 passed only the first two -> ~5% ink distortion).
    tp = TTGlyphPen(gs)
    for verb, pts in out_path.segments:
        if verb == "moveTo":
            tp.moveTo(pts[0])
        elif verb == "lineTo":
            tp.lineTo(pts[0])
        elif verb == "qCurveTo":
            tp.qCurveTo(*pts)
        elif verb == "conicTo":
            conic_seen.add("conicTo")
            tp.qCurveTo(*pts)
        elif verb == "cubicTo":
            tp.curveTo(*pts)
        elif verb == "closePath":
            tp.closePath()
        else:
            raise ValueError(f"unknown verb {verb!r}")
    return tp.glyph()

processed, became_empty, no_band_ink, errors = [], [], [], []
for name, p in paths.items():
    x0, y0, x1, y1 = p.bounds
    if y1 <= BAND_LO:
        no_band_ink.append(name)
        continue
    rect = pathops.Path()
    rx0, rx1 = x0 - X_PAD, x1 + X_PAD
    rect.moveTo(rx0, BAND_LO); rect.lineTo(rx1, BAND_LO)
    rect.lineTo(rx1, BAND_HI); rect.lineTo(rx0, BAND_HI)
    rect.close()
    try:
        inter = pathops.op(p, rect, pathops.PathOp.INTERSECTION)
        if inter.area == 0:
            no_band_ink.append(name)
            continue
        out = pathops.op(p, rect, pathops.PathOp.DIFFERENCE)
    except Exception as e:
        errors.append({"glyph": name, "error": f"op: {e}"})
        continue
    processed.append(name)
    if not list(out.segments) or out.area == 0:
        glyf[name] = Glyph()
        became_empty.append(name)
        continue
    try:
        ng = replay(out)
    except Exception as e:
        errors.append({"glyph": name, "error": f"replay: {e}"})
        continue
    ng.recalcBounds(glyf)
    glyf[name] = ng

print(f"processed: {len(processed)}  became_empty: {became_empty}")
print(f"no band ink: {len(no_band_ink)}  errors: {errors}")
if conic_seen:
    print("WARNING conic segments seen")

rename(font, "Bhangmeter N Unlined", "BhangmeterNUnlined-Regular", NOTE)
save_both(font, OUT)
print("saved", OUT)
json.dump({"source": SRC, "band_removed": [BAND_LO, BAND_HI],
           "targets_count": len(targets), "processed": processed,
           "became_empty": became_empty, "no_band_ink_count": len(no_band_ink),
           "errors": errors, "conic_segments": sorted(conic_seen)},
          open(f"{OUTD}/build-log-unlined.json", "w"), indent=1, ensure_ascii=False)
