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
