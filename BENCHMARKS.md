# FileTract benchmarks

## Day 3 OCR validation

Both arms ran on the same 30 degraded Day 2 validation invoices from the
`ledger` and `retail` layout families. Each severity contributed ten pages.
Tesseract 5.5.4 used English, LSTM-only recognition, and automatic page
segmentation in both arms. The classical preset uses grayscale, median filtering
with a 3 × 3 kernel, division by a Gaussian background estimate with sigma 15,
and Otsu thresholding. OpenCV ran on one thread.

| Mode | CER | WER | Median | P95 | Empty OCR |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 57.87% | 67.55% | 258 ms | 344 ms | 7/30 |
| Classical | 47.49% | 74.30% | 297 ms | 338 ms | 0/30 |

CER and WER divide summed edit counts by summed reference lengths after
collapsing whitespace and preserving case. Empty output counts as deletion
of the full reference. The runner also counts execution failures as empty
output and records their errors. Both arms had zero execution failures.
Latency includes decoding, preprocessing where applicable, Tesseract startup,
recognition, and word extraction. Arms alternate order by page.

The preset lowered CER most on severe pages, from 87.0% to 49.1%.
On `ledger-0003-v1`, direct OCR returned an empty transcript and classical
OCR recovered some of the invoice text. On `retail-0008-v1`, direct OCR
matched the reference and classical OCR grouped items in columns, omitting
or misrecognizing some tokens. Row-order ground truth penalizes table
reordering as well as recognition errors. Results apply to this synthetic
validation cohort. The test manifest remains reserved for the frozen benchmark.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-benchmark.txt
.venv\Scripts\python.exe -m scripts.day3_ocr
```

The runner stores per-page outputs, error counts, timing, engine settings,
and input fingerprints in `artifacts/day3/ocr.json`.

## Day 5 checkpoint validation

The sweep runs both baselines and all ten Day 4 checkpoints on the same 30
synthetic validation invoices. Each neural arm applies tiled restoration to
every page, then uses the same Tesseract engine, English weights, segmentation,
and scoring rules as the baselines. Each checkpoint is loaded on CPU before
measuring individual pages. Latency includes decoding, restoration where
applicable, Tesseract startup, recognition, and word extraction. The run uses
four PyTorch CPU threads and one OpenCV thread.

Selection first requires zero execution failures across validation pages.
Among eligible checkpoints, rank by aggregate CER, then WER if tied,
then earlier epoch if both metrics tie. Training loss and runtime are
reported for context. The test split remains reserved for the final benchmark.

| Mode | CER | WER | Median | P95 | Empty OCR |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 57.87% | 67.55% | 255 ms | 340 ms | 7 |
| Classical | 47.49% | 74.30% | 303 ms | 343 ms | 0 |
| Epoch 1 | 33.15% | 47.15% | 900 ms | 1,131 ms | 0 |
| Epoch 2 | 30.59% | 47.79% | 874 ms | 942 ms | 0 |
| Epoch 3 | 30.82% | 48.51% | 892 ms | 1,026 ms | 0 |
| Epoch 4 | 33.58% | 50.52% | 865 ms | 909 ms | 0 |
| Epoch 5 | 30.12% | 46.43% | 871 ms | 933 ms | 0 |
| Epoch 6 | 35.58% | 51.41% | 879 ms | 933 ms | 0 |
| Epoch 7 | 25.00% | 41.04% | 893 ms | 1,131 ms | 0 |
| Epoch 8 | 20.82% | 37.03% | 907 ms | 955 ms | 0 |
| Epoch 9 | 32.82% | 50.92% | 882 ms | 945 ms | 0 |
| **Epoch 10 (selected)** | **18.80%** | **36.79%** | **898 ms** | **976 ms** | **0** |

All arms completed without execution failures. Epoch 10 won on both accuracy
metrics. It reduced character edits on 24 pages and increased them on six
compared with direct OCR. The largest aggregate CER gain was on severe pages,
where CER fell from 86.98% to 25.86%. Restoring every page took about 3.5 times
the direct OCR median. These are synthetic validation results from two layout
families.

### Paired examples

- `retail-0012-v1` had the largest CER gain. Direct OCR was empty, and
  restored OCR recovered the invoice number and total. Some line amounts
  remained wrong, including `59.00` read as `69.00`.
- `ledger-0002-v1` had the largest CER regression. Direct OCR had one
  character edit. The restored OCR output misread much of the first line-item
  row and included stray marks around the table borders.
- `retail-0008-v1` matched the reference with direct OCR. The restored OCR
  output read `Invoice` as `Involce` and inserted punctuation into several
  rows.

The reports, timings, and metadata are in `artifacts/day5/summary.json`
and the per-arm JSON files. The `examples/` subdirectory contains three
image comparisons and their reference, direct, and restored transcripts.

## Day 6 adaptive routing

The tuning replay used the paired direct and epoch-10 OCR outputs from all
30 validation invoices. It crossed 12 thresholds (60, 65, 70, 75, 80, 85,
90, 92, 94, 96, 98, and 100) with gains of 1, 3, 5, or 8 confidence points
and minimum length ratios of 0.70, 0.80, or 0.90. I capped eligible
policies at 70% of validation pages routed to restoration to preserve
bypass. The ranking uses fewer character edits, fewer word edits, fewer
restorations, larger minimum confidence gain, larger minimum length ratio,
and lower threshold in that order.

The selected policy routes empty OCR, missing confidence, or confidence
below 80 to restoration. For two nonempty transcripts that differ after
whitespace normalization, it accepts the restored text if confidence
rises by at least eight points and the shorter transcript has at least
90% of the longer one's character length. It flags the disagreement
whichever candidate wins. It flags a successful rescue of empty direct
OCR and retains both candidates. Confidence is a Tesseract score.

The live run reproduced the replay's adaptive selections and scores. All
four modes ran successfully with the same OCR settings and the CPU model
preloaded. Mode order rotated by page.

| Mode | CER | WER | Median CPU | P95 CPU | Restored | Empty OCR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 57.87% | 67.55% | 254 ms | 304 ms | 0/30 | 7 |
| Classical | 47.49% | 74.30% | 290 ms | 324 ms | 0/30 | 0 |
| Always restore | 18.80% | 36.79% | 1,051 ms | 1,162 ms | 30/30 | 0 |
| Adaptive | 39.55% | 55.26% | 272 ms | 1,239 ms | 8/30 | 0 |

Adaptive bypassed 22 pages and flagged eight for review. Seven were
rescues of empty direct OCR and one was a disagreement between two
nonempty transcripts. The adaptive tail includes both direct OCR and
restored OCR. Always restore yielded the lowest error on this cohort.
A threshold of 94 with the best observed guards at that threshold reached
38.25% CER in replay and routed 24 of 30 pages. It exceeded the routing budget.
The validation results cover two synthetic layout families.

The tuning grid and live per-page scores are in `artifacts/day6/tuning.json`
and `artifacts/day6/validation.json`. The
[frozen configuration](configs/day6.json) records the model and OCR weight
fingerprints, preprocessing, tiling, confidence policy, and scoring protocol
for the held-out benchmark.

## Day 8 held-out benchmark

All four modes ran on the same 30 synthetic invoices from the held-out
`receipt` and `supply` families, with ten pages at each degradation severity.
The run used the frozen Day 6 configuration and the epoch-10 checkpoint on
the Intel Xeon W-2133 with four PyTorch threads and one OpenCV thread. The CPU
model was preloaded and mode order rotated by page. Latency measures pipeline
time from decoding through OCR, including both passes on adaptive re-OCR.
CER and WER use summed edit counts over summed reference lengths. The
reference contains 7,166 characters and 1,095 words after whitespace collapse.

| Mode | CER | WER | Median CPU | P95 CPU | Neural restoration | Empty OCR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 53.29% | 59.09% | 252 ms | 292 ms | 0% (0/30) | 9 |
| Classical | 30.77% | 56.53% | 281 ms | 397 ms | 0% (0/30) | 0 |
| Always restore | 13.66% | 24.47% | 1,084 ms | 1,479 ms | 100% (30/30) | 0 |
| Adaptive | 29.50% | 40.27% | 269 ms | 1,294 ms | 30% (9/30) | 0 |

All 120 evaluations completed without execution errors. Always restore
achieved the lowest CER and WER. Its character edit count fell on 24 pages
relative to direct OCR, tied on one, and rose on five. Adaptive bypassed
21 pages. Its nine restorations were all rescues of empty direct OCR and
all nine were flagged for review. The adaptive median was close to direct
OCR, while its P95 includes a second OCR pass on routed pages.

### Failure inspection

- On `receipt-0003-v1`, direct OCR was empty. Adaptive recovered the invoice
  number and total and reduced character edits from 229 to 25. It still
  misread the line amount `157.50` as `167.50`.
- On `receipt-0008-v1`, always restoring raised character edits from 57
  to 98. The restored OCR read `151.25` as `181.25` and split the table
  text into more blocks. Adaptive bypassed restoration and kept the direct result.
- On `supply-0015-v1`, direct OCR returned part of the amounts column and
  the total. Adaptive bypassed the page and kept 220 character edits.
  Always restoring recovered most of the page and cut that count to 19.
  This case shows how word confidence can miss incomplete coverage.

These results cover simulated degradation and two test layout families.
Real scans and additional layouts remain to be evaluated. The full report,
manifest copy, and case transcripts are in `artifacts/day8/test.json`,
`artifacts/day8/test_pages.jsonl`, and `artifacts/day8/failure-cases.json`.
Reproduce with `.venv\Scripts\python.exe -m scripts.day8_benchmark`.

## Day 9 clean-environment reproduction

A fresh Windows Python 3.11.9 environment with PyTorch 2.7.1+cpu and a
regenerated dataset reproduced all 120 Day 8 transcripts, edit counts,
routing decisions, and review flags. The configuration and test manifest
fingerprints matched. The reproduction measured the following latency.

| Mode | Median CPU | P95 CPU |
| --- | ---: | ---: |
| Direct | 240 ms | 292 ms |
| Classical | 279 ms | 340 ms |
| Always restore | 981 ms | 1,130 ms |
| Adaptive | 266 ms | 1,261 ms |

The fresh environment and original benchmark used different PyTorch builds.
These timings describe individual runs and do not isolate the effect of the
build. The rerun report is `artifacts/day9/test.json`, and installed package
versions are in `artifacts/day9/packages.txt`.

## Day 10 packaged verification

The staged v0.1.0 bundle reproduced all 120 Day 8 OCR transcripts, edit
counts, and routing decisions using the bundled dataset and frozen weights
in the Day 9 CPU environment. The final run is stored inside the bundle
at `artifacts/day10/test.json`.
