#!/usr/bin/env python3
"""Damage audit for Bhangmeter N Unlined (mirrors the Mukta Unlined audit):
per-encoded-Devanagari-char ink metrics (stock vs unlined) + contact
sheets rendered stock-vs-unlined side by side (PIL+RAQM shaping)."""
import json, sys
sys.path.insert(0, "/home/hatch/workspace/bhangmeter-font/noto-variants")
import pathops
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from common import DEV_SRC, OUTD

STOCK = f"{OUTD}/BhangmeterNStock-Regular.ttf"
NEW = f"{OUTD}/BhangmeterNUnlined-Regular.ttf"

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
    if not ((0x0900 <= cp <= 0x097F) or (0xA8E0 <= cp <= 0xA8FF)
            or (0x1CD0 <= cp <= 0x1CFF)):
        continue
    name = cmap[cp]
    a0, y0 = glyph_area(fs, name)
    a1, y1 = glyph_area(fn, name)
    metrics[f"U+{cp:04X}"] = {
        "char": chr(cp), "glyph": name,
        "area_stock": round(a0), "area_new": round(a1),
        "loss_pct": round(100 * (a0 - a1) / a0, 1) if a0 else 0.0,
        "ymax_stock": y0, "ymax_new": y1}
json.dump(metrics, open(f"{OUTD}/unlined-audit-metrics.json", "w"),
          indent=1, ensure_ascii=False)
print(f"metrics for {len(metrics)} encoded Devanagari chars")
worst = sorted(metrics.items(), key=lambda kv: -kv[1]["loss_pct"])[:15]
for k, v in worst:
    print(k, v["char"], v["glyph"], f"loss {v['loss_pct']}%")

BG, INK, GREY = (243, 241, 238), (30, 30, 30), (110, 108, 104)

def sheet(rows, path, size=64, title=""):
    fS = ImageFont.truetype(STOCK, size)
    fN = ImageFont.truetype(NEW, size)
    lab = ImageFont.truetype(STOCK, 15)
    cell = int(max(max(fS.getlength(r), fN.getlength(r)) for r in rows)) + 36
    W = cell * 2 + 60
    H = 50 + len(rows) * (size + 26)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((20, 12), title, font=lab, fill=GREY, anchor="la")
    d.text((30, 34), "stock Noto", font=lab, fill=GREY, anchor="la")
    d.text((30 + cell, 34), "N Unlined", font=lab, fill=GREY, anchor="la")
    y = 60
    for r in rows:
        d.text((30, y + 40), r, font=fS, fill=INK, anchor="ls")
        d.text((30 + cell, y + 40), r, font=fN, fill=INK, anchor="ls")
        y += size + 26
    im.save(path)
    print("saved", path)

vowels = "अ आ इ ई उ ऊ ऋ ऌ ए ऐ ओ औ अं अः"
cons1 = "क ख ग घ ङ च छ ज झ ञ"
cons2 = "ट ठ ड ढ ण त थ द ध न"
cons3 = "प फ ब भ म य र ल व श"
cons4 = "ष स ह ळ क्ष ज्ञ त्र"
digits = "० १ २ ३ ४ ५ ६ ७ ८ ९"
import os
os.makedirs(f"{OUTD}/proofs", exist_ok=True)
sheet([vowels, cons1, cons2], f"{OUTD}/proofs/audit-sheet-1.png",
      title="AUDIT 1 — vowels + consonants (stock vs N Unlined)")
sheet([cons3, cons4, digits], f"{OUTD}/proofs/audit-sheet-2.png",
      title="AUDIT 2 — consonants, conjunct letters, digits")
matras = "का कि की कु कू कृ के कै को कौ कं कः"
words = "हिन्दी क्षत्रिय विद्यालय महाराष्ट्र स्वतंत्रता"
sheet([matras, words], f"{OUTD}/proofs/audit-sheet-3.png",
      title="AUDIT 3 — ka + matras; shaped words")
