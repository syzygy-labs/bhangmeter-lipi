#!/usr/bin/env python3
"""Bhangmeter Unlined v0.0-experimental — build script.

Directive (Y. A., 2026-12-09 02:23 EST): "Don't vibe this, go through the
font package to do it deliberately — start with Mukta and take the top line
off the Devanagari characters." Industrial-scale, legibility-led.

MEASURED BAND (from Mukta-Regular.ttf itself, ink-profile method):
  Horizontal ink profiles of क त न म प ग द य र ल व स show stems-only ink
  (a single ~76-80u stem width) for every strip below y=565, and full-width
  ink from y=565 through y=629; no ink at y>=630. So Mukta's headline band
  is exactly y = 565..630 (thickness 65). Top 630 = cap height 630; Latin
  x-height 468 (OS/2, verified). This differs from the bare-v0 Noto
  experiment in two ways: the rectangle is EXACTLY the measured band (no
  545/640 margins), and the source is Mukta, whose Latin was designed
  alongside its Devanagari.

METHOD (per glyph, deliberate):
  * Target set = every glyph that is Devanagari: encoded in the Devanagari
    Unicode blocks, or carrying Mukta's `.dv` glyph-name suffix (766 such
    glyphs: half forms, conjuncts, matra forms, reph/vattu forms...). All
    other glyphs — the entire Latin, figures, punctuation — are NOT touched.
  * Each target glyph is drawn (composites flattened via the glyph set) to
    a skia-pathops Path. If the path has ink inside the band (intersection
    area > 0), subtract a rectangle spanning the glyph's full ink extent
    in x and exactly [565, 630] in y. Material below 565 is byte-identical
    in effect (stems end flush where they met the bar's underside);
    material above 630 (matras, bindu) is untouched.
  * Result replayed segment-by-segment into a TTGlyphPen and written back
    as a simple glyph. Glyph order, cmap, GSUB/GPOS, hmtx: untouched.
  * NO hand-redrawing. Damage is audited separately (audit_unlined.py)
    and the audit list is the repair queue.

Family renamed "Bhangmeter Unlined" (the name "Mukta" is Ek Type's and is
not used). Derivation + Ek Type copyright are carried in the name table,
README.md and OFL.txt. Source: Mukta, SIL OFL 1.1.
"""
import json
import pathops
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.pens.ttGlyphPen import TTGlyphPen

BASE = "/home/hatch/workspace/bhangmeter-font"
SRC = f"{BASE}/mukta-proof/Mukta-Regular.ttf"
OUT = f"{BASE}/mukta-bare-v0/BhangmeterUnlined-Regular.ttf"
LOG = f"{BASE}/mukta-bare-v0/build-log.json"

BAND_LO, BAND_HI = 565, 630
X_PAD = 50

font = TTFont(SRC)
glyf = font["glyf"]
gs = font.getGlyphSet()
order = font.getGlyphOrder()
cmap = font.getBestCmap()

def is_devanagari(name):
    return ".dv" in name

targets = set()
for cp, name in cmap.items():
    if (0x0900 <= cp <= 0x097F) or (0xA8E0 <= cp <= 0xA8FF) or (0x1CD0 <= cp <= 0x1CFF):
        targets.add(name)
for name in order:
    if is_devanagari(name):
        targets.add(name)
targets.discard(".notdef")
print(f"target Devanagari glyphs: {len(targets)} of {len(order)}")

# ---------------------------------------------------------------- pass A
paths = {}
for name in order:
    if name not in targets:
        continue
    g = glyf[name]
    if g.numberOfContours == 0:
        continue
    p = pathops.Path()
    try:
        gs[name].draw(pathops.PathPen(p, gs))
    except Exception as e:
        print(f"DRAW FAIL {name}: {e}")
        continue
    paths[name] = p
print(f"paths drawn: {len(paths)}")

# ---------------------------------------------------------------- pass B
processed, became_empty, no_band_ink, errors = [], [], [], []
conic_seen = set()

def replay(out_path, glyphset):
    # NOTE: pathops groups chained quads into ONE qCurveTo entry whose
    # points are [ctrl, ctrl, ..., end] (intermediate on-curve points are
    # the implied midpoints — exactly TrueType qCurveTo semantics).
    # Passing only the first two points silently drops curve points and
    # distorts the glyph (found by round-trip area check, 2026-12-09).
    tp = TTGlyphPen(glyphset)
    for verb, pts in out_path.segments:
        if verb == "moveTo":
            tp.moveTo(pts[0])
        elif verb == "lineTo":
            tp.lineTo(pts[0])
        elif verb == "qCurveTo":
            tp.qCurveTo(*pts)
        elif verb == "conicTo":
            conic_seen.add("conicTo")
            tp.qCurveTo(*pts)  # weight ignored; none expected from TT sources
        elif verb == "cubicTo":
            tp.curveTo(*pts)
        elif verb == "closePath":
            tp.closePath()
        else:
            raise ValueError(f"unknown verb {verb!r}")
    return tp.glyph()

for name, p in paths.items():
    x0, y0, x1, y1 = p.bounds
    if y1 < BAND_LO:
        no_band_ink.append(name)
        continue
    rect = pathops.Path()
    rx0, rx1 = x0 - X_PAD, x1 + X_PAD
    rect.moveTo(rx0, BAND_LO)
    rect.lineTo(rx1, BAND_LO)
    rect.lineTo(rx1, BAND_HI)
    rect.lineTo(rx0, BAND_HI)
    rect.close()
    try:
        inter = pathops.op(p, rect, pathops.PathOp.INTERSECTION)
        if inter.area == 0:
            no_band_ink.append(name)
            continue
        out = pathops.op(p, rect, pathops.PathOp.DIFFERENCE)
    except Exception as e:
        errors.append({"glyph": name, "error": f"op failed: {e}"})
        continue
    segs = list(out.segments)
    processed.append(name)
    if not segs or out.area == 0:
        glyf[name] = Glyph()
        became_empty.append(name)
        continue
    try:
        ng = replay(out, gs)
    except Exception as e:
        errors.append({"glyph": name, "error": f"replay failed: {e}"})
        continue
    ng.recalcBounds(glyf)
    glyf[name] = ng

print(f"processed (band ink removed): {len(processed)}")
print(f"no band ink (untouched): {len(no_band_ink)}")
print(f"became empty: {len(became_empty)} -> {became_empty}")
print(f"errors: {len(errors)} -> {errors}")
if conic_seen:
    print("WARNING: conic segments:", conic_seen)

# ---------------------------------------------------------------- rename
nm = font["name"]
fam = "Bhangmeter Unlined"
for nid, val in [(1, fam), (2, "Regular"), (3, "Bhangmeter Unlined Regular v0.0-experimental"),
                 (4, "Bhangmeter Unlined Regular"), (6, "BhangmeterUnlined-Regular"),
                 (16, fam), (17, "Regular")]:
    nm.setName(val, nid, 3, 1, 0x409)
    nm.setName(val, nid, 1, 0, 0)
note = ("Version 0.0-experimental; Devanagari headline (shirorekha) deliberately "
        "removed glyph by glyph (band y 565-630); Latin untouched. Derived from "
        "Mukta by Girish Dalvi and Yashodeep Gholap, Ek Type, under SIL OFL 1.1.")
nm.setName(note, 5, 3, 1, 0x409)
nm.setName(note, 5, 1, 0, 0)
font["head"].fontRevision = 0.0

font.save(OUT)
print("saved", OUT)

with open(LOG, "w") as fh:
    json.dump({
        "source": SRC,
        "band_removed": [BAND_LO, BAND_HI],
        "band_measurement": "ink profiles: stems-only below 565, full-width 565-629, none >=630; top 630 = capHeight; xHeight 468",
        "targets_count": len(targets),
        "paths_drawn": len(paths),
        "processed_count": len(processed), "processed": processed,
        "no_band_ink_count": len(no_band_ink), "no_band_ink": sorted(no_band_ink),
        "became_empty_count": len(became_empty), "became_empty": became_empty,
        "errors": errors,
        "conic_segments_seen": sorted(conic_seen),
    }, fh, indent=1, ensure_ascii=False)
print("log written", LOG)
