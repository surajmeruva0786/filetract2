# FileTract synthetic invoices

## Day 2 smoke dataset

The generator creates fictional English invoices with line-ordered text, text
span boxes in source pixels, and exact values for invoice number, date, vendor,
and total. It uses Pillow's bundled Aileron font and generated invoice content.
The fixture contains no customer documents. See the [font terms](https://dotcolon.net/fonts/aileron/).

| Split | Layout families | Source pages | Page pairs | Patch pairs |
| --- | ---: | ---: | ---: | ---: |
| Train | 8 | 40 | 80 | 320 |
| Validation | 2 | 30 | 30 | 0 |
| Test | 2 | 30 | 30 | 0 |

The table uses seed `1729` and the default counts. The generator assigns
layout families and source pages before producing variants or patches. Train
has two degraded variants per source. Validation and test each have one
variant per source, with ten pages per degradation severity. Keep test results
sealed until the benchmark configuration is frozen. Preserve the evaluation
seed and per-layout evaluation count when scaling the training set.

Each page is a 960 × 840 grayscale PNG. Each degraded image combines Gaussian
blur, additive Gaussian noise, smoothly varying illumination, and JPEG
compression. The JPEG pixels are decoded and stored as PNG. The transforms
keep page size and coordinates fixed. Training samples 128 × 128 windows
containing text and crops the same window from both images.

## Reproduce

Run from the repository root using the Day 1 Python environment.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dataset.txt
.venv\Scripts\python.exe -m ml.synthetic --seed 1729 --output artifacts/day2
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Pass a new or empty output directory to generate a second copy. The manifest
uses paths relative to that directory. Use the same Python and package versions
and platform for byte-for-byte comparison. JPEG implementation and font
rasterization can vary by platform.

## Day 2 verification

- A second full run with seed `1729` on Windows reproduced all 985 files byte
  for byte.
- The full manifests shared no layout families or source IDs across splits.
  All 320 patch pairs matched their parent page crops pixel for pixel.
- All three automated tests passed. Two training invoice pairs were visually
  checked against their reference transcripts. The local comparison is saved
  at `artifacts/day2-training-preview.png`.

## Files and intended use

- `dataset.json` records the dataset configuration, split counts, and manifest names.
- `<split>_pages.jsonl` has one entry per variant with clean and degraded paths,
  source and layout IDs, the shared ground truth path, and degradation parameters
  and seeds.
- `train_patches.jsonl` links each crop to its parent variant, source, layout,
  and pixel box, with a seed and paths to the paired patch images.
- Each `ground_truth.json` contains the full reference transcript, its
  constituent lines and spans, and invoice fields. Span and crop boxes use
  `[left, top, right, bottom]` coordinates with exclusive right and bottom edges.

The smoke dataset verifies data loading, alignment, and reproducibility and
provides clean references for the next OCR validation run. It uses one font
and two layout families per evaluation split. Its simulated degradation
supports conclusions about these test conditions. Real scans, other fonts and
languages, perspective distortions, and handwriting require separate evaluation.

## Day 4 training set

The larger run keeps seed `1729`, the same 40 training source invoices, and
the same 80 degraded training variants. It samples 25 aligned patch pairs
per variant for 2,000 pairs. The Day 4 validation and test manifests, images,
and ground truth matched their Day 2 counterparts byte for byte.

```powershell
.venv\Scripts\python.exe -m ml.synthetic --seed 1729 --patches-per-variant 25 --output artifacts/day4-dataset
```

Day 5 used all 30 pages in the original Day 2 validation manifest to score
the trained checkpoints. The test split remains reserved for the frozen
benchmark. See the [checkpoint validation results](BENCHMARKS.md#day-5-checkpoint-validation).

Day 6 reused those same 30 validation pages for routing and candidate
selection. The held-out evaluation follows the frozen configuration.
See the [adaptive routing results](BENCHMARKS.md#day-6-adaptive-routing).

Day 8 evaluated all 30 held-out pages from the `receipt` and `supply`
families with the frozen settings. Each severity contributed ten pages.
The locally archived test manifest is `artifacts/day8/test_pages.jsonl`.
[Held-out benchmark](BENCHMARKS.md#day-8-held-out-benchmark)

The v0.1.0 bundle includes the Day 2 dataset and its split manifests.
Use the included dataset for the API examples and held-out benchmark.
The generator remains available to reproduce it with seed `1729`.

## v0.2 real invoice benchmark

The local research benchmark used [RealKIE-FCC-Verified](https://huggingface.co/datasets/amazon-agi/RealKIE-FCC-Verified),
whose publisher lists CC BY-NC 4.0 and identifies the FCC source documents.
The full pinned source revision is `3252a67a9c9da82e168eae518da8c860027c0a67`.
The single-page comparison used rows 5, 6, 12, 14, 15, 36, 37, 40, 46, 51,
55, 58 and 62. The scan cohort used rows 4, 5, 8, 17, 18, 22, 27, 31, 42,
47 and 62. Each scored input was page zero in its source file. Rows 24 and 30
were supporting reports and excluded from the single-page comparison.

Input images, manually checked references, source PDFs, and per-invoice
results remain in the ignored local `artifacts/v02-fcc/` directory.
[Benchmark methods and results](BENCHMARKS.md#v02-field-extraction-on-real-fcc-invoices)
