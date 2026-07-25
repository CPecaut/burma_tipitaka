# Kuthodaw Vinaya lithographs: OCR, verification, and reader plan

## Corpus identification

- Local corpus: 232 JPEGs (`Tipitaka_Burma_0001.jpg`–`0232.jpg`), all 1414 × 1842 pixels, plus a ZIP copy.
- `0001` and `0232` are covers; `0002` and `0231` are blank. The working text corpus is therefore 228 page images.
- Provenance supplied with the images: a 1928 (Myanmar Era 1290) lithographic print reproduction of the Vinaya Piṭaka inscriptions at Kuthodaw Pagoda, commissioned by King Mindon and carved on marble in 1860–1868.
- The sampled text identifies the volume as **Pācittiya Pāḷi**, the second Vinaya book. Scan `0010`, printed page 11, contains Bhikkhu Pācittiya 6 (Dutiyasahaseyyasikkhāpada), the rule concerning lying down in the same sleeping place as a woman.

## Legibility and OCR assessment

### Human reading

The lithographs are materially easier to read than present-day photographs of weathered stone. Contrast is high, the page is nearly square to the camera, and the line pattern is stable. At 1414 × 1842 pixels, however, each of roughly 80–100 densely packed lines is only about 13–17 pixels high before enlargement. The scans are adequate for a Pāli/Burmese-script specialist working with zoom and a correlate text, but marginal for comfortable unaided reading.

Main visual risks:

1. Very small glyph bodies and tightly packed combining marks.
2. Burmese circular forms become ambiguous after JPEG compression.
3. Dark or broken strokes, especially in the right half of some pages.
4. No spaces at reliable word boundaries in the inscriptional Pāli.
5. Historical typeforms and Pāli orthography differ from modern Burmese OCR training data.

### Machine OCR pilot

Test page: `Tipitaka_Burma_0010.jpg`.

Engine: Tesseract 5 with the official `mya` fast model, page segmentation mode 6.

| Measure | Result |
|---|---:|
| Detected text lines | 89 |
| Detected word-like units | 722 |
| Mean word confidence | 18.5 / 100 |
| Median word confidence | 14.2 / 100 |
| Units below confidence 50 | 94.3% |
| Units below confidence 70 | 99.2% |

The engine finds approximately the correct number of lines, so layout detection is promising. Recognition is not: the first rule line is visibly present in the output, but letters, stacked signs, word boundaries, and punctuation are corrupted. Raw OCR is **not safe for translation** and should never be promoted directly to a reading text.

Practical rating:

- Human specialist legibility with zoom: **good (7/10)**.
- General-reader legibility at native page size: **poor (3/10)**.
- Off-the-shelf OCR: **unusable as a final transcription (1–2/10)**.
- Correlate-assisted line transcription: **feasible**, provided every line retains a witness-to-correlate alignment and human approval state.

The OCR artifacts are retained under `analysis/ocr-test/` for reproducibility.

## Extant digital correlates

1. **Kuthodaw Piṭaka Digital Library (KPDL)** — the closest physical correlate. Its [Pācittiya index](https://kuthodawpitaka.org/pacittiya/) maps Bhikkhu Pācittiya to slabs 017–029 and Bhikkhunī Pācittiya to slabs 030–037 and 043. Individual records such as [slab 017](https://kuthodawpitaka.org/017-pacittiya-01/) provide recto/verso images with numbered line ticks. This is the best source for slab/page and line anchoring.
2. **Vipassana Research Institute, Chaṭṭha Saṅgāyana text** — [tipitaka.org](https://www.tipitaka.org/) publishes the authenticated Sixth Council digital text and can display it in Myanmar or Roman script. This is the main searchable Burmese recension correlate.
3. **Tipitaka Pāḷi / CST search** — [tipitakapali.org](https://tipitakapali.org/) offers full-text search and aligned reading of the VRI-derived Chaṭṭha Saṅgāyana corpus.
4. **SuttaCentral** — segmented Pāli and scholarly English translations. For the prototype passage use [Bhikkhu Pācittiya 6, translated by Bhikkhu Brahmali](https://suttacentral.net/pli-tv-bu-vb-pc6/en/brahmali).
5. **GRETIL / PTS Roman edition** — [Vinaya Piṭaka, Suttavibhaṅga II](https://gretil.sub.uni-goettingen.de/gretil/2_pali/1_tipit/1_vin/vin4s2ou.htm) is useful as an independent Roman-script comparison, but it is not the same recension.
6. **Recension study** — Wiles, Clark, Ditrich, and Allon, [“The Pāli Tipiṭaka Recension Carved on the Kuthodaw Pagoda Stelae and Its Relation to Other Burmese Versions”](https://hasp.ub.uni-heidelberg.de/journals/jpts/article/view/27893), documents real differences among the Kuthodaw, printed Burmese, Sixth Council, and PTS witnesses. This is why CST/SuttaCentral must be labeled “correlate,” never silently substituted for the lithograph.

## Prototype passage

Scan `0010`, top lines; Bhikkhu Pācittiya 6:

> evañca pana, bhikkhave, imaṁ sikkhāpadaṁ uddiseyyātha—  
> “Yo pana bhikkhu mātugāmena sahaseyyaṁ kappeyya pācittiyan”ti.

Working translation for the prototype:

> “Monks, recite the training rule this way: If a monk shares a sleeping place with a woman, he commits an offense requiring confession.”

This passage is secure enough for a prototype because the OCR’s opening sequence, the visible scan, the CST/SuttaCentral segment, and the Vinaya rule number all converge. It should still be presented as a correlate-verified reading until the exact stone line is checked against KPDL.

Prototype selection geometry: the full first text line beneath printed page number 11 is bounded at approximately `x=190–1175, y=130–170` in the 1414×1842 source image. The viewer attaches its highlight to those image coordinates, identifies the corresponding canonical segment as `pli-tv-bu-vb-pc6:1.51.1`, and distinguishes low-confidence raw OCR from the correlate-assisted normalized reading.

## Side-by-side reader plan

### 1. Establish the witness map

- Preserve the 232-file sequence and hashes.
- Mark covers, blanks, printed page numbers, slab number, face (A/B), work, chapter/rule, and KPDL URL.
- Align the 228 printed pages to KPDL slabs 017–043; do not assume a fixed pages-per-slab ratio.

### 2. Segment before recognizing

- Deskew and crop only through reversible derivatives.
- Detect line baselines; store every line as coordinates in the full page.
- OCR each line separately in Burmese script.
- Retain raw OCR, model/version, confidence, and image coordinates.

### 3. Correlate-assisted transcription

- Search OCR fragments against CST Roman and Myanmar-script texts.
- Propose line-level matches using sequence alignment, not free generation.
- Store four explicit layers: `witness_reading`, `normalized_myanmar`, `roman_pali`, and `correlate_reading`.
- Record variants as variants; never “correct” the witness without an audit trail.

### 4. Translation and annotation

- Attach existing SuttaCentral translations by stable segment ID where available.
- Commission or draft new translations only for untranslated/variant passages.
- Support word-level Pāli morphology and dictionary links, plus notes tagged textual, linguistic, legal, historical, and translation.
- Every translation unit must cite the transcription revision it depends on.

### 5. Viewer behavior

- Three synchronized panes: facsimile, transcription, translation/notes.
- Hover/click links image line ↔ Burmese reading ↔ Roman segment ↔ translation.
- Toggle image enhancement, line boxes, Myanmar/Roman scripts, variants, and confidence.
- Visible badges: `raw OCR`, `correlate-matched`, `human-checked`, `critical-review`.
- Deep links such as `/pacittiya/scan/0010#line=1-2`.

### 6. Quality gates

- Build a 10-page stratified gold set (clean, faded, broken, marginal, recto/verso).
- Measure character error rate separately for Burmese glyph transcription and Roman Pāli normalization.
- Require two-pass review for low-confidence or variant-bearing lines.
- Publish only after 100% line coverage, zero unlinked translation units, and a generated variants report.

## Immediate next milestone

Create a 10-page pilot around scans `0007`–`0016`, align it to KPDL slab 017, and manually verify 100 consecutive lines. That is enough to choose between improving Burmese OCR, using CST-first alignment, or training a specialized model before scaling to all 228 text pages.
