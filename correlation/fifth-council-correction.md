# Correcting the correlate: Sixth Council → Fifth Council (stone) text

2026-07-24. Follow-up to FLOWS.md. The reader currently correlates the lithograph
pages against the Chaṭṭha Saṅgāyana (Sixth Council, 1954–56) CSCD text. The stones
(and hence our 1928 lithograph facsimile) carry the **Fifth Council (1871) recension**
— the text authorized at Mindon's Mandalay council and carved 1860–68. (There is no
"First Council" text: the first council, Rājagaha, predates writing; the earliest
recension we can use *is* the stone's own, i.e. the Fifth.)

## What exists (surveyed today)

1. **kuthodawpitaka.org (KPDL, Sitagu Buddhist Academy)** — per slab-face,
   a single-page PDF facsimile photo with **stone line numbers printed in the
   margin** (Drive embeds, view-only; page-1 image scrapeable), plus per-volume
   **contents PDFs giving `CS-page / slab-face / stone-line` for every rule &
   section** — an authoritative rule-level concordance. Extracted subset for our
   three pages: `kpdl-concordance.json`.
2. **JPTS 34 (2021), Wiles/Clark/Ditrich/Allon** (scratchpad copy:
   `jpts34-kuthodaw.pdf`) — documents the Sitagu Roman transliteration project
   (2016–, **electronic edition not yet published**) and the systematic
   KP-vs-CSCD differences: scripta continua; peyyāla abbreviation with
   `||pa||`/`||la||`; class nasals for anusvāra; i/ī u/ū variation; single vs
   double consonants (sallapento/sallapanto); occasional real variants. Also:
   the **Hanthawaddy Press editions (1893/1900/1909…) are printed Fifth Council
   texts** that consistently side with the stone against ChS — scans at
   kbrl.gov.mm — usable as a checkable proxy where the stone is damaged.
3. **READ Workbench "Kuthodaw Pali Canon"** — line-aligned transliteration
   project (Sitagu + Allon et al.); data not publicly downloadable. Worth an
   email if we scale past the pilot.

## Face identification of our three pages

Verified by matching rule-start lines in our current fit against the concordance:

| litho page | printed | stone face(s) | line offset (stone − litho) |
|---|---|---|---|
| 0071 | 72 | 027a | ≈ 0 (residuals −2…+3 = our fit drift) |
| 0087 | 88 | 035a → 035b | ≈ +9 (litho L1 ≈ stone 035a/10); spills to 035b |
| 0109 | 110 | 051a/42 → 051b/65 | page starts mid-face |

So the lithograph is line-for-line with the stone but **paginates independently
of face boundaries** — each page needs (face, offset) segments, not a 1:1 map.

## Correction plan

1. **Adopt concordance anchors.** Each concordance entry (rule/section → stone
   line) + the per-page offset model gives ~7–12 hard anchors per page —
   replacing most interpolation. Resolve each to a flat-text position (rule
   headers for Pācittiya pages; ¶-starts, provisionally, for Mahāvagga) and
   refit the piecewise-linear line map. Confirm each with one strip read.
2. **Manual line review** (`prototype-hires/review.html`, data from
   `hires-work/build-review.py`): every physical line shown as canonical-text
   (left) vs lithograph cutout (right); reviewer verdicts ✓/~/✗/? + off-by-n +
   note, exported as JSON. ✗ lines become witness-reading targets; ~ lines feed
   corrected anchors back into the fit.
3. **Witness-transcribe divergence zones** flagged by review (stone-expands
   peyyāla, stone-abbreviates permutations) into `witness-readings.json`; those
   spans switch from CSCD text to the witness transcription in the viewer, with
   provenance marked.
4. **KP-normalize the display text** where review confirms systematic
   orthography (per JPTS rules) — as a *display layer* over CSCD, never
   overwriting the CSCD source.
5. **Cross-check against KPDL facsimile photos** (independent witness of the
   same stone) for lines where the lithograph is smudged; slab-face photo
   page-1 images are fetchable from the Drive preview thumbnails.
6. **Iterate**: review export → anchor/witness updates → rebuild
   `review-data.js` + `data-*.js` → re-review the changed lines only.

Certainty grading stays (A/B/C), but a new grade `W` (witness-read, matches
stone) marks lines fully verified by steps 2–3.
