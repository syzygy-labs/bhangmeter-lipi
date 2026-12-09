#!/usr/bin/env python3
"""Verify Bhangmeter Linked vs Bhangmeter Quarter:
- every glyph: coordinates identical, EXCEPT the 17 included Latin
  glyphs, which must equal Quarter's contours + exactly ONE extra
  contour = the logged connector rectangle;
- hmtx identical for all glyphs; name family = Bhangmeter Linked.
Also HarfBuzz shaping comparison (Quarter vs Linked) on the standard
strings + the pangram: sequences/advances/offsets must be identical.
"""
import json
import uharfbuzz as hb
from fontTools.ttLib import TTFont

BASE = "/home/hatch/workspace/bhangmeter-font"
Q = TTFont(f"{BASE}/quarter-v0/BhangmeterQuarter-Regular.ttf")
L = TTFont(f"{BASE}/linked-v0/BhangmeterLinked-Regular.ttf")
log = json.load(open(f"{BASE}/linked-v0/build-log.json"))
changed = {c["glyph"]: c for c in log["changed"]}

def contours(font, name):
    g = font["glyf"][name]
    if g.numberOfContours <= 0:
        return []
    coords, ends, flags = g.getCoordinates(font["glyf"])
    out, start = [], 0
    for e in ends:
        out.append(tuple((coords[i][0], coords[i][1], bool(flags[i] & 1))
                         for i in range(start, e + 1)))
        start = e + 1
    return out

problems, diffs = [], []
assert Q.getGlyphOrder() == L.getGlyphOrder()
for name in Q.getGlyphOrder():
    qc, lc = contours(Q, name), contours(L, name)
    if Q["hmtx"][name] != L["hmtx"][name]:
        problems.append(f"{name}: hmtx differs")
    if name in changed:
        if len(lc) != len(qc) + 1:
            problems.append(f"{name}: contour count {len(qc)} -> {len(lc)}, expected +1")
            continue
        extra = [c for c in lc if c not in qc]
        missing = [c for c in qc if c not in lc]
        if missing:
            problems.append(f"{name}: original contours altered ({len(missing)} changed)")
        if len(extra) != 1:
            problems.append(f"{name}: {len(extra)} extra contours, expected 1")
            continue
        c = changed[name]
        want = ((c["rect"][0], c["rect"][1], True), (c["rect"][0], c["rect"][3], True),
                (c["rect"][2], c["rect"][3], True), (c["rect"][2], c["rect"][1], True))
        if extra[0] != want:
            problems.append(f"{name}: connector contour {extra[0]} != logged rect {want}")
        diffs.append(name)
    else:
        if qc != lc:
            problems.append(f"{name}: coordinates differ but glyph not in changed list")

print(f"glyphs verified: {len(Q.getGlyphOrder())}; changed as logged: {len(diffs)}")
print("changed:", ", ".join(sorted(diffs)))
print("problems:", problems if problems else "NONE")
print("family:", L["name"].getDebugName(1), "| version note ok:",
      "Bhangmeter Linked" in (L["name"].getDebugName(5) or ""))

STRINGS = ["क्ष", "त्र", "ज्ञ", "हिन्दी", "क्षत्रिय त्रिशूल", "क्त", "द्य", "र्क", "ष्ट्र",
           "हिन्दी हमारी भाषा है",
           "कल shaam ko hum Dilli ja rahe hain",
           "मेरा phone घर पर रह गया, battery भी dead है",
           "कर्म धर्म अर्थ", "विद्यालय", "स्वतंत्रता", "प्रज्ञा", "द्वारका", "महाराष्ट्र",
           "the quick brown fox jumps over the lazy dog"]

def shape(path, text):
    face = hb.Face(open(path, "rb").read())
    font = hb.Font(face)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf)
    return [(i.codepoint, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

rows, ndiff = [], 0
for s in STRINGS:
    a = shape(f"{BASE}/quarter-v0/BhangmeterQuarter-Regular.ttf", s)
    b = shape(f"{BASE}/linked-v0/BhangmeterLinked-Regular.ttf", s)
    ndiff += (a != b)
    rows.append({"string": s, "glyphs": len(a), "identical": a == b})
print(f"shaping: {len(STRINGS) - ndiff}/{len(STRINGS)} identical")
json.dump({"problems": problems, "changed": sorted(diffs),
           "shaping": {"strings": rows, "diffs": ndiff}},
          open(f"{BASE}/linked-v0/verify-report.json", "w"), indent=1, ensure_ascii=False)
assert not problems and ndiff == 0
print("VERIFY PASS")
