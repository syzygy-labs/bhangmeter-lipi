#!/usr/bin/env python3
"""Audit for Bhangmeter Unlined v0.0-experimental.

1. HarfBuzz shaping comparison stock Mukta vs Unlined over a battery of
   strings (conjuncts, matras, sentences) — glyph-name sequences compared.
2. Per-glyph metrics for every encoded Devanagari character: ink area
   before/after (pathops), yMax before/after -> audit-metrics.json.
3. Contact sheets (RAQM-shaped PIL renders): stock vs unlined side by
   side for base letters, digits, ka+matra combos, conjunct words.
"""
import json
import pathops
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

BASE = "/home/hatch/workspace/bhangmeter-font"
STOCK = f"{BASE}/mukta-proof/Mukta-Regular.ttf"
NEW = f"{BASE}/mukta-bare-v0/BhangmeterUnlined-Regular.ttf"
OUTD = f"{BASE}/mukta-bare-v0"

# ---------------------------------------------------------------- shaping
def shape(path, text):
    data = open(path, "rb").read()
    face = hb.Face(data)
    font = hb.Font(face)
    font.scale = (1000, 1000)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [font.get_glyph_name(i.codepoint) for i in buf.glyph_infos]

STRINGS = ["क्ष", "त्र", "ज्ञ", "हिन्दी", "क्षत्रिय त्रिशूल", "क्त", "द्य", "र्क", "ष्ट्र",
           "हिन्दी हमारी भाषा है", "मेरा phone घर पर रह गया", "कल shaam ko hum Dilli ja rahe hain",
           "कर्म धर्म अर्थ", "विद्यालय", "स्वतंत्रता", "प्रज्ञा", "द्वारका", "महाराष्ट्र"]
shape_diffs = []
for s in STRINGS:
    a, b = shape(STOCK, s), shape(NEW, s)
    if a != b:
        shape_diffs.append({"text": s, "stock": a, "new": b})
print(f"shaping: {len(STRINGS)} strings, {len(shape_diffs)} differ")

# ---------------------------------------------------------------- metrics
def glyph_area(f, name):
    gs = f.getGlyphSet()
    p = pathops.Path()
    try:
        gs[name].draw(pathops.PathPen(p, gs))
    except Exception:
        return 0.0, None
    return p.area, (p.bounds[3] if p.bounds else None)

fs, fn = TTFont(STOCK), TTFont(NEW)
cmap = fs.getBestCmap()
metrics = {}
for cp in sorted(cmap):
    if not ((0x0900 <= cp <= 0x097F) or (0xA8E0 <= cp <= 0xA8FF)):
        continue
    name = cmap[cp]
    a0, y0 = glyph_area(fs, name)
    a1, y1 = glyph_area(fn, name)
    metrics[f"U+{cp:04X}"] = {
        "char": chr(cp), "glyph": name,
        "area_stock": round(a0), "area_new": round(a1),
        "loss_pct": round(100 * (a0 - a1) / a0, 1) if a0 else 0.0,
        "ymax_stock": y0, "ymax_new": y1,
    }
with open(f"{OUTD}/audit-metrics.json", "w") as fh:
    json.dump({"shaping_diffs": shape_diffs, "glyphs": metrics}, fh, indent=1, ensure_ascii=False)
print(f"metrics for {len(metrics)} encoded Devanagari chars")

# ---------------------------------------------------------------- sheets
BG, INK, GREY = (243, 241, 238), (30, 30, 30), (110, 108, 104)

def sheet(rows, path, cell=110, size=64, title=""):
    """rows: list of strings; each rendered stock (left) vs unlined (right)."""
    fS = ImageFont.truetype(STOCK, size)
    fN = ImageFont.truetype(NEW, size)
    lab = ImageFont.truetype(STOCK, 15)
    W = cell * 2 + 60
    H = 50 + len(rows) * (cell // 2 + 26)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((20, 12), title, font=lab, fill=GREY, anchor="la")
    d.text((30, 34), "stock Mukta", font=lab, fill=GREY, anchor="la")
    d.text((30 + cell, 34), "Unlined", font=lab, fill=GREY, anchor="la")
    y = 60
    for r in rows:
        d.text((30, y + 40), r, font=fS, fill=INK, anchor="ls")
        d.text((30 + cell, y + 40), r, font=fN, fill=INK, anchor="ls")
        y += cell // 2 + 26
    im.save(path)
    print("saved", path)

vowels = "अ आ इ ई उ ऊ ऋ ऌ ए ऐ ओ औ अं अः"
cons1 = "क ख ग घ ङ च छ ज झ ञ"
cons2 = "ट ठ ड ढ ण त थ द ध न"
cons3 = "प फ ब भ म य र ल व श"
cons4 = "ष स ह ळ क्ष ज्ञ त्र"
digits = "० १ २ ३ ४ ५ ६ ७ ८ ९"
sheet([vowels, cons1, cons2], f"{OUTD}/proofs/audit-sheet-1.png", title="AUDIT 1 — vowels + consonants (stock vs Unlined)")
sheet([cons3, cons4, digits], f"{OUTD}/proofs/audit-sheet-2.png", title="AUDIT 2 — consonants, conjunct letters, digits")
matras = "का कि की कु कू कृ के कै को कौ कं कः"
words = "हिन्दी क्षत्रिय विद्यालय महाराष्ट्र स्वतंत्रता"
sheet([matras, words], f"{OUTD}/proofs/audit-sheet-3.png", title="AUDIT 3 — ka + matras; shaped words")

with open(f"{OUTD}/shaping-report.json", "w") as fh:
    json.dump({"strings_tested": len(STRINGS), "diffs": shape_diffs}, fh, indent=1, ensure_ascii=False)
