# Kuthodaw Vinaya Reader

[![Kuthodaw sample page](prototype-hires/thumb-0071.jpg)](https://speakreading.com/kuthodaw/)

The Kuthodaw Vinaya Reader is an experimental facsimile reader for a 1928
lithographic reproduction of the Pāli Vinaya inscriptions at Kuthodaw Pagoda in
Mandalay, Myanmar. It connects locations on a scanned page to Burmese-script
Pāli, Roman Pāli, English translation, glossary entries, and short explanatory
notes.

**Live reader:** [speakreading.com/kuthodaw](https://speakreading.com/kuthodaw/)

The current public pilot covers three high-resolution sample pages:

| Image | Printed page | Content | Sentences | Image regions |
| --- | ---: | --- | ---: | ---: |
| `0071` | 72 | Pācittiyapāḷi | 267 | 350 |
| `0087` | 88 | Pācittiyapāḷi, Bhikkhunīvibhaṅga | 274 | 355 |
| `0109` | 110 | Mahāvaggapāḷi, Uposathakkhandhaka | 241 | 323 |

The public repository contains only the six images used by the live site: three
page images and their three thumbnails. The complete 232-image source corpus,
raw TIFF samples, derived analysis images, and full-image PDF are deliberately
excluded from the public repository.

## What the site does

The reader is a static, bilingual web application. No server-side recognition
runs while a visitor is reading. The computational work is done in advance and
serialized into `prototype-hires/data-*.js`.

On the site, a reader can:

- hover over the facsimile to identify a passage;
- click to pin a passage and zoom to its image geometry;
- move through passages with the left and right arrow keys;
- read Burmese-script and Roman Pāli with available English translation;
- inspect bilingual glossary entries and Dharma/Vinaya commentary;
- see a match-certainty grade for the alignment;
- switch between Burmese and English interfaces;
- use stele, dark, and light themes;
- pan, zoom, use a full-width layout, or switch among the three sample pages.

The browser overlays invisible passage regions on the scan. Each region is
stored in original image coordinates as `[x, y, width, height]`, converted to
percentages at render time, and therefore remains aligned while the image is
resized or zoomed. CSS blend modes tint the ink strokes rather than drawing
visible rectangular boxes over the page.

## “Image recognition” in this project

This is not direct OCR-to-translation and it is not a system that asks a
generative model to guess the page text. It is a hybrid recognition and
alignment pipeline:

```text
facsimile
  → physical line detection
  → low-confidence OCR clues
  → canonical-corpus location voting
  → visually verified anchors
  → line-to-text fit
  → sentence and translation matching
  → per-sentence image geometry
  → manual review and witness corrections
```

The distinction matters. Burmese OCR can find the page’s line structure, and
occasionally preserve enough glyph fragments to locate a phrase, but it is not
accurate enough to serve as the displayed transcription.

### 1. Source preparation and physical line detection

The three sample scans are 3898 × 5079 pixels. Each page is binarized at an ink
threshold of 128. A horizontal projection profile counts ink pixels by row.

The line detector:

1. analyzes rows 420–4560, excluding most page furniture;
2. uses an FFT of the row projection to estimate a 46–48-pixel line pitch;
3. chooses the phase that minimizes ink crossing candidate boundaries;
4. refines every boundary to the nearest local projection minimum within ±8
   pixels;
5. finds each line’s horizontal ink extent from the column projection.

The result is one source-image rectangle per physical line in
`hires-work/linegeom-*.json`:

```json
{"n": 3, "x": 544, "y": 526, "w": 2823, "h": 62}
```

This stage works substantially better than character recognition because the
page rhythm is regular even when individual Burmese glyphs are compressed,
smudged, or joined.

### 2. OCR as noisy matching material

Two OCR experiments informed the project:

- An initial full-page Tesseract 5 pilot used the official Burmese `mya` fast
  model with page segmentation mode 6. On scan `0010` it found 89 plausible
  lines and 722 word-like units, but mean confidence was only 18.5/100 and 94.3%
  of units scored below 50.
- The high-resolution pipeline runs Tesseract 5 `mya_best` on individual line
  crops with page segmentation mode 7. Mean word confidence is still only about
  29/100, and only about 2% of OCR character four-grams are correct.

Raw OCR is therefore never displayed as authoritative Pāli and never sent
directly to translation. It is used as a weak fingerprint: even badly corrupted
output can preserve a rare cluster of characters that helps locate the
corresponding area in a known text.

The early one-page test is preserved in `analysis/ocr-test/`.

### 3. Locating the page in the canonical corpus

The OCR clues are compared with the five Vinaya mūla books from the
Chaṭṭha Saṅgāyana/CSCD Myanmar XML corpus. During matching:

- `<note>` apparatus and variant sigla are removed;
- only Myanmar-block characters are retained;
- OCR and corpus text are compared through character five-gram voting.

A correct page location produces a concentrated, consecutive run of votes
across roughly 12,000–13,000 canonical characters. Isolated matches are usually
caused by recurrent Vinaya formulas and are ignored. The observed density is
approximately 150 canonical characters per lithograph line.

This step identifies the likely book and textual interval. It does not prove
that the stone and the CSCD text are identical.

### 4. Establishing visual anchors

The load-bearing evidence is a set of visually read anchors. Candidate lines
are assembled into labeled strips, normally using the left portion of eight
lines at a time. A distinctive beginning or continuation is read and searched
near the position predicted by the current fit.

Formulaic Vinaya prose creates a serious ambiguity: rebukes, anāpatti lists,
samanubhāsanā passages, and permutation clauses recur many times with almost
identical wording. An anchor is accepted only when at least one of the following
disambiguates it:

- a distinctive continuation or grammatical number;
- a plausible local rate, normally about 120–190 canonical characters per
  physical line;
- a fuller visual reading of the complete line;
- agreement with neighboring anchors and known rule order.

Every accepted anchor retains its evidence and reasoning in
`correlation/anchors-evidence.json`. Kuthodaw Piṭaka Digital Library
concordances add hard rule/section-to-stone-line anchors in
`correlation/kpdl-concordance.json`.

### 5. Fitting text offsets to physical lines

Each canonical text is flattened into a Myanmar-character stream. Anchors link
physical line numbers to positions in that stream. Between anchors, the system
uses piecewise-linear interpolation, weighted by the OCR-estimated amount of
text on each line.

The fitted result is stored in `hires-work/linespan-*.json`:

```json
{"line": 3, "flat0": 269575, "flat1": 269735}
```

This says that physical line 3 is currently assigned the half-open canonical
character range `[269575, 269735)`.

Measured behavior during the pilot:

- 2 anchors per page allowed drift of up to about 6 lines in difficult regions;
- 5–6 anchors reduced the typical error to about half a line, with a worst case
  around 2.5 lines;
- 12–15 anchors per page reduced the residual to roughly half a line except in
  declared textual-divergence zones.

Past roughly ±30 characters, more positional anchors often stop helping because
the remaining difference is recensional rather than geometric.

### 6. Building the sentence and translation layer

The Myanmar CSCD text is split at `။` sentence boundaries. It is paired with
Roman CSCD text from the same recension and paragraph order. Where sentence
counts do not align one-to-one, the pairing is proportional and remains subject
to review.

English is drawn from available SuttaCentral Bilara data, principally Bhikkhu
Brahmali’s Vinaya translation. Normalized Roman sentences are fuzzy-matched
with a `SequenceMatcher` threshold above 0.75. Unmatched formulaic sentences
remain explicitly untranslated rather than receiving generated filler.

Each sentence record can contain:

- `my`: Myanmar-script Pāli;
- `ro`: Roman Pāli;
- `en`: English translation, if matched;
- `sc`: a stable SuttaCentral segment identifier;
- `flat0` / `flat1`: canonical text offsets;
- `boxes`: one or more image-coordinate rectangles;
- `cert`: alignment grade `A`, `B`, or `C`;
- `gloss`: detected bilingual glossary entries;
- `rule`: the Vinaya rule or section used for the explanatory panel.

### 7. Turning sentence spans into image geometry

For every sentence, its canonical interval is intersected with the fitted
interval of every physical line it crosses. The vertical geometry comes directly
from the detected line rectangle. Horizontal start and end positions are
estimated from the sentence’s proportional character position within that
line’s fitted text.

A sentence that wraps across two lines therefore receives two boxes. The current
pilot contains 782 sentence records and 1,028 source-image regions.

The browser loads these records, builds one hover target per box, and links all
boxes belonging to the same sentence. Hover, click, arrow navigation, and
sidebar updates all operate on that sentence identifier.

### 8. Certainty grades

The public reader currently uses three alignment grades:

- **A — very high:** directly verified or within about two physical lines of a
  strong anchor;
- **B — high:** near a verified anchor, normally within about five lines;
- **C — moderate:** farther between anchors or inside a less stable interval.

The grades describe image-to-correlate positioning. They are not OCR confidence
scores and do not claim that the displayed CSCD wording is a diplomatic
transcription of the stone.

## Fifth-Council witness versus Sixth-Council correlate

The Kuthodaw stones preserve the Fifth Council recension associated with King
Mindon’s Mandalay project. The main machine-readable alignment spine used here
is the later Sixth Council CSCD text. Those witnesses are close, but not
identical.

Observed differences include:

- the stone writing out material where CSCD uses a peyyāla abbreviation;
- the stone abbreviating permutation series that CSCD expands;
- class nasal, vowel-length, consonant-doubling, sandhi, and orthographic
  differences;
- apparent “variants” that turn out to be anchors misplaced onto a repeated
  formula.

`correlation/witness-readings.json` records passages where the lithograph was
read directly to resolve or declare a divergence. KPDL’s line-numbered stone
facsimiles and contents concordances provide an independent witness and hard
stone-line anchors. The manual review tool presents the assigned canonical slice
beside the corresponding lithograph line and supports:

- ✓ match;
- ~ positional offset;
- ✗ textual divergence;
- ? illegible;
- notes, keyboard review, JSON export/import, and progress tracking.

The long-term correction strategy is documented in
`correlation/fifth-council-correction.md`: refit from concordance anchors,
review every line, witness-transcribe divergent regions, and preserve
stone-normalized display text as a separate layer rather than overwriting the
CSCD source.

## Repository map

| Path | Purpose |
| --- | --- |
| `prototype-hires/index.html` | Live reader application |
| `prototype-hires/data-*.js` | Precomputed page, sentence, translation, glossary, and geometry payloads |
| `prototype-hires/page-*.jpg` | Three public sample facsimiles |
| `prototype-hires/thumb-*.jpg` | Page-picker thumbnails |
| `prototype-hires/review.html` | Line-by-line manual review interface |
| `prototype-hires/review-data.js` | Generated review payload |
| `hires-work/linegeom-*.json` | Physical line rectangles |
| `hires-work/linespan-*.json` | Fitted canonical ranges per line |
| `hires-work/sentences-*.json` | Sentence and correlate records |
| `hires-work/build-review.py` | Rebuilds `review-data.js` from the alignment artifacts |
| `correlation/anchors-evidence.json` | Visual-anchor readings and reasoning |
| `correlation/kpdl-concordance.json` | KPDL rule/section-to-stone-line anchors |
| `correlation/witness-readings.json` | Direct witness readings and divergence records |
| `correlation/FLOWS.md` | Detailed pipeline notebook and measured alignment behavior |
| `ASSESSMENT_AND_PLAN.md` | Original corpus, OCR, correlate, and reader assessment |
| `transcripts/` | Sanitized Claude/Codex development-session exports |

## Run locally

The reader has no build step. Git LFS is required for the six public JPEGs.

```bash
git clone https://github.com/CPecaut/burma_tipitaka.git
cd burma_tipitaka
git lfs install
git lfs pull
python3 -m http.server 8000 --directory prototype-hires
```

Open [http://localhost:8000/](http://localhost:8000/).

To open the review interface, use
[http://localhost:8000/review.html](http://localhost:8000/review.html).

To rebuild the review payload after editing spans, sentences, geometry, or
concordance anchors:

```bash
python3 hires-work/build-review.py
```

The script uses only the Python standard library.

## Development transcripts

The project was built interactively with Codex and Claude Code. The relevant
session logs have been converted from local JSONL/session records into readable
plain text and sanitized for public release. They preserve the user/assistant
conversation while omitting direct tool calls, injected environment/plugin
boilerplate, and absolute local paths. A small number of agent-completion
summaries remain where they are part of the readable conversation.

1. [`20260710_initial-ocr-and-prototype_019f4c9c_codex.txt`](transcripts/20260710_initial-ocr-and-prototype_019f4c9c_codex.txt)  
   Initial corpus assessment, online-correlate research, OCR pilot, and
   one-passage prototype.
2. [`20260722_high-resolution-reader_b9d36372_claude.txt`](transcripts/20260722_high-resolution-reader_b9d36372_claude.txt)  
   High-resolution line segmentation, corpus matching, per-sentence geometry,
   three-page reader, interface development, and live-site deployment.
3. [`20260724_fifth-council-correction_0fa243aa_claude.txt`](transcripts/20260724_fifth-council-correction_0fa243aa_claude.txt)  
   Fifth-versus-Sixth-Council investigation, KPDL concordance work, and the
   manual line-review system.

These transcripts are provenance records, not polished technical
documentation. Some conclusions are revised by later sessions; the current
artifacts and the correction notes take precedence.

## Current limitations

- Only three sample pages are processed.
- The displayed Pāli is primarily an aligned CSCD correlate, not yet a complete
  diplomatic transcription of the Fifth Council stone witness.
- OCR is too inaccurate to be a reading text.
- Some English remains unmatched; fuzzy matches require editorial review.
- Sentence x-coordinates are proportional estimates within fitted line spans,
  not glyph-level segmentation.
- Certainty grades describe positional alignment, not textual identity.
- The public repository intentionally omits the full source-image corpus.

The next rigorous milestone is a complete line-review pass over all three sample
pages, followed by a refit using the KPDL concordance anchors and exported
review verdicts.

## Correlates and research sources

- [Kuthodaw Piṭaka Digital Library](https://kuthodawpitaka.org/)
- [Vipassana Research Institute Tipiṭaka](https://www.tipitaka.org/)
- [VipassanaTech Tipiṭaka XML](https://github.com/VipassanaTech/tipitaka-xml)
- [SuttaCentral](https://suttacentral.net/)
- [GRETIL Pāli Vinaya](https://gretil.sub.uni-goettingen.de/gretil/2_pali/1_tipit/1_vin/vin4s2ou.htm)
- Wiles, Clark, Ditrich, and Allon,
  [“The Pāli Tipiṭaka Recension Carved on the Kuthodaw Pagoda Stelae and Its Relation to Other Burmese Versions”](https://hasp.ub.uni-heidelberg.de/journals/jpts/article/view/27893)

## Image and text policy

This repository is a research prototype, not a distribution of the complete
facsimile corpus. Only images already used by the public Kuthodaw reader are
included. The canonical texts, translations, facsimiles, and external datasets
retain the rights and attribution conditions of their respective sources; their
presence as research correlates should not be read as a claim that the editions
are interchangeable.
