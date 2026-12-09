#!/usr/bin/env python3
"""Regenerate the Mukta Quarter + Linked embedded subsets from the new
live (on-the-line i) fonts, using the demo's established recipe:
U+0020-007E, U+00A0-00FF, Devanagari block U+0900-097F, U+A8FB,
punctuation U+2013/2014/2018/2019/201C/201D/2026, U+20B9.
Contour-verifies the subset 'i' (and probe glyph क U+0915) against
the full font for each subset."""
import sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

BASE = "/home/hatch/workspace/bhangmeter-font"
PUNCT = [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x20B9]
UNICODES = (list(range(0x20, 0x7F)) + list(range(0xA0, 0x100))
            + list(range(0x0900, 0x0980)) + [0xA8FB] + PUNCT)

def outline(f, cp):
    gname = f.getBestCmap()[cp]
    gs = f.getGlyphSet()
    pen = DecomposingRecordingPen(gs)
    gs[gname].draw(pen)
    return [(op, tuple(tuple(round(v, 3) if isinstance(v, float) else v
                             for v in pt) if isinstance(pt, tuple) else pt
                       for pt in args)) for op, args in pen.value]

ok = True
for src_rel, dst_name in [
        ("quarter-v0/BhangmeterQuarter-Regular.woff2", "bhangmeter-quarter-subset.woff2"),
        ("linked-v0/BhangmeterLinked-Regular.woff2", "bhangmeter-linked-subset.woff2")]:
    src = f"{BASE}/{src_rel}"
    dst = f"{BASE}/studio-demo/fonts/{dst_name}"
    opts = subset.Options(flavor="woff2")
    font = subset.load_font(src, opts)
    ss = subset.Subsetter(opts)
    ss.populate(unicodes=UNICODES)
    ss.subset(font)
    subset.save_font(font, dst, opts)
    sub, full = TTFont(dst), TTFont(src)
    checks = {cp: outline(sub, cp) == outline(full, cp) for cp in (0x69, 0x6A, 0x0915)}
    same_cps = set(sub.getBestCmap()) == set(TTFont(dst).getBestCmap())
    print(f"{dst_name}: glyphs={sub['maxp'].numGlyphs} cps={len(sub.getBestCmap())} "
          f"i/j/क outline-identical={checks}")
    ok &= all(checks.values())
print("OVERALL:", "PASSED" if ok else "FAILED")
sys.exit(0 if ok else 1)
