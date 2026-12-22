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
