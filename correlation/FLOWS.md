# Kuthodaw lithograph ↔ canonical text correlation — methods & flows

Working record of every technique used to align the 1928 Kuthodaw lithograph pages
(3898×5079 TIFs) to the CSCD/Chaṭṭha Saṅgāyana canonical text, for scaling to the
full 228-page set. Current coverage: pages 0071, 0087, 0109 (printed 72, 88, 110).

## Pipeline (per page)

1. **Line segmentation** — projection profile of binarized ink (threshold 128),
   FFT on rows 420–4560 to find line pitch (46–48 px ⇒ ~86–89 lines), phase chosen
   to minimize ink at boundaries, each boundary refined to the local minimum ±8 px.
   Per-line x-extent from column ink. → `linebounds-*.json`, `linegeom-*.json`.
   *Caveat: bands can be off by one physical row; always sanity-check which row a
   crop shows before treating a read as "line N" (bit us twice: 0071 L17-area,
   0109 L79/80).*

2. **Per-line OCR** — Tesseract 5 `mya_best`, psm 7, on padded line crops.
   Quality: mean word conf ~29/100; only ~2 % of character 4-grams are correct.
   Use ONLY as matching material (n-gram voting), never as display text.

3. **Page location (which book / where)** — 5-gram voting of all line OCR against
   all five Vinaya mūla books (CSCD Myanmar XML from
   `github.com/VipassanaTech/tipitaka-xml/mymr/`, UTF-16, strip `<note>` variants,
   keep U+1000–109F only). A true page shows a consecutive ~12–13 k-char run of
   votes; isolated single-bucket hits are formula noise. ~150 canonical chars per
   stone line, ~13 k chars per page.

4. **Anchoring (the load-bearing step)** — expert visual reading of line starts.
   - Batch reads: composite "strip" images (left 1400 px of each candidate line,
     stacked, labeled) — 8 lines per image, one Read call.
   - Locate each read in the canon by a distinctive substring near the current
     fit's prediction; widen the window on miss; try orthographic variants
     (ပရိက္ခါရ vs ပရိက္ခာရ, sandhi …ောကာသော for okāso).
   - **Formula-repetition trap**: rebukes, anāpatti lists, samanubhāsanā,
     permutation clauses repeat once per rule, often verbatim. Disambiguate by
     (a) a discriminating continuation (singular tvaṁ vs plural tumhe;
     atikkāmetvā-payoge vs atikkāmayato-chedanakaṁ; aññataraṁ vs taṁ bhikkhuṁ),
     (b) segment-rate consistency: correct assignments give smooth
     ~150 chars/line between anchors; a candidate forcing 60/250 splits is wrong,
     (c) full-line witness reads when (a)+(b) fail.
   - Record every anchor with its read text and reasoning →
     `anchors-evidence.json`.

5. **Fit** — piecewise-linear interpolation of line-start positions between
   anchors, weighted by per-line OCR character counts. → `linespan-*.json`.

6. **Sentence layer** — canonical paragraphs (Myanmar) split on ။, paired with
   Roman CSCD (same recension, same paragraph order; 1:1 when sentence counts
   match, proportional otherwise). English via SuttaCentral bilara API
   (`/api/bilarasuttas/<id>/brahmali`), fuzzy-matched (normalized SequenceMatcher
   > 0.75). Geometry: sentence flat-range ∩ line spans, x by proportional chars.
   Certainty per sentence: A = within 2 lines of an anchor, B ≤ 5, C beyond.

## Recension divergence (stone ≠ CSCD)

Two directions, both observed on page 0071 and both invisible to any
interpolation until an anchor or witness read exposes them:

- **Stone expands**: peyyāla ellipses (…ပေ။) written out in full on stone
  (0071 lines 17–45; rates 98–216 chars/line). More anchors absorb this.
- **Stone abbreviates**: permutation series shortened on stone
  (0071 line 73 spans ~350–500 CSCD chars of §555–556). No anchor can fix this —
  requires full witness transcription (`witness-readings.json`).
- False alarm mode: an apparent divergence zone can actually be a **misplaced
  anchor on a repeated formula** (0109 line 86, ~1000 chars early; caught by
  witness-reading lines 81–82 which correlate perfectly at ~150 chars/line).
  Always test divergence hypotheses with a full-line read before believing them.

## Accuracy economics (measured)

- 2 anchors/page → mid-page drift up to ~6 lines where peyyāla distorts.
- 5–6 anchors → ≤ ~2.5 lines worst, ~0.5 typical.
- 12–15 anchors (current) → residual ≤ ~½ line everywhere except declared
  divergence zones; certainty A for 63–78 % of sentences, C ≤ 7 %.
- Floor: ±~30 chars. Beyond that the residual is textual (recension), not
  positional — only full transcription helps.

## Scaling to 228 pages (per-page budget)

~35 min/page: segmentation+OCR (5 min, automated) → location vote (1 min) →
2 end-anchor reads (strip) → fit → 8–10 strip-batch reads in 1–2 images →
refit → spot witness read in any segment whose rate leaves [120, 190] →
sentence build + SC fetch for newly covered rules (+ rule metadata & exegesis
authoring, EN+MY). Artifacts per page: linebounds, linegeom, lines-*/,
linespan, sentences, data-*.js, anchor evidence entry.
