#!/usr/bin/env python3
"""Shared helpers for the Bhangmeter N (Noto) variant builds."""
import copy
from fontTools.ttLib import TTFont

BASE = "/home/hatch/workspace/bhangmeter-font"
REFS = f"{BASE}/baseline-v0/refs"
OUTD = f"{BASE}/noto-variants"
DEV_SRC = f"{REFS}/NotoSansDevanagari-Regular.ttf"
LAT_SRC = f"{REFS}/NotoSans-Regular.ttf"

LAT_CHARS = None  # filled by build


def latin_target_chars():
    import string
    return (string.ascii_uppercase + string.ascii_lowercase + string.digits
            + ".,;:!?'’" + "-")


def merge_latin(dev, lat):
    """Glyph-by-glyph Latin merge (thin-v1 method): copy outlines + hmtx
    from Noto Sans Regular over the same glyph names in the Devanagari
    font. Returns the list of glyph names copied."""
    cmap = dev.getBestCmap()
    names = []
    for ch in latin_target_chars():
        n = cmap[ord(ch)]
        lg = lat["glyf"][n]
        assert not lg.isComposite() and not dev["glyf"][n].isComposite(), n
        dev["glyf"][n] = copy.deepcopy(lg)
        dev["hmtx"][n] = lat["hmtx"][n]
        names.append(n)
    return names


def rename(font, family, ps_name, note):
    """family e.g. 'Bhangmeter N Stock'; ps_name e.g. 'BhangmeterNStock-Regular'."""
    nm = font["name"]
    for nid, val in [(1, family), (2, "Regular"),
                     (3, f"0.0-experimental;{family} Regular"),
                     (4, f"{family} Regular"), (6, ps_name),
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


def save_both(font, path_ttf):
    font.save(path_ttf)
    font.flavor = "woff2"
    font.save(path_ttf.replace(".ttf", ".woff2"))
    font.flavor = None
