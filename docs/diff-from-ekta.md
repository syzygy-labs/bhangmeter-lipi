# How Bhangmeter differs from Ekta (Mukta) — the diff log

**Base:** Mukta-Regular.ttf (Ek Type; designed by Girish Dalvi and
Yashodeep Gholap), static Regular, UPM 1000, **1,368 glyphs**, v2.538.
**Result:** the flagship font **Bhangmeter** (built under the working
name "Bhangmeter Quarter"; renamed on 2026-12-09 — name tables only,
see §7).

Every number below comes from the build records of 2026-12-09
(`quarter-v0/`, `linked-v0/`, `mukta-bare-v0/`, `i-redesign/`,
`i-online-proof/` — READMEs, build logs and verify reports). Where a
number was not recorded, this log says so rather than estimating.

All coordinates are font units, UPM 1000, y up from the baseline.

---

## 1. The Devanagari headline band — thinned to a quarter

| | Stock Mukta | Bhangmeter |
|---|---|---|
| Band, point geometry | top edge **y 630**, underside **y 566** | **y 566–582** |
| Band, ink profile | y 565–630 | — |
| Thickness | 64 as drawn (65 by ink profile) | **16** — exactly one quarter of the drawn 64 |

- **The bottom edge never moved.** Thinning took all 48 units off the
  top (630 → 582), because Devanagari stems connect to the headline at
  its underside. A full coordinate diff proves **no point at y ≤ 566
  moved anywhere in the font** (0 problems).
- **Method:** a per-contour point move, no boolean operations and no
  pathops anywhere in this build. A *headline contour* = a contour
  holding an on-curve point at y 630 (the bar's top edge) AND an
  on-curve point at y 566 (its underside); on every such contour,
  every point at y 630 — on- and off-curve — moved down to 582.
  (575 headline contours exist in the stock file.)
- **Glyph classification** (of the 829 Devanagari glyphs):
  - **702 glyphs** thinned — **1,668 points moved**.
  - **1 exception:** `uni1CEE`, whose bar-like top contour has its
    underside at 564 → its band is 564–582 (18 thick), same move.
  - **4 glyphs left unthinned** — their y-630 points are not a
    headline: `Reph.dv`, `RephBindu.dv`, `RephChandrabindu.dv` (a
    single point where the reph hook, which rides above the headline
    to yMax 900, passes through 630) and `uni1CF5` (Vedic sign
    Jihvamuliya — an all-straight-line crown whose peaks touch 630;
    no underside, no bar run).
  - **122 glyphs** have no point at y 630 — nothing to thin.
- **Hinting:** the **703 edited glyphs'** stock TrueType instructions
  are stripped. The bytecode was written for the 630 top edge and,
  left in place, snapped the thinned 582 edge a full pixel off at
  text size (measured at 32px). All unedited glyphs keep their stock
  hinting.
- **One fidelity exception, documented:** below-band ink (y < 566) is
  identical to stock for 702 of the 703 thinned glyphs. The exception
  is **Avagraha.dv (ऽ)**: an off-curve control point at y 630 belongs
  to its shoulder curve, so moving it lowers that curve slightly —
  below-band ink area changes by **−0.34%**, confined to the curve
  beside the bar. Everywhere else, the only changed geometry is the
  bar's top edge and its shortened side edges inside the band.
- **Rendered check** (baseline-anchored ink profiles): the standalone
  headline glyph (U+A8FB) renders 2 ink rows stock vs 1 in Bhangmeter
  at 32px, and 7 vs 2 at 96px — and the bottom rows coincide (223 at
  96px), i.e. the bottom edge did not move and the top came down to
  meet it. The bar over a Devanagari word and over an English word
  sits on the **same pixel row** at 32px and 96px (0 px difference).

## 2. The Latin — one bar per letter, digits bare

- Each of **A–Z a–z 0–9** (Mukta's own Latin, already in the file)
  gained **exactly one contour**: a rectangle spanning x = 0 → the
  glyph's full advance width, at **y 566–582** — the same height and
  thickness as the thinned Devanagari headline, so the line runs
  continuously across English words. Verified per glyph: the original
  contours are byte-identical; one rectangle was added. (The number of
  individual points in the added rectangles is **not recorded** — the
  record counts contours, one per glyph.)
- **No bar** on punctuation or space. Composite Latin glyphs (accented
  letters) inherit the bar from their components.
- **Digits, final state: bare.** The bar was added to 0–9 with the
  letters, then removed again the same day (Y. A.'s call: digits never
  carried the line in either script). The removal restored the **exact
  stock digit outlines, verified glyph by glyph**. Net Latin state:
  52 letters barred, 10 digits untouched.
- **Strike-throughs, documented and not worked around:** Mukta's cap
  height is 630 and several glyphs peak at 639, so capitals and the
  taller letters rise through the 582 line; ascenders reach higher
  still (b d h k l to y 710, f to 715). The bar passes through them.

## 3. The dotted letters i and j

Stock state: stem top **470**; the dot sits at **y 591–700** — it
pierces the band (566–582) and floats ~120 units above it.

- **First redesign (superseded, archived):** stem shortened
  470 → **380**; dot translated unscaled to **425–534**, below the
  line; stem-to-dot gap 45; dot-to-band air 32. Archived as
  `BhangmeterQuarter-DroppedDot.ttf/.woff2` (and the Linked twin).
- **Final state (the flagship):** stem restored to the stock top
  **470**; dot translated unscaled to **519–628**, centred on the band
  (dot centre 573.5; band centre 574); stem-to-dot gap **49**. The dot
  straddles the line and reads as a dot because it is far thicker than
  the 16-unit hairline.
- j received the identical treatment (its dot had the identical
  defect); its descender is untouched. The per-glyph bar contour is
  untouched in both letters. A coordinate diff against the dropped-dot
  build shows **only i and j differ**.

## 4. What was NOT changed

- **Shaping:** HarfBuzz, stock Mukta vs Bhangmeter, **18 strings**
  (conjuncts क्ष त्र ज्ञ क्त द्य र्क ष्ट्र, words including कर्म,
  विद्यालय, स्वतंत्रता, महाराष्ट्र, a Hindi sentence and the standard
  Hinglish lines): glyph sequences, advances and offsets **identical
  in all 18**. cmap, GSUB and GPOS were never touched.
- **Advances:** hmtx identical everywhere (verify reports).
- **Devanagari digits** (U+0966–096F): all ten are **exact stock
  outlines** — audited; the thinning never touched them.
- **Glyph inventory:** 1,368 glyphs, order unchanged.
- **Latin outlines:** original contours byte-identical (the only
  Latin changes are §2's added rectangles and §3's i/j).

## 5. The sibling settings on the same base

The flagship above is the Quarter treatment. Two further settings
were built from the same stock Mukta file and ship beside it:

- **Bhangmeter Unlined** — the headline removed, not thinned. Method:
  exact subtraction of the band **[565, 630]** per glyph (pathops),
  over **829 Devanagari target glyphs**: **763** had band ink removed,
  66 had no band ink, **1 became empty** — `Shirorekha.dv`, the
  standalone headline glyph, which *is* the bar. Latin entirely
  untouched (coordinate diff 0 on every non-target glyph). Damage
  audit over the core set: **47 clean / 22 damaged-but-readable /
  4 identity-lost** (ग, भ, ए, ऐ). Shaping identical on the same
  18-string test.
- **Bhangmeter Linked** — the flagship plus connectors: every Latin
  letter whose body stays below y 566 gets one vertical drop,
  **16 units thick** (the line's own thickness), from the letter's
  highest point up through the band; ties at the top resolve to the
  **rightmost** point. **17 letters** qualify (a c e g m n o p q r s
  u v w x y z; tops at y 470–477, so the drops run ~89–96 units).
  Devanagari is untouched — the coordinate diff against the flagship
  is exactly those 17 contours. i and j take no drop: with the dot on
  the line, the dot is the connection. Shaping identical, 19/19
  strings.

## 6. Contrast: the same treatment on Noto

For reference only — the flagship is the Mukta line above. On Google's
Noto pairing, the band sits lower and thicker (551–622, 71 units) and
the thinned state is 551–569 (18 units, 346 glyphs, 763 points moved,
zero boolean fallbacks); the Unlined audit there is harsher
(29 clean / 41 damaged / 3 identity-lost). The Noto builds are kept on
the site as the status-quo exhibit, not as candidates.

## 7. The name

The flagship was built and first published as "Bhangmeter Quarter".
On 2026-12-09 it was renamed **Bhangmeter**: family and full name in
the name tables of 9 files (the Devanagari, Bengali and Gurmukhi
flagship builds, TTF + WOFF2, plus the site's subsets), each keeping
a script note in its description ("Bhangmeter — Devanagari + Latin",
etc.). Glyf, cmap and hmtx SHA-256 snapshots are identical before and
after the rename — no outline, advance or mapping changed. "Quarter"
survives only as the name of the treatment in the story and in these
records.

---

*Compiled 2026-12-09 from the build records in the project workspace.
The fonts themselves are published only on the Lipi page —
https://bhangmeter.ventures/lipi — per this repository's funnel rule;
no font binaries live here.*
