#!/usr/bin/env python3
"""Unlined damage audit: per-encoded-char ink metrics (Stock vs Unlined,
drawn paths so composites count) + stock-vs-unlined contact sheets for
grading by eye. Mirrors noto-variants/audit_unlined.py.
Run with ~/workspace/tools/font-venv/bin/python."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))
P = CFG["prefix"]
import pathops
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

STOCK = f"{HERE}/Bhangmeter{P}Stock-Regular.ttf"
NEW = f"{HERE}/Bhangmeter{P}Unlined-Regular.ttf"
LAB = "/home/hatch/workspace/bhangmeter-font/baseline-v0/refs/NotoSans-Regular.ttf"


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
lo, hi = CFG["script_block"]
metrics = {}
for cp in sorted(cmap):
    if not (lo <= cp <= hi):
        continue
    name = cmap[cp]
    a0, y0 = glyph_area(fs, name)
    a1, y1 = glyph_area(fn, name)
    metrics[f"U+{cp:04X}"] = {
        "char": chr(cp), "glyph": name,
        "area_stock": round(a0), "area_new": round(a1),
        "loss_pct": round(100 * (a0 - a1) / a0, 1) if a0 else 0.0,
        "ymax_stock": y0, "ymax_new": y1}
json.dump(metrics, open(f"{HERE}/unlined-audit-metrics.json", "w"),
          indent=1, ensure_ascii=False)
print(f"metrics for {len(metrics)} encoded {CFG['script_name']} chars")
worst = sorted(metrics.items(), key=lambda kv: -kv[1]["loss_pct"])[:15]
for k, v in worst:
    print(k, v["char"], v["glyph"], f"loss {v['loss_pct']}%")

BG, INK, GREY = (243, 241, 238), (30, 30, 30), (110, 108, 104)
os.makedirs(f"{HERE}/proofs", exist_ok=True)


def sheet(rows, path, title):
    size = 64
    fS = ImageFont.truetype(STOCK, size)
    fN = ImageFont.truetype(NEW, size)
    lab = ImageFont.truetype(LAB, 15)
    cell = int(max(max(fS.getlength(r), fN.getlength(r)) for r in rows)) + 36
    W = cell * 2 + 60
    H = 50 + len(rows) * (size + 30)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((20, 12), title, font=lab, fill=GREY, anchor="la")
    d.text((30, 34), f"stock {CFG['script_name']}", font=lab, fill=GREY,
           anchor="la")
    d.text((30 + cell, 34), f"{CFG['prefix']} Unlined", font=lab, fill=GREY,
           anchor="la")
    y = 66
    for r in rows:
        d.text((30, y + 44), r, font=fS, fill=INK, anchor="ls")
        d.text((30 + cell, y + 44), r, font=fN, fill=INK, anchor="ls")
        y += size + 30
    im.save(path)
    print("saved", path)


for i, rows in enumerate(CFG["audit_rows"], 1):
    sheet(rows, f"{HERE}/proofs/audit-sheet-{i}.png",
          title=f"AUDIT {i} — {CFG['script_name']} (stock vs {CFG['prefix']} Unlined)")
