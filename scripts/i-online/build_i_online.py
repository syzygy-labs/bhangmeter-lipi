#!/usr/bin/env python3
"""On-the-line i/j dots + bare digits (Y. A., 2026-12-09 16:07-16:08 EST).

Live fonts (deployed):
  * Noto N Quarter / N Linked: i/j dots translated so each dot is
    vertically centred on the band (551-569, centre 560): stock dot
    contour, pure translation, 414-526 -> 504-616 (dy +90). Stems
    raised from the dropped-dot build's 372 to 455, leaving a 49-unit
    stem->dot gap. N Linked: the i/j connector contour is REMOVED --
    the dot on the line is the connection now.
  * Mukta Quarter / Linked: DIGITS ONLY in the live files (their
    dropped-dot i was judged legible and stays live).
  * All four live fonts: the added bar contour is removed from the
    Latin digits 0-9, restoring the exact stock digit outlines.
    Devanagari digits U+0966-096F are audited against stock first:
    they must already be exact stock outlines (the Quarter thinning
    never touched them); the script asserts this rather than assuming.

Proof-only variants (i-online-proof/, NOT deployed):
  * Mukta Quarter / Linked with the on-the-line dot: dot 425-534 ->
    519-628 (dy +94; band 566-582, centre 574; dot centre 573.5, half a
    unit low because the 109-tall dot cannot centre exactly on integer
    coordinates), stem restored to the STOCK top 470, giving the same
    49-unit stem->dot gap (519 - 470). Linked proof: i/j connector
    removed. Their digits are bare, inherited from the live build.
"""
import copy, json, os
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

B = "/home/hatch/workspace/bhangmeter-font"
BEFORE = "/tmp/i-online-before"
OUT = f"{B}/i-online-proof"
os.makedirs(OUT, exist_ok=True)

MUKTA_STOCK = f"{B}/mukta-proof/Mukta-Regular.ttf"
NOTO_STOCK = f"{B}/noto-variants/BhangmeterNStock-Regular.ttf"

FONTS = [
    dict(key="mukta-quarter", base="mukta", linked=False,
         live=f"{B}/quarter-v0/BhangmeterQuarter-Regular.ttf",
         stock=MUKTA_STOCK, band=(566, 582)),
    dict(key="mukta-linked", base="mukta", linked=True,
         live=f"{B}/linked-v0/BhangmeterLinked-Regular.ttf",
         stock=MUKTA_STOCK, band=(566, 582)),
    dict(key="noto-quarter", base="noto", linked=False,
         live=f"{B}/noto-variants/BhangmeterNQuarter-Regular.ttf",
         stock=NOTO_STOCK, band=(551, 569)),
    dict(key="noto-linked", base="noto", linked=True,
         live=f"{B}/noto-variants/BhangmeterNLinked-Regular.ttf",
         stock=NOTO_STOCK, band=(551, 569)),
]
# on-the-line i/j targets per base
IJ = {
    "noto":  dict(stem_top=455, dot_dy=+90),   # dot 414-526 -> 504-616
    "mukta": dict(stem_top=470, dot_dy=+94),   # dot 425-534 -> 519-628 (proof only)
}


def contours_of(font, name):
    glyf = font["glyf"]
    g = glyf[name]
    if g.numberOfContours <= 0:
        return [], g
    coords, ends, flags = g.getCoordinates(glyf)
    out, start = [], 0
    for e in ends:
        out.append([(coords[i][0], coords[i][1], bool(flags[i] & 1))
                    for i in range(start, e + 1)])
        start = e + 1
    return out, g


def set_contours(font, name, cons):
    glyf = font["glyf"]
    g = glyf[name]
    coords, ends, flags = [], [], []
    for con in cons:
        for x, y, on in con:
            coords.append((x, y))
            flags.append(1 if on else 0)
        ends.append(len(coords) - 1)
    g.coordinates = GlyphCoordinates(coords)
    g.endPtsOfContours = ends
    g.flags = flags
    g.numberOfContours = len(cons)
    g.recalcBounds(glyf)


def glyph_sig(font, name):
    g = font["glyf"][name]
    if g.isComposite():
        return ("comp", tuple((c.glyphName, c.x, c.y, c.flags) for c in g.components),
                font["hmtx"][name])
    cons, _ = contours_of(font, name)
    return ("simple", tuple(tuple(c) for c in cons), font["hmtx"][name])


def is_bar(con, adv, band):
    if len(con) != 4 or not all(p[2] for p in con):
        return False
    xs = sorted(p[0] for p in con); ys = sorted(p[1] for p in con)
    return xs == [0, 0, adv, adv] and ys == [band[0], band[0], band[1], band[1]]


def is_rect(con):
    return len(con) == 4 and all(p[2] for p in con)


def remove_digit_bars(font, spec, stock):
    """Remove the added bar from Latin 0-9; verify exact stock result.
    Returns per-digit records."""
    cmap = font.getBestCmap()
    glyf = font["glyf"]
    recs = {}
    for cp in range(0x30, 0x3A):
        name = cmap[cp]
        adv = font["hmtx"][name][0]
        cons, _ = contours_of(font, name)
        bars = [c for c in cons if is_bar(c, adv, spec["band"])]
        assert len(bars) == 1, (spec["key"], chr(cp), "bar count", len(bars))
        new = [c for c in cons if c not in bars]
        set_contours(font, name, new)
        ok = glyph_sig(font, name) == glyph_sig(stock, name)
        assert ok, (spec["key"], chr(cp), "digit outline != stock after bar removal")
        recs[chr(cp)] = {"glyph": name, "bar_removed": True, "matches_stock_outline": True}
    return recs


def audit_devanagari_digits(font, spec, stock):
    cmap = font.getBestCmap()
    recs = {}
    for cp in range(0x966, 0x970):
        name = cmap[cp]
        same = glyph_sig(font, name) == glyph_sig(stock, name)
        recs[chr(cp)] = {"glyph": name, "exact_stock_outline": same}
        assert same, (spec["key"], hex(cp), name, "Devanagari digit differs from stock!")
    return recs


def ij_geometry(font, name, band):
    cmap = font.getBestCmap()
    adv = font["hmtx"][name][0]
    cons, _ = contours_of(font, name)
    bar = [c for c in cons if is_bar(c, adv, band)]
    rest = [c for c in cons if c not in bar]
    # the dot is the many-point curved contour riding above y=300 (the
    # dropped dot before the edit, the on-the-line dot after it)
    dot = [c for c in rest if len(c) > 4 and min(p[1] for p in c) > 300]
    # a connector is a 4-point rectangle reaching the band's top edge
    conn = [c for c in rest if c not in dot and is_rect(c) and max(p[1] for p in c) == band[1]]
    stem = [c for c in rest if c not in dot and c not in conn]
    assert len(bar) == 1 and len(dot) == 1 and len(stem) == 1, (name, len(bar), len(dot), len(stem))
    d = dot[0]; s = stem[0]
    return {
        "contours": len(cons),
        "stem_top": max(p[1] for p in s),
        "dot": [min(p[1] for p in d), max(p[1] for p in d)],
        "dot_x": [min(p[0] for p in d), max(p[0] for p in d)],
        "gap_stem_to_dot": min(p[1] for p in d) - max(p[1] for p in s),
        "connector": ([min(p[0] for p in conn[0]), min(p[1] for p in conn[0]),
                       max(p[0] for p in conn[0]), max(p[1] for p in conn[0])]
                      if conn else None),
        "bar": "present",
    }


def apply_ij_online(font, spec, remove_connector):
    """Move i/j dots onto the line per IJ[base]; optionally drop the
    connector contour. Returns before/after geometry records."""
    cmap = font.getBestCmap()
    band = spec["band"]
    tgt = IJ[spec["base"]]
    out = {}
    for ch in "ij":
        name = cmap[ord(ch)]
        adv = font["hmtx"][name][0]
        before = ij_geometry(font, name, band)
        cons, _ = contours_of(font, name)
        new = []
        for con in cons:
            if is_bar(con, adv, band):
                new.append(con)
                continue
            ys = [p[1] for p in con]
            if remove_connector and is_rect(con) and max(ys) == band[1] and min(ys) >= before["dot"][1]:
                continue  # the connector drop: gone
            if min(ys) == before["dot"][0] and max(ys) == before["dot"][1] and min(ys) > 300:
                new.append([(x, y + tgt["dot_dy"], on) for x, y, on in con])
                continue
            # stem/body: move only its top-edge points
            top = max(ys)
            new.append([(x, tgt["stem_top"] if y == top else y, on) for x, y, on in con])
        set_contours(font, name, new)
        after = ij_geometry(font, name, band)
        assert after["dot"][0] - after["stem_top"] == after["gap_stem_to_dot"]
        out[ch] = {"glyph": name, "before": before, "after": after}
    return out


def save_both(font, ttf_path):
    font.flavor = None
    font.save(ttf_path)
    font.flavor = "woff2"
    font.save(ttf_path.rsplit(".ttf", 1)[0] + ".woff2")
    font.flavor = None


log = {"directive": "Y. A. 2026-12-09 16:07-16:08 EST: i/j dot ON the topline (Noto live, Mukta proof-only); digits bare in all four live fonts + Mukta proofs",
       "fonts": {}}

built = {}  # key -> (font object after live edits, spec)
for spec in FONTS:
    src = os.path.join(BEFORE, os.path.basename(spec["live"]))
    font = TTFont(src)
    stock = TTFont(spec["stock"])
    entry = {"file": spec["live"], "band": spec["band"]}
    # 1. audit Devanagari digits BEFORE any edit (they must be stock already)
    entry["devanagari_digit_audit"] = audit_devanagari_digits(font, spec, stock)
    # 2. Latin digits: bar removal -> exact stock
    entry["latin_digits"] = remove_digit_bars(font, spec, stock)
    # 3. i/j: Noto live gets the on-the-line dot; Mukta live keeps dropped dot
    if spec["base"] == "noto":
        entry["ij"] = apply_ij_online(font, spec, remove_connector=spec["linked"])
    else:
        cmap = font.getBestCmap()
        entry["ij"] = {ch: {"glyph": cmap[ord(ch)],
                            "live_geometry_unchanged": ij_geometry(font, cmap[ord(ch)], spec["band"])}
                       for ch in "ij"}
    save_both(font, spec["live"])
    built[spec["key"]] = (font, spec)
    log["fonts"][spec["key"]] = entry
    print(spec["key"], "live built")

# ---- Mukta proof variants: from the digit-edited live fonts + on-line i/j
proofs = {}
for key, outname in [("mukta-quarter", "BhangmeterQuarter-OnTheLine.ttf"),
                     ("mukta-linked", "BhangmeterLinked-OnTheLine.ttf")]:
    font, spec = built[key]
    pfont = copy.deepcopy(font)
    rec = apply_ij_online(pfont, spec, remove_connector=spec["linked"])
    path = os.path.join(OUT, outname)
    save_both(pfont, path)
    proofs[key] = {"file": path, "ij": rec}
    print(key, "proof built ->", outname)
log["mukta_proofs"] = proofs

json.dump(log, open(f"{OUT}/build-log.json", "w"), indent=1, ensure_ascii=False)
print("build-log.json written")
