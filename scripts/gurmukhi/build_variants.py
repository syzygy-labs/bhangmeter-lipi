#!/usr/bin/env python3
"""Generic Bhangmeter topline-variant pipeline (Stock / Unlined / Quarter /
Linked), driven by config.json in the same folder. Mirrors the Devanagari
methods of ~/workspace/bhangmeter-font/noto-variants (Noto line) and
quarter-v0/linked-v0 + mukta-bare-v0 (Mukta line):
  Stock   : script font untouched + Latin merged glyph-by-glyph (outlines
            + hmtx copied over the same glyph names; NOT fontTools Merger).
  Unlined : exact headline band removed per glyph via skia-pathops
            difference, FIXED qCurveTo replay (all points passed).
  Quarter : headline thinned to quarter thickness FROM THE TOP (bottom
            edge fixed), per-contour point move; Latin letters (not
            digits) get one bar contour at the new band; script digits
            exempt from thinning; i/j treatment per config.
  Linked  : Quarter + one connector per Latin letter whose body stays
            below the band, rightmost point on ties (tol 0.75).
Run with the font venv python: ~/workspace/tools/font-venv/bin/python
"""
import copy, json, os, string, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))
BAND_LO, BAND_HI = CFG["band"]
THICK = CFG["quarter_thickness"]
NEW_TOP = BAND_LO + THICK
assert BAND_HI - NEW_TOP == (BAND_HI - BAND_LO) - THICK

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.pens.ttGlyphPen import TTGlyphPen

LATIN_CHARS = (string.ascii_uppercase + string.ascii_lowercase + string.digits
               + ".,;:!?'’" + "-")
LETTERS = string.ascii_uppercase + string.ascii_lowercase


def rename(font, state, note):
    family = f"Bhangmeter {CFG['prefix']} {state}"
    ps = f"Bhangmeter{CFG['prefix']}{state}-Regular"
    nm = font["name"]
    for nid, val in [(1, family), (2, "Regular"),
                     (3, f"0.0-experimental;{family} Regular"),
                     (4, f"{family} Regular"), (6, ps),
                     (16, family), (17, "Regular")]:
        nm.setName(val, nid, 3, 1, 0x409)
        nm.setName(val, nid, 1, 0, 0)
    nm.setName("Version 0.0-experimental", 5, 3, 1, 0x409)
    nm.setName("Version 0.0-experimental", 5, 1, 0, 0)
    old_copy = nm.getDebugName(0) or ""
    if "Bhangmeter" not in old_copy:
        nm.setName(old_copy + " | " + note, 0, 3, 1, 0x409)
        nm.setName(old_copy + " | " + note, 0, 1, 0, 0)
    nm.setName(note, 10, 3, 1, 0x409)
    nm.setName(note, 10, 1, 0, 0)
    font["head"].fontRevision = 0.0
    return f"{HERE}/Bhangmeter{CFG['prefix']}{state}-Regular.ttf"


def save_both(font, path_ttf):
    font.save(path_ttf)
    font.flavor = "woff2"
    font.save(path_ttf.replace(".ttf", ".woff2"))
    font.flavor = None
    print("saved", os.path.basename(path_ttf))


def log(name, data):
    json.dump(data, open(os.path.join(HERE, name), "w"), indent=1,
              ensure_ascii=False)


# ------------------------------------------------------------------ STOCK
def build_stock():
    dev = TTFont(CFG["script_src"])
    lat = TTFont(CFG["latin_src"])
    cmap = dev.getBestCmap()
    merged, skipped = [], []
    for ch in LATIN_CHARS:
        cp = ord(ch)
        if cp not in cmap or cp not in lat.getBestCmap():
            skipped.append(ch)
            continue
        n = cmap[cp]
        lg = lat["glyf"][lat.getBestCmap()[cp]]
        assert not lg.isComposite() and not dev["glyf"][n].isComposite(), n
        dev["glyf"][n] = copy.deepcopy(lg)
        dev["hmtx"][n] = lat["hmtx"][lat.getBestCmap()[cp]]
        merged.append(n)
    print(f"stock: latin merged {len(merged)}, skipped {skipped}")
    out = rename(dev, "Stock", CFG["notes"]["stock"])
    save_both(dev, out)
    log("build-log-stock.json", {"latin_merged": merged, "skipped": skipped,
                                 "script_src": CFG["script_src"],
                                 "latin_src": CFG["latin_src"]})
    return out


# ---------------------------------------------------------------- UNLINED
def build_unlined(stock_path):
    import pathops
    from fontTools.pens.ttGlyphPen import TTGlyphPen as TGP
    font = TTFont(stock_path)
    glyf = font["glyf"]
    gs = font.getGlyphSet()
    order = font.getGlyphOrder()
    latin_names = set(json.load(open(f"{HERE}/build-log-stock.json"))
                      ["latin_merged"])
    targets = [n for n in order if n not in latin_names and n != ".notdef"
               and not glyf[n].isComposite()
               and glyf[n].numberOfContours > 0]
    composites = [n for n in order if glyf[n].isComposite()]
    print(f"unlined: targets {len(targets)}, composites inherit "
          f"({len(composites)})")
    paths = {}
    for name in targets:
        p = pathops.Path()
        try:
            gs[name].draw(pathops.PathPen(p, gs))
        except Exception as e:
            print("DRAW FAIL", name, e)
            continue
        paths[name] = p

    conic_seen = set()

    def replay(out_path):
        tp = TGP(gs)
        for verb, pts in out_path.segments:
            if verb == "moveTo":
                tp.moveTo(pts[0])
            elif verb == "lineTo":
                tp.lineTo(pts[0])
            elif verb in ("qCurveTo", "conicTo"):
                if verb == "conicTo":
                    conic_seen.add(verb)
                tp.qCurveTo(*pts)
            elif verb == "cubicTo":
                tp.curveTo(*pts)
            elif verb == "closePath":
                tp.closePath()
            else:
                raise ValueError(verb)
        return tp.glyph()

    processed, became_empty, no_band_ink, errors = [], [], [], []
    for name, p in paths.items():
        x0, y0, x1, y1 = p.bounds
        if y1 <= BAND_LO:
            no_band_ink.append(name)
            continue
        rect = pathops.Path()
        rx0, rx1 = x0 - 100, x1 + 100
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
    print(f"unlined: processed {len(processed)} became_empty "
          f"{became_empty} no_band_ink {len(no_band_ink)} errors {errors}")
    out = rename(font, "Unlined", CFG["notes"]["unlined"])
    save_both(font, out)
    log("build-log-unlined.json",
        {"band_removed": [BAND_LO, BAND_HI], "targets_count": len(targets),
         "processed": processed, "became_empty": became_empty,
         "no_band_ink_count": len(no_band_ink), "errors": errors,
         "conic_segments": sorted(conic_seen)})
    return out


# ---------------------------------------------------------------- QUARTER
def contour_ranges(ends):
    out, s = [], 0
    for e in ends:
        out.append((s, e))
        s = e + 1
    return out


def build_quarter(stock_path):
    font = TTFont(stock_path)
    glyf = font["glyf"]
    cmap = font.getBestCmap()
    latin_names = set(json.load(open(f"{HERE}/build-log-stock.json"))
                      ["latin_merged"])
    digit_names = {cmap[cp] for cp in CFG["script_digit_cps"] if cp in cmap}

    changed, skipped_top_only, points_moved = [], [], 0
    for name in font.getGlyphOrder():
        if name in latin_names or name in digit_names or name == ".notdef":
            continue
        g = glyf[name]
        if g.isComposite() or g.numberOfContours <= 0:
            continue
        coords, ends, flags = g.getCoordinates(glyf)
        coords = list(coords); flags = list(flags)
        new = list(coords)
        touched = False
        has_top = False
        for (s, e) in contour_ranges(ends):
            seg = coords[s:e + 1]
            segf = flags[s:e + 1]
            on_top = any(p[1] == BAND_HI and (f & 1)
                         for p, f in zip(seg, segf))
            on_bot = any(p[1] == BAND_LO and (f & 1)
                         for p, f in zip(seg, segf))
            if any(p[1] == BAND_HI for p in seg):
                has_top = True
            if on_top and on_bot:
                for i in range(s, e + 1):
                    if coords[i][1] == BAND_HI:
                        new[i] = (coords[i][0], NEW_TOP)
                        touched = True
                        points_moved += 1
        if touched:
            g.coordinates = GlyphCoordinates(new)
            g.endPtsOfContours = list(ends)
            g.flags = flags
            g.recalcBounds(glyf)
            changed.append(name)
        elif has_top:
            skipped_top_only.append(name)
    print(f"quarter: script thinned {len(changed)} glyphs, "
          f"{points_moved} points moved {BAND_HI}->{NEW_TOP}; "
          f"top-ink-but-no-headline-contour: {len(skipped_top_only)}")

    # Latin bars on LETTERS ONLY (digits carry no bar — standing rule)
    glyphSet = font.getGlyphSet()
    barred = []
    for ch in LETTERS:
        n = cmap[ord(ch)]
        glyph = glyf[n]
        adv = font["hmtx"][n][0]
        pen = TTGlyphPen(glyphSet)
        glyph.draw(pen, glyf)
        pen.moveTo((0, BAND_LO)); pen.lineTo((0, NEW_TOP))
        pen.lineTo((adv, NEW_TOP)); pen.lineTo((adv, BAND_LO))
        pen.closePath()
        ng = pen.glyph()
        ng.recalcBounds(glyf)
        glyf[n] = ng
        barred.append(n)
    print(f"quarter: latin letters barred {len(barred)}")

    # i/j treatment
    ij_report = {}
    for ch in "ij":
        n = cmap[ord(ch)]
        g = glyf[n]
        coords, ends, flags = g.getCoordinates(glyf)
        coords = list(coords)
        ranges = contour_ranges(ends)
        infos = []
        adv = font["hmtx"][n][0]
        for (s, e) in ranges:
            seg = coords[s:e + 1]
            is_bar = (min(p[1] for p in seg) == BAND_LO
                      and max(p[1] for p in seg) == NEW_TOP
                      and min(p[0] for p in seg) == 0
                      and max(p[0] for p in seg) == adv
                      and len(seg) == 4)
            infos.append((s, e, min(p[1] for p in seg),
                          max(p[1] for p in seg), is_bar))
        infos = [t for t in infos if not t[4]]
        assert len(infos) == 2, (ch, infos)
        dot = max(infos, key=lambda t: t[2])          # highest ymin
        stem = max((t for t in infos if t is not dot), key=lambda t: t[3])
        dot_h = dot[3] - dot[2]
        if CFG["ij_mode"] == "online":
            dot_ymin_t = (BAND_LO + NEW_TOP) // 2 - dot_h // 2
            stem_top_t = dot_ymin_t - CFG["ij_stem_gap"]
        else:  # dropped
            dot_ymin_t = BAND_LO - CFG["ij_dot_air"] - dot_h
            stem_top_t = dot_ymin_t - CFG["ij_stem_gap"]
        dy = dot_ymin_t - dot[2]
        stem_top_stock = stem[3]
        new = list(coords)
        for i in range(dot[0], dot[1] + 1):
            new[i] = (coords[i][0], coords[i][1] + dy)
        for i in range(stem[0], stem[1] + 1):
            if coords[i][1] == stem_top_stock:
                new[i] = (coords[i][0], stem_top_t)
        g.coordinates = GlyphCoordinates(new)
        g.recalcBounds(glyf)
        ij_report[ch] = {"stem_top": [stem_top_stock, stem_top_t],
                         "dot_ymin": [dot[2], dot_ymin_t], "dot_dy": dy,
                         "bar_untouched": True}
    print(f"quarter: i/j treatment ({CFG['ij_mode']}): {ij_report}")

    out = rename(font, "Quarter", CFG["notes"]["quarter"])
    save_both(font, out)
    log("build-log-quarter.json",
        {"band": {"old": [BAND_LO, BAND_HI], "new": [BAND_LO, NEW_TOP],
                  "thickness_old": BAND_HI - BAND_LO, "thickness_new": THICK},
         "script_thinned": changed, "points_moved": points_moved,
         "skipped_top_only": skipped_top_only,
         "script_digits_exempt": sorted(digit_names),
         "latin_barred": barred, "ij_treatment": ij_report})
    return out


# ----------------------------------------------------------------- LINKED
def build_linked(quarter_path):
    font = TTFont(quarter_path)
    glyf = font["glyf"]
    cmap = font.getBestCmap()
    TIE_TOL = 0.75

    def contours_of(name):
        g = glyf[name]
        coords, ends, flags = g.getCoordinates(glyf)
        out, start = [], 0
        for e in ends:
            out.append([(coords[i][0], coords[i][1], bool(flags[i] & 1))
                        for i in range(start, e + 1)])
            start = e + 1
        return out

    def is_bar(contour, adv):
        if len(contour) != 4 or not all(p[2] for p in contour):
            return False
        xs = sorted(p[0] for p in contour)
        ys = sorted(p[1] for p in contour)
        return xs == [0, 0, adv, adv] and ys == [BAND_LO, BAND_LO,
                                                NEW_TOP, NEW_TOP]

    def segments(contour):
        pts = list(contour)
        if not pts[0][2]:
            if pts[-1][2]:
                pts = [pts[-1]] + pts[:-1]
            else:
                mx = ((pts[0][0] + pts[-1][0]) / 2,
                      (pts[0][1] + pts[-1][1]) / 2)
                pts = [(mx[0], mx[1], True)] + pts
        segs, cur, i, n = [], pts[0], 0, len(pts)
        while i < n - 1:
            nxt = pts[i + 1]
            if nxt[2]:
                segs.append(("line", cur, nxt)); cur = nxt; i += 1
            else:
                nxt2 = pts[(i + 2) % n]
                end = nxt2 if nxt2[2] else ((nxt[0] + nxt2[0]) / 2,
                                            (nxt[1] + nxt2[1]) / 2, True)
                segs.append(("quad", cur, nxt, end)); cur = end; i += 2
        if cur != pts[0]:
            segs.append(("line", cur, pts[0]))
        return segs

    def top_candidates(contour):
        cand = []
        for s in segments(contour):
            if s[0] == "line":
                _, a, b = s
                cand += [(a[0], a[1]), (b[0], b[1])]
            else:
                _, a, c, b = s
                cand += [(a[0], a[1]), (b[0], b[1])]
                d = a[1] - 2 * c[1] + b[1]
                if d != 0:
                    t = (a[1] - c[1]) / d
                    if 0 < t < 1:
                        y = ((1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1]
                             + t ** 2 * b[1])
                        x = ((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0]
                             + t ** 2 * b[0])
                        cand.append((x, y))
        return cand

    rows = {}
    for ch in LETTERS:
        name = cmap[ord(ch)]
        adv = font["hmtx"][name][0]
        cons = contours_of(name)
        bars = [c for c in cons if is_bar(c, adv)]
        body = [c for c in cons if not is_bar(c, adv)]
        assert len(bars) == 1, (ch, len(bars))
        cand = [p for c in body for p in top_candidates(c)]
        ymax = max(p[1] for p in cand)
        ties = sorted({(round(x, 1), round(y, 1)) for x, y in cand
                       if ymax - y <= TIE_TOL}, key=lambda p: -p[0])
        rows[ch] = {"glyph": name, "body_ymax": round(ymax, 1),
                    "included": ymax < BAND_LO,
                    "connect_x": ties[0][0]}
        print(f"  {ch} ymax={ymax:7.1f} "
              f"{'INCLUDE' if rows[ch]['included'] else 'exclude'}")
    log("linked-analysis.json", rows)

    glyphSet = font.getGlyphSet()
    changed = []
    for ch, r in rows.items():
        if not r["included"]:
            continue
        name = r["glyph"]
        glyph = glyf[name]
        assert not glyph.isComposite(), name
        cx = int(round(r["connect_x"]))
        y0 = int(round(r["body_ymax"]))
        pen = TTGlyphPen(glyphSet)
        glyph.draw(pen, glyf)
        pen.moveTo((cx - THICK // 2, y0))
        pen.lineTo((cx - THICK // 2, NEW_TOP))
        pen.lineTo((cx + THICK // 2, NEW_TOP))
        pen.lineTo((cx + THICK // 2, y0))
        pen.closePath()
        ng = pen.glyph()
        ng.recalcBounds(glyf)
        glyf[name] = ng
        changed.append(name)
    print(f"linked: connectors added {len(changed)}")
    out = rename(font, "Linked", CFG["notes"]["linked"])
    save_both(font, out)
    log("build-log-linked.json",
        {"band": [BAND_LO, NEW_TOP], "thickness": THICK, "changed": changed,
         "included_chars": [c for c, r in rows.items() if r["included"]],
         "excluded_chars": [c for c, r in rows.items() if not r["included"]]})
    return out


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    stock = f"{HERE}/Bhangmeter{CFG['prefix']}Stock-Regular.ttf"
    quarter = f"{HERE}/Bhangmeter{CFG['prefix']}Quarter-Regular.ttf"
    if which in ("all", "stock"):
        stock = build_stock()
    if which in ("all", "unlined"):
        build_unlined(stock)
    if which in ("all", "quarter"):
        quarter = build_quarter(stock)
    if which in ("all", "linked"):
        build_linked(quarter)
