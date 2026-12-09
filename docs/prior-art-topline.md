# Prior art: topline removal & cross-script harmonisation — checked 2026-12-09

Research for Y. A.'s novelty claim (raised 2026-12-09 02:11 EST): designers have added
toplines/connectors to English (Samarkan etc.), but nobody has *deliberately stripped*
the shirorekha off an Indian script as a design act — Gujarati lost it by handwriting
evolution. **Verdict up front: the broad claim does not survive. A narrow version does.**
Details and safe wording at the bottom.

Searches run (web, 2026-12-09): "Devanagari without shirorekha / headline-less
typeface", ""shirorekha" removed Devanagari font", "Gujarati script lost shirorekha
history", "Bengali matra headline removed typeface", "Devanagari typeface without
headline legibility", "Saralanagari / Vakranagari", "Modi script headline", "Noto
harmonise heights", "Ek Type Anek superfamily", "Samarkan / Indic simulation fonts".
Absence below means "not found in these searches", not "does not exist".

---

## 1. Headline-less / shirorekha-less Devanagari — what exists

**No production Devanagari text typeface designed without a headline was found.**
Every commercial/production Devanagari face surfaced (Noto, Mukta, Anek, Adobe/Tiro
Devanagari, Murty, Akhand, Shobhika…) keeps the shirorekha. But deliberate removal
*has* been tried at smaller scales — three counterexamples to the broad claim:

- **Urja Sharma — five-letter experiment (Nov 2026).** A designer (London College of
  Communication) explicitly designed versions of five Devanagari letters *without*
  the shirorekha, classified after Bapurao Naik's *Typography of Devanagari* (1965),
  framed publicly as "Would you read Hindi without a shirorekha?" A letter-level
  design experiment, not a font.
  https://www.instagram.com/reel/DgV5L1jOjnG/
- **Vakranagari — a script-reform proposal (journal paper, Jan 2025).** Arjunveer
  Singh's "Saralanagari / Vakranagari" proposal (*Res. J. Language, Literature and
  Humanities* 12(1), 2025) specifies a cursive form of modified Devanagari in which
  "all letters are written without the top-most horizontal line 'shirorekha'",
  explicitly citing Gujarati as the precedent. This is a deliberate, published
  removal — but a *script* proposal on paper, not a designed/usable typeface.
  https://www.isca.me/LANGUAGE/Archive/v12/i1/2.ISCA-RJLLH-2024-007.pdf
- **Broken (not removed) headlines in display faces — see §2.**

**Gujarati's loss — was it purely handwriting evolution?** The sources agree on the
mechanism and disagree only on confidence. Standard account: Gujarati descends from
Devanagari/Nagari; merchant and accountant hands (Mahajani / Vaniya-shahi) dropped
the continuous headline for speed across roughly the 16th–19th centuries — lifting
the pen to rule a line over every word slowed bookkeeping — and when Gujarati was
first cast in metal type (Bombay, 1797, Fardunjee Marzban) the line-free letterforms
of the hand were adopted into print. So: evolution in the hand, then *adoption* by
printers — no print-era designer is recorded as choosing to remove it as a design
act. One source (flarefont) flags the speed explanation as "widely repeated rather
than proven" — treat it as the conventional account.
- https://en.wikipedia.org/wiki/Gujarati_script
- https://www.cindic.com/blog/gujarati-and-hindi-scripts-compared
- https://www.nimatype.com/learn/indic-gujarati.aspx

**Caution — Modi is NOT a headline-less precedent.** Marathi's Modi cursive is
sometimes assumed to have dropped the line; it did the opposite — its headstroke is
drawn *first* and runs continuously across whole lines, longer than Devanagari's.
Don't cite Modi in this argument.
https://en.wikipedia.org/wiki/Modi_script

## 2. Deliberate headline redesign in other Indic work

No Bengali matra-removal typeface or experiment was found (Bengali coverage in the
searches was community font-making, nothing about removing the headline). What does
exist is deliberate **breaking/segmenting** of the Devanagari headline in display
type design:

- **12:40 — Kshitij Gotiwale.** A monolinear, segmented-display-inspired typeface
  uniting Latin, Devanagari and Urdu. The designer states he "deliberately broke
  the śirorekhā in many letters, so the headstroke doesn't fully connect."
  Display/experimental, not a text face, and the headline is broken, not abolished.
  https://www.itsnicethat.com/articles/kshitij-gotiwale-1240-graphic-design-project-161025
- **Splinter — Namrata Goyal / Universal Thirst.** Grid-based modular Devanagari
  display face. The design diary records a *broken* shirorekha as a founding idea
  ("the headline over each glyph did not overlap"); a fuller broken-headline concept
  was drawn, tested and **scrapped** during development. Shipped as an experimental
  display face (Future Fonts), headline segmented per glyph rather than removed.
  https://gazette.universalthirst.com/home/splinter-diaries-inspiration-and-experimentation

Pattern: contemporary designers play with *breaking* the line at display sizes.
None found who removed it wholesale from a working text character set.

## 3. Height/metric harmonisation across scripts — who claims what

Harmonisation is a stated goal everywhere; **published target numbers were found
nowhere.** What each project actually claims:

- **Noto (Google).** Stated goal, verbatim in summary sources: "visual harmony
  (e.g., compatible heights and stroke thicknesses) across multiple
  languages/scripts"; the project FAQ calls it "pan-language harmony, yet maintains
  authenticity". No numeric targets (no published x-height/body-height ratios) were
  found — the harmonisation is a design brief executed per script by collaborating
  foundries, not a published metric spec.
  https://en.wikipedia.org/wiki/Noto_fonts ·
  https://github.com/notofonts/noto-sans-hebrew/blob/main/FAQ.md
- **Ek Type — Anek (and the Ek/Mukta line).** Anek: ten scripts (Bangla, Devanagari,
  Gujarati, Gurmukhi, Kannada, Latin, Malayalam, Odia, Tamil, Telugu) designed
  *simultaneously*, one designer per script, "shared aesthetics drawn from a
  collaboratively decided pool of visual features", with "equality: giving equal
  value to each of the nine Indian writing systems and Latin, while maintaining
  both common visual features and script-specific characteristics" — scripts that
  "cohabit the page in visual harmony". Again qualitative: shared features and
  simultaneous design, no published height numbers.
  https://design.google/library/anek-multiscript ·
  https://fonts.adobe.com/fonts/anek-devanagari
  (Mukta, Ek's earlier family, works the same way: one design system, per-script
  files each with the same Latin — see chat research 2026-12-09 01:47.)
- **Tiro Indic Collection (Google Fonts).** Harmonisation by shared design language
  across *separate per-language* families (Devanagari in Hindi, Marathi and
  Sanskrit norms), each bundling the same Latin (Castoro). Language-norm variants
  are treated as first-class — relevant to the locl question.
  https://design.google/library/the-modern-tiro-indic-collection-font
- **Indian Type Foundry superfamilies (Kohinoor etc.)** follow the same pattern in
  catalogue copy: one design across Latin/Devanagari/Tamil, claims stated as
  compatibility, not metrics (via Luc Devroye's index, §4).

**Implication for Bhangmeter:** "we harmonised the heights" is *not* a novel claim
by itself — Noto and Ek both say it. What none of them publish is numbers. A
harmonisation claim backed by stated measurements (e.g. a shared ceiling figure,
per-script body heights) would still be distinctive — the incumbents assert
harmony; they don't quantify it.

## 4. Latin with added Indic headlines — the Samarkan shelf (for completeness)

"Indic simulation" is a recognised genre (Luc Devroye maintains an index of it).
Named examples:

- **Samarkan** (Titivillus Foundry, 1993, shareware) — the canonical one: Latin
  drawn with "a straight headline bar across the top and curving hooks below";
  Latin only, no real Devanagari. One of the earliest of the genre.
  https://dafontfonts.com/samarkan-font/ · https://luc.devroye.org/i-sim.html
- **Delhi** (Alexander Thomas, 2018), **Ananda Namaste** (Ananda Kumar Maharjan,
  2011) and **Pasarocks** (same designer), **Rail India** (Satya Rajpurohit,
  Indian Type Foundry, 2007) — all catalogued as Indic simulation faces on
  Devroye's index. https://luc.devroye.org/i-sim.html
- **Yatra One** — a modern OFL Devanagari-inspired Latin display face (also carries
  real Devanagari support), surfaced as the standard free Samarkan alternative.
  (via https://dafontfonts.com/samarkan-font/)

So the "add the line to English" direction is a 30-year-old, populated genre.
The reverse direction is, by comparison, nearly empty — see verdict.

---

## Verdict — what Y. A. can safely say

**Do NOT say:** "Nobody has ever deliberately removed the topline from an Indian
script." False as stated: a designer has published a five-letter removal experiment
(Sharma, 2026), a 2025 journal paper proposes a whole Devanagari-derived script
(Vakranagari) with the shirorekha removed by design, and display designers have
deliberately broken the headline (12:40, Splinter).

**Safe version (supported by everything found):**

> "No production Devanagari text typeface has been designed without its headline —
> as far as we can find, the shirorekha has only ever been *broken* in experimental
> display faces, and removed on paper in script-reform proposals. The one major
> script that actually lost it, Gujarati, lost it to fast merchant handwriting
> centuries ago — not to a designer. Deliberately designing it away, and
> re-harmonising the heights that the line used to govern, hasn't been done."

Qualifiers to keep attached: "production text typeface" (excludes display
experiments and letter-level studies), "as far as we can find" (this was a web
search across the terms listed above, not an exhaustive catalogue raisonné —
regional-language type literature, especially Marathi/Hindi print-history sources,
was not covered and could hold obscure precedents).

**One more distinction worth using publicly:** script-reform proposals
(Vakranagari, and older modified-Devanagari schemes like Noot-Nagari) aim to
*replace* the script and die as proposals. A headline-less Devanagari *font* —
same Unicode, same script, different design decision — has a different adoption
path entirely, and that specific thing is what the searches found no precedent for.
