#!/usr/bin/env python3
"""Bhangmeter N Stock v0.0-experimental.

The honest stock pairing on the Noto base: ONE file combining
  * Noto Sans Devanagari Regular — completely untouched, and
  * Latin glyphs from Noto Sans Regular, merged glyph-by-glyph
    (outlines + hmtx copied over the same glyph names; thin-v1 method —
    NOT fontTools Merger, which would keep the Devanagari font's bundled
    Latin, whose outlines/metrics differ from Noto Sans proper).
NO bar is added to the Latin. This is the control the other three
Noto variants are measured against.
"""
import json, sys
sys.path.insert(0, "/home/hatch/workspace/bhangmeter-font/noto-variants")
from fontTools.ttLib import TTFont
from common import DEV_SRC, LAT_SRC, OUTD, merge_latin, rename, save_both

NOTE = ("Bhangmeter N Stock 0.0-experimental: stock pairing — Noto Sans "
        "Devanagari untouched + Latin glyphs from Noto Sans merged "
        "glyph-by-glyph into one file; no headline bar added. Derived from "
        "Noto Sans Devanagari and Noto Sans (Copyright The Noto Project "
        "Authors) under the SIL Open Font License 1.1. Experimental.")

dev = TTFont(DEV_SRC)
lat = TTFont(LAT_SRC)
names = merge_latin(dev, lat)
print(f"latin merged glyph-by-glyph: {len(names)} glyphs")
rename(dev, "Bhangmeter N Stock", "BhangmeterNStock-Regular", NOTE)
out = f"{OUTD}/BhangmeterNStock-Regular.ttf"
save_both(dev, out)
print("saved", out)
json.dump({"latin_merged": names, "source_dev": DEV_SRC, "source_lat": LAT_SRC},
          open(f"{OUTD}/build-log-stock.json", "w"), indent=1, ensure_ascii=False)
