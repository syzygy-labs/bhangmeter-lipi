#!/usr/bin/env python3
"""Bhangmeter Baseline v0.1 — mechanical bar addition.
Takes Noto Sans Regular (instantiated static, refs/) and adds ONE rectangular
headline-bar contour (x=0..advance, y=551..622, the measured Noto Sans
Devanagari headline band; both fonts UPM 1000 so scale factor = 1.0)
to every glyph in A-Z a-z 0-9. Nothing else is touched."""
import string
from fontTools.ttLib import TTFont

SRC = "/home/hatch/workspace/bhangmeter-font/baseline-v0/refs/NotoSans-Regular.ttf"
OUT = "/home/hatch/workspace/bhangmeter-font/baseline-v0/BhangmeterBaseline-Regular.ttf"
BAND_BOT, BAND_TOP = 551, 622  # measured from NotoSansDevanagari-Regular.ttf, UPM 1000

f = TTFont(SRC)
glyf = f["glyf"]
cmap = f.getBestCmap()
targets = list(string.ascii_uppercase + string.ascii_lowercase + string.digits)

# match winding of existing outer contours (standard shoelace on 'n' contour 0)
g = glyf[cmap[ord("n")]]
coords, ends, flags = g.getCoordinates(glyf)
pts = list(coords)[: ends[0] + 1]
area = sum(pts[i][0]*pts[(i+1) % len(pts)][1] - pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts)))
print("existing outer contour signed area:", area, "(positive=CCW)")

changed = []
from fontTools.pens.ttGlyphPen import TTGlyphPen
glyphSet = f.getGlyphSet()
for ch in targets:
    name = cmap[ord(ch)]
    glyph = glyf[name]
    assert not glyph.isComposite(), name
    adv = f["hmtx"][name][0]
    pen = TTGlyphPen(glyphSet)
    glyph.draw(pen, glyf)
    # rectangle, clockwise in y-up (matches existing outer-contour winding, area<0 above)
    pen.moveTo((0, BAND_BOT))
    pen.lineTo((0, BAND_TOP))
    pen.lineTo((adv, BAND_TOP))
    pen.lineTo((adv, BAND_BOT))
    pen.closePath()
    newGlyph = pen.glyph()
    newGlyph.recalcBounds(glyf)
    glyf[name] = newGlyph
    changed.append((ch, name, adv))
print("glyphs changed:", len(changed))

# Rename: name IDs 1,2,3,4,6,16,17 ; keep copyright (0) from Noto, append derivation note
name = f["name"]
note = "Bhangmeter Baseline 0.1: derived from Noto Sans under the SIL Open Font License 1.1. A headline bar at the Noto Sans Devanagari headline band (551-622, UPM 1000) was mechanically added to A-Z a-z 0-9. Experimental baseline, not a finished font."
for nid, val in [(1, "Bhangmeter Baseline"), (2, "Regular"), (3, "0.1;Bhangmeter Baseline Regular"),
                 (4, "Bhangmeter Baseline Regular"), (6, "BhangmeterBaseline-Regular"),
                 (16, "Bhangmeter Baseline"), (17, "Regular")]:
    name.setName(val, nid, 3, 1, 0x409)
    name.setName(val, nid, 1, 0, 0)
name.setName("Version 0.1", 5, 3, 1, 0x409)
name.setName("Version 0.1", 5, 1, 0, 0)
old_copy = name.getDebugName(0) or ""
name.setName(old_copy + " | " + note, 0, 3, 1, 0x409)
name.setName(old_copy + " | " + note, 0, 1, 0, 0)
name.setName(note, 10, 3, 1, 0x409)  # description carries the derivation note
name.setName(note, 10, 1, 0, 0)
f.save(OUT)
print("saved", OUT)
