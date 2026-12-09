#!/usr/bin/env python3
"""Promote the on-the-line i to LIVE for the Ekta line (Y. A., 2026-12-09
16:38 EST: "I wanted the i dot to land on the topline for ekta as well").

1. Mukta Quarter / Linked: the i-online-proof builds become the live
   files. The currently live (dropped-dot) files are archived in-place
   as *-DroppedDot.ttf/.woff2 first. Verified: proof vs live differ in
   i and j ONLY.
2. Gurmukhi G Quarter / G Linked rebuilt surgically from their live
   (dropped-dot) files, same treatment mirrored: dot translated to
   centre on the THINNED band 515-531 (centre 523 -> dot 469-578,
   dy +95) -- the same centring rule the shipped Mukta (band 566-582,
   dot centre 573.5) and Noto (band 551-569, dot centre 560) builds use.
   (The brief's "centre 546" is the centre of Mahee's FULL band
   515-577; centring there would put the dot visibly above the thinned
   line every other glyph hangs from, so the family rule wins and the
   discrepancy is reported.) Stem top set so the stem->dot gap is 49
   (as in Mukta/Noto): 469 - 49 = 420. G Linked: the i/j connector
   contour is removed -- the dot on the line is the connection; the
   other 17 letters' connectors are untouched. Dropped-dot G files
   archived the same way. Name IDs 0/10 updated to match.
3. Shaping spot-check (uharfbuzz) old vs new on Latin + Gurmukhi
   strings: glyph IDs / advances / offsets must be identical.
"""
import json, os, shutil, sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

B = "/home/hatch/workspace/bhangmeter-font"
sys.path.insert(0, f"{B}/i-online-proof")
from build_i_online import contours_of, set_contours, glyph_sig, is_bar, is_rect  # noqa: E402

report = {}

# ------------------------------------------------------------------ diffs
def diff_fonts(old_path, new_path):
    fo, fn = TTFont(old_path), TTFont(new_path)
    assert fo.getGlyphOrder() == fn.getGlyphOrder(), "glyph order differs"
    assert fo.getBestCmap() == fn.getBestCmap(), "cmap differs"
    changed = [n for n in fo.getGlyphOrder()
               if glyph_sig(fo, n) != glyph_sig(fn, n)]
    namediff = [nid for nid in (0, 1, 2, 3, 4, 5, 6, 16, 17)
                if fo["name"].getDebugName(nid) != fn["name"].getDebugName(nid)]
    return {"changed_glyphs": changed, "name_id_diffs": namediff}


def ij_geometry(font, name, band):
    adv = font["hmtx"][name][0]
    cons, _ = contours_of(font, name)
    bar = [c for c in cons if is_bar(c, adv, band)]
    rest = [c for c in cons if c not in bar]
    dot = [c for c in rest if len(c) > 4 and min(p[1] for p in c) > 300]
    conn = [c for c in rest if c not in dot and is_rect(c)
            and max(p[1] for p in c) == band[1]]
    stem = [c for c in rest if c not in dot and c not in conn]
    assert len(bar) == 1 and len(dot) == 1 and len(stem) == 1, name
    d, s = dot[0], stem[0]
    return {"contours": len(cons), "stem_top": max(p[1] for p in s),
            "dot": [min(p[1] for p in d), max(p[1] for p in d)],
            "gap": min(p[1] for p in d) - max(p[1] for p in s),
            "connector": bool(conn)}


# ------------------------------------------------------- 1. Mukta promote
MUKTA = [
    ("quarter-v0/BhangmeterQuarter-Regular", "i-online-proof/BhangmeterQuarter-OnTheLine"),
    ("linked-v0/BhangmeterLinked-Regular", "i-online-proof/BhangmeterLinked-OnTheLine"),
]
for live_rel, proof_rel in MUKTA:
    live, proof = f"{B}/{live_rel}.ttf", f"{B}/{proof_rel}.ttf"
    arch = live.replace("-Regular", "-DroppedDot")
    for ext in (".ttf", ".woff2"):
        shutil.copy2(live.replace(".ttf", ext), arch.replace(".ttf", ext))
    d = diff_fonts(live, proof)
    assert d["changed_glyphs"] == ["i", "j"], (live_rel, d)
    assert not d["name_id_diffs"], (live_rel, d)
    for ext in (".ttf", ".woff2"):
        shutil.copy2(proof.replace(".ttf", ext), live.replace(".ttf", ext))
    f = TTFont(live)
    cmap = f.getBestCmap()
    report[live_rel] = {
        "archived_as": os.path.basename(arch),
        "diff_vs_dropped": d,
        "ij_after": {ch: ij_geometry(f, cmap[ord(ch)], (566, 582)) for ch in "ij"},
    }
    print(live_rel, "promoted;", report[live_rel]["ij_after"])

# ------------------------------------------------------------ 2. G rebuild
G_BAND = (515, 531)          # thinned band (Quarter/Linked line)
DOT_DY = 95                  # dot 374-483 -> 469-578, centre 523.5 on band centre 523
STEM_TOP = 420               # gap = 469 - 420 = 49
NOTE_FIX = [
    ("given the Mukta-line dropped-dot treatment (shorter stem, dot below the line)",
     "given the Mukta-line on-the-line dot treatment (dot centred on the thinned line at y 469-578, stem top 420, a 49-unit stem-to-dot gap)"),
    ("i/j carry the connector to their dropped dots, as in the Mukta Devanagari Linked build",
     "i/j take no connector — their dots land on the line itself, which is the connection, as in the Mukta Devanagari Linked build"),
]

def fix_notes(font):
    nm = font["name"]
    fixed = []
    for rec in list(nm.names):
        s = rec.toUnicode()
        new = s
        for old, repl in NOTE_FIX:
            new = new.replace(old, repl)
        if new != s:
            nm.setName(new, rec.nameID, rec.platformID, rec.platEncID, rec.langID)
            fixed.append(rec.nameID)
    return sorted(set(fixed))


def rebuild_g(rel, linked):
    live = f"{B}/{rel}.ttf"
    arch = live.replace("-Regular", "-DroppedDot")
    for ext in (".ttf", ".woff2"):
        shutil.copy2(live.replace(".ttf", ext), arch.replace(".ttf", ext))
    font = TTFont(arch)  # edit from the archived dropped-dot bytes
    cmap = font.getBestCmap()
    rec = {"archived_as": os.path.basename(arch)}
    for ch in "ij":
        name = cmap[ord(ch)]
        adv = font["hmtx"][name][0]
        before = ij_geometry(font, name, G_BAND)
        cons, _ = contours_of(font, name)
        dot_ymin = before["dot"][0]
        new = []
        for con in cons:
            ys = [p[1] for p in con]
            if is_bar(con, adv, G_BAND):
                new.append(con)
            elif linked and is_rect(con) and max(ys) == G_BAND[1] \
                    and min(ys) >= before["dot"][1]:
                continue  # connector: removed
            elif min(ys) == dot_ymin and max(ys) == before["dot"][1] and min(ys) > 300:
                new.append([(x, y + DOT_DY, on) for x, y, on in con])
            else:  # stem/body: top-edge points only
                top = max(ys)
                new.append([(x, STEM_TOP if y == top else y, on)
                            for x, y, on in con])
        set_contours(font, name, new)
        after = ij_geometry(font, name, G_BAND)
        rec[ch] = {"before": before, "after": after}
        assert after["dot"] == [469, 578] and after["stem_top"] == STEM_TOP \
            and after["gap"] == 49 and not after["connector"], (rel, ch, after)
    rec["notes_fixed_ids"] = fix_notes(font)
    font.flavor = None
    font.save(live)
    font.flavor = "woff2"
    font.save(live.replace(".ttf", ".woff2"))
    font.flavor = None
    d = diff_fonts(arch, live)
    rec["diff_vs_dropped"] = d
    assert d["changed_glyphs"] == ["i", "j"], (rel, d)
    report[rel] = rec
    print(rel, "rebuilt;", {c: rec[c]["after"] for c in "ij"}, "| notes ids:", rec["notes_fixed_ids"])

rebuild_g("gurmukhi-variants/BhangmeterGQuarter-Regular", linked=False)
rebuild_g("gurmukhi-variants/BhangmeterGLinked-Regular", linked=True)

# ------------------------------------------------------------- 3. shaping
import uharfbuzz as hb

def shape(font_path, text):
    data = open(font_path, "rb").read()
    face = hb.Face(data)
    fnt = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(fnt, buf)
    return [(i.codepoint, i.cluster, a.x_advance, a.y_advance,
             o.x_offset, o.y_offset)
            for i, a, o in zip(buf.glyph_infos, buf.glyph_advances,
                               buf.glyph_positions)]

STRINGS = ["Delhi", "Vijay", "morning", "9:30",
           "ਸਵੇਰੇ metro ਵਿੱਚ ਭੀੜ ਸੀ.", "ਪੰਜਾਬੀ test 12 run."]
shape_report = {}
pairs = [
    ("quarter-v0/BhangmeterQuarter-DroppedDot.ttf", "quarter-v0/BhangmeterQuarter-Regular.ttf"),
    ("linked-v0/BhangmeterLinked-DroppedDot.ttf", "linked-v0/BhangmeterLinked-Regular.ttf"),
    ("gurmukhi-variants/BhangmeterGQuarter-DroppedDot.ttf", "gurmukhi-variants/BhangmeterGQuarter-Regular.ttf"),
    ("gurmukhi-variants/BhangmeterGLinked-DroppedDot.ttf", "gurmukhi-variants/BhangmeterGLinked-Regular.ttf"),
]
for old_rel, new_rel in pairs:
    res = {s: shape(f"{B}/{old_rel}", s) == shape(f"{B}/{new_rel}", s)
           for s in STRINGS}
    shape_report[new_rel] = res
    assert all(res.values()), (new_rel, res)
    print(new_rel, "shaping identical on", len(STRINGS), "strings")
report["shaping"] = shape_report

json.dump(report, open(f"{B}/i-online-proof/promote-report.json", "w"),
          indent=1, ensure_ascii=False)
print("promote-report.json written")
