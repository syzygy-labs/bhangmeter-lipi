#!/usr/bin/env python3
"""Generate B/G embedded subsets for the studio demo, following the demo's
existing subset recipe (as measured from the current Mukta/Noto subsets):
  U+0020-007E (basic Latin), U+00A0-00FF (Latin-1), the full script block,
  punctuation U+2013/2014/2018/2019/201C/201D/2026, U+20B9.
fontTools subset defaults otherwise (same layout-feature retention as the
existing subsets). Verifies: (a) every sample-text codepoint is covered,
(b) one headline glyph's decomposed outline in each subset is identical
to the same glyph in the full font.
"""
import json, sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

BASE = "/home/hatch/workspace/bhangmeter-font"
OUT = f"{BASE}/studio-demo/fonts"
PUNCT = [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x20B9]

JOBS = [
    # (variants dir, prefix, script block range, headline probe codepoint)
    ("bengali-variants", "B", range(0x0980, 0x0A00), 0x0995),   # ক
    ("gurmukhi-variants", "G", range(0x0A00, 0x0A80), 0x0A15),  # ਕ
]
STATES = ["Stock", "Unlined", "Quarter", "Linked"]

ok = True
report = {}
for vdir, prefix, block, probe in JOBS:
    cfg = json.load(open(f"{BASE}/{vdir}/config.json"))
    samples = cfg["samples"]
    need = sorted({ord(c) for s in samples for c in s if not c.isspace()})
    for state in STATES:
        src = f"{BASE}/{vdir}/Bhangmeter{prefix}{state}-Regular.woff2"
        dst = f"{OUT}/bhangmeter-{prefix.lower()}{state.lower()}-subset.woff2"
        unicodes = list(range(0x20, 0x7F)) + list(range(0xA0, 0x100)) \
            + list(block) + PUNCT
        opts = subset.Options(flavor="woff2")
        font = subset.load_font(src, opts)
        ss = subset.Subsetter(opts)
        ss.populate(unicodes=unicodes)
        ss.subset(font)
        subset.save_font(font, dst, opts)

        sub = TTFont(dst)
        full = TTFont(src)
        cmap = sub.getBestCmap()
        missing = [hex(c) for c in need if c not in cmap]
        # contour check: decomposed outline of the probe glyph, subset vs full
        def outline(f, cp):
            gname = f.getBestCmap()[cp]
            gs = f.getGlyphSet()
            pen = DecomposingRecordingPen(gs)
            gs[gname].draw(pen)
            return [(op, tuple(tuple(round(v, 3) if isinstance(v, float) else v
                                     for v in pt) if isinstance(pt, tuple) else pt
                               for pt in args)) for op, args in pen.value]
        same = outline(sub, probe) == outline(full, probe)
        fam = sub["name"].getDebugName(1)
        print(f"{dst.split('/')[-1]}: family={fam!r} glyphs={sub['maxp'].numGlyphs} "
              f"cps={len(cmap)} sample-missing={missing or 'none'} "
              f"probe U+{probe:04X} outline-identical={same}")
        ok &= not missing and same
        report[dst] = {"family": fam, "missing": missing, "probe_ok": same}

print("OVERALL:", "PASSED" if ok else "FAILED")
sys.exit(0 if ok else 1)
