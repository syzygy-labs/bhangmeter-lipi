# Script heights — measured 2026-12-09

Method: Noto Sans Regular for each script, served by Google Fonts (fonts.googleapis.com css2 API → fonts.gstatic.com TTF, saved in `fonts/`); Latin and Devanagari from `~/workspace/bhangmeter-font/baseline-v0/refs/`. Measured read-only with fontTools: for each script, the glyph yMax of 10 plain base consonants (the ka/ta/na/pa/ma/ya/ra/la/va/sa equivalents, no vowel signs or above-line marks). All fonts are UPM 1000, so no normalisation was needed. Full per-letter data: `results.json` / `results.csv`.

References (Noto Sans Latin, measured): cap height H = 714, x-height = 536, ascender h = 760. Devanagari: headline band 551–622; all 10 base letters top out at exactly 622 (the headline top) and hang to yMin ≈ 0 / −14.

| Script | Main-body top (median) | Range | Reading |
|---|---|---|---|
| Tamil | 554 | 554–600 | ≈ Latin x-height (536), slightly above |
| Malayalam | 566 | 554–566 | ≈ x-height zone |
| Gujarati | 603 | 603 (all) | Between x-height and cap height |
| Bengali | 622 | 622–688 | Same top as Devanagari headline (622); প reaches 688 |
| Gurmukhi | 622 | 622 (all) | Same as Devanagari headline top |
| Oriya | 666 | 666 (all) | Between x-height and cap height, closer to cap |
| Telugu | 725 | 500–725 | ≈ Latin cap height (714), marginally above; ల is the outlier at 500 |
| Kannada | 790 | 565–790 | TALLEST — above Latin cap height (714) and even above the Latin ascender (760); includes the letters' integral top tick (talakattu); ಲ outlier at 565 |

Caveat: Telugu/Kannada yMax includes the small top tick that is part of the base letterforms; Bengali/Gurmukhi tops are headline tops (both scripts do carry a headline — included here as controls per the brief).
