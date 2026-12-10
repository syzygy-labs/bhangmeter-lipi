# Bhangmeter Lipi

Bhangmeter Lipi is a free font family for writing Indian languages mixed with English on one shared headline — the English letters hang from a very thin shirorekha, at the same height as the script beside them.
It is the typeface of [Bhangmeter](https://www.bhangmeter.vc), and its home page is [bhangmeter.ventures/lipi](https://bhangmeter.ventures/lipi).

## Get the font

Built font files are published **only** on the Lipi page: **https://bhangmeter.ventures/lipi**

This repository deliberately carries no font binaries. It holds the build scripts, the measurements and the design documents — the means to continue the work.

## How Bhangmeter differs from Ekta

The flagship is a measured treatment of Ek Type's Mukta. The full record — band geometry, the Latin bar, the i/j treatment, what was deliberately not changed — is kept as a diff log: [docs/diff-from-ekta.md](docs/diff-from-ekta.md).

## Open invitations

The topline family is covered: Devanagari (Hindi, Marathi), Bengali and Gurmukhi (Punjabi) have builds on the site. These languages are **not started**, and they are open invitations:

- **Gujarati** — not started
- **Kannada** — not started
- **Malayalam** — not started
- **Odia** — not started
- **Tamil** — not started
- **Telugu** — not started

Two ways in:

1. **Send a pull request** that measures a script's headline band (or, for the no-topline scripts, its height class) and runs the treatment pipeline in `scripts/` on an open-licence base.
2. **Fork this repository** and make your own font for your language. The method is written down in `docs/`; the measurements are in `measurements/`.

The six languages above have no headline to thin — each needs an English companion tuned to its height class: a low family near the Latin x-height (Tamil tops at 554, Malayalam at 566) and a tall family at or above cap height (Telugu 725, Kannada 790). That bridge is the open research problem, and the design log in `docs/` lays out what is known.

## Licence

The Bhangmeter fonts are free under the SIL Open Font License 1.1 (see `LICENSE`). The bases are open-licence fonts — Noto (Google) and Mukta / Mukta Mahee (Ek Type) — and derivatives stay under the OFL.

## A continuation point

This project was built by measuring, programmatically — scripts, not hand-drawn proofs. It is published as a continuation point, not a conclusion: take the method, improve it, and push the mixture's font further than the site has.
