# FileTract 2.0

FileTract is a local document restoration and OCR research project. The
checkout has direct English OCR, a reproducible synthetic invoice dataset,
validation OCR baselines, and CPU tiled restoration using a selected U-Net checkpoint. See the
[project context](PROJECT_CONTEXT.md#26-ten-day-deadline-plan-for-filetract-v01)
for the sprint status.

## Browser workspace

Start the [local API](#day-7-local-api) and open
[the invoice workspace](http://127.0.0.1:8000/). Choose or drop a PNG or JPEG,
or load the included synthetic invoice with **Use sample**. Run OCR in any
of the four modes. Compare candidates after adaptive re-OCR, show word boxes
over the source image, and copy the transcript or download the full JSON.
The sample is available when the Day 2 synthetic data has been generated.
The workspace is served by FastAPI and needs no separate frontend build.

The **Invoice fields** panel shows the invoice number, invoice date, and
total from the selected OCR candidate. Select an evidence button to switch
to its OCR candidate and highlight the value on the source image. Review
flags mark missing or ambiguous values, candidate differences, low OCR
confidence, and recovery after empty direct OCR.

The processing response and JSON download include `invoice_fields`.
Each field carries a value or null, a currency when recognized, review
flags, and evidence with the OCR candidate, source text, and pixel box.
The extractor uses same-line labels. It expects invoice IDs containing a
digit, ISO or unambiguous numeric dates with four-digit years, and totals
with two decimals.
Check the original before relying on amounts. The real FCC scan pilot found
substantial gaps in field coverage. [v0.2 field benchmark](BENCHMARKS.md#v02-field-extraction-on-real-fcc-invoices)

## Clean Windows CPU setup

From the repository root, use 64-bit Python 3.11 and PowerShell. The exact
benchmarked model is bundled in the local v0.1 package at
`artifacts/day5/selected.pt`. For a source-only checkout, place the supplied
checkpoint there before running the pipeline. See the [release notes](RELEASE_NOTES.md).

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements-api.txt
.venv\Scripts\python.exe -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
if (-not (Test-Path .tessdata/eng.traineddata)) {
    New-Item -ItemType Directory -Force .tessdata | Out-Null
    Invoke-WebRequest https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/eng.traineddata -OutFile .tessdata/eng.traineddata
}
Get-FileHash -Algorithm SHA256 .tessdata/eng.traineddata,artifacts/day5/selected.pt
.venv\Scripts\python.exe -m pip check
```

Compare both hashes with `configs/day6.json`. The pipeline verifies them
before using the assets. Generate the synthetic dataset before running the
full suite and held-out benchmark.

```powershell
if (-not (Test-Path artifacts/day2/dataset.json)) {
    .venv\Scripts\python.exe -m ml.synthetic --seed 1729 --output artifacts/day2
}
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m scripts.day8_benchmark
```

Start the service with the [local API command](#day-7-local-api). From a
second terminal at the repository root, run the HTTP demo to verify both
adaptive routes and save their JSON responses.

```powershell
.venv\Scripts\python.exe -m scripts.day9_demo
```

The Day 9 rehearsal passed all 26 tests, reproduced the held-out OCR scores,
and returned HTTP 200 on both adaptive routes. Evidence is under
`artifacts/day9/`. [Benchmark reproduction](BENCHMARKS.md#day-9-clean-environment-reproduction)

## Day 1 setup on Windows

Run these commands from the repository root with 64-bit Python 3.11 and PowerShell.
The tested Windows wheel for `tesserocr` loads Tesseract in-process.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements-ocr.txt
.venv\Scripts\python.exe -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cu118
New-Item -ItemType Directory -Force .tessdata
Invoke-WebRequest https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/eng.traineddata -OutFile .tessdata/eng.traineddata
Get-FileHash .tessdata/eng.traineddata
```

The tested model's SHA-256 was
`7D4322BD2A7749724879683FC3912CB542F19906C83BCC1A52132556427170B2`.
For CPU-only setups, use `https://download.pytorch.org/whl/cpu` for the PyTorch
index and omit `--require-cuda` below. The standalone OCR command needs only
the OCR requirements and the English model.

```powershell
.venv\Scripts\python.exe -m scripts.day1_smoke --require-cuda
.venv\Scripts\python.exe -m filetract.ocr artifacts/day1/invoice.png
```

The smoke test generates a fictional invoice and saves the image and OCR JSON
under `artifacts/day1/`. The JSON includes the full OCR text, word boxes as
`[left, top, right, bottom]` in source pixels, Tesseract confidence on its
0–100 scale, and elapsed time from file decoding through OCR and word
extraction, including engine initialization. An empty result returns a null
mean confidence. Confidence scores are uncalibrated.

## Verification and repository audit

- Windows ran Python 3.11.9 on an Intel Xeon W-2133 and an NVIDIA Quadro P1000
  with 4 GiB VRAM, compute capability 6.1, and driver 581.80.
- PyTorch 2.7.1+cu118 passed a known-output convolution and gradient check on
  CPU and CUDA. Day 3 U-Net smoke measurements are in the [model card](MODEL_CARD.md).
- Tesseract 5.5.4 through tesserocr 2.13.0 matched the synthetic invoice's
  transcript with 15 valid word boxes, mean confidence 95.38, and 408.7 ms in
  one smoke run. A blank JPEG also returned empty text and words. The smoke
  timing covers one local run on a clean fixture.
- The checkout began with the project context and Git metadata. The original
  FileTract prototype was unavailable for reuse or comparison.

## Day 2 synthetic dataset

Day 2 is complete. The default run produces 320 paired training patches and
30 full pages each for validation and test, using disjoint layout families
and source invoices. The full dataset reproduced byte for byte on the tested
Windows environment. See the [dataset card](DATASET_CARD.md) for verification,
manifest fields, and limitations.

```powershell
.venv\Scripts\python.exe -m ml.synthetic --seed 1729 --output artifacts/day2
```

## Day 3 validation and training smoke run

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-benchmark.txt
.venv\Scripts\python.exe -m scripts.day3_ocr
.venv\Scripts\python.exe -m scripts.day3_train --device cuda
.venv\Scripts\python.exe -m scripts.day3_train --device cpu
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The [benchmark report](BENCHMARKS.md) records the direct and classical OCR
results on all 30 validation pages. The [model card](MODEL_CARD.md) records
U-Net smoke results, training measurements, and checkpoint locations.

## Day 4 training and full-page restoration

Generate the larger training set and start the CUDA run. Use a fresh output
directory for each dataset generation and training run.

```powershell
.venv\Scripts\python.exe -m ml.synthetic --seed 1729 --patches-per-variant 25 --output artifacts/day4-dataset
.venv\Scripts\python.exe -m scripts.train_restoration
```

Restore a training example on CPU. This command expects the completed
ten-epoch run and writes a separate grayscale PNG at the source dimensions.

```powershell
.venv\Scripts\python.exe -m scripts.restore_page artifacts/day4-dataset/train/consulting-0003/consulting-0003-v1.png --checkpoint artifacts/day4/training/epoch-010.pt --output artifacts/day4/restored-epoch-010.png
```

Run the automated checks with `.venv\Scripts\python.exe -m unittest discover -s tests -v`.

## Day 5 checkpoint selection

Epoch 10 led all ten checkpoints on the 30 validation invoices with 18.80%
CER and 36.79% WER. To repeat the sweep, pass a fresh `--output` directory
and point `scripts.day5_examples --validation` to that directory.

```powershell
.venv\Scripts\python.exe -m scripts.day5_validate
.venv\Scripts\python.exe -m scripts.day5_examples
```

The [benchmark report](BENCHMARKS.md#day-5-checkpoint-validation) records the
selection rule, accuracy, latency, and representative OCR changes. The runner
writes per-page outputs and the CPU-verified `selected.pt` under `artifacts/day5/`.

## Day 6 integrated pipeline

Run all four modes on one validation invoice and write their results as JSON.

```powershell
.venv\Scripts\python.exe -m filetract.pipeline artifacts/day2/validation/ledger-0006/ledger-0006-v1.png --mode all
```

Use `--mode direct`, `classical`, `always-restore`, or `adaptive` for a
single result. The output contains the chosen text, word and page boxes in
source pixels, OCR candidates, route, review flags, elapsed time, and model
checksum when restoration ran. The default configuration is
[`configs/day6.json`](configs/day6.json).

```powershell
.venv\Scripts\python.exe -m scripts.day6_tune
.venv\Scripts\python.exe -m scripts.day6_validate
```

The [Day 6 report](BENCHMARKS.md#day-6-adaptive-routing) records the policy
search, live validation results, and accuracy and latency trade-off.

## Day 7 local API

Install the API dependencies and start Uvicorn on localhost. Startup verifies
the OCR language data and loads the Day 5 checkpoint from the Day 6 configuration.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-api.txt
.venv\Scripts\python.exe -m uvicorn filetract.api:app --host 127.0.0.1 --port 8000
```

Open [interactive API docs](http://127.0.0.1:8000/docs) or send a multipart
upload from a second terminal.

```powershell
curl.exe --fail-with-body http://127.0.0.1:8000/health
curl.exe --fail-with-body -F "file=@artifacts/day2/validation/ledger-0006/ledger-0006-v1.png" -F "mode=adaptive" http://127.0.0.1:8000/api/v1/process
```

`POST /api/v1/process` accepts one `file` and an optional `mode`
(`direct`, `classical`, `always-restore`, or `adaptive`, the default).
The `200` JSON response includes the request's document ID, page count,
detected format, source-coordinate word and page boxes, both candidates
when adaptive re-OCR runs, the selected candidate, review flags, and
model and OCR versions. `elapsed_ms` measures pipeline work after upload
validation. The full field schema is available at `/openapi.json`.

| Limit | Default |
| --- | ---: |
| Uploaded image bytes | 5 MiB |
| Total multipart request bytes | 5 MiB + 64 KiB |
| Decoded image pixels | 4,000,000 |

Only decodable single-frame PNG and JPEG images are accepted. Format comes
from file contents. Malformed multipart returns `400`, oversized input
returns `413`, unsupported images return `415`, invalid or empty images
and invalid form values return `422`, and processing failures return `500`.
FastAPI's request-body limiter can return a plain-text `413`, while
endpoint errors include a JSON code and message.
[FastAPI request body limits](https://fastapi.tiangolo.com/advanced/request-body-limits/)

Multipart upload streams are closed after each request, including when they
spill to temporary disk storage or processing fails. The API does not persist
documents or log their OCR text. The local responses for both adaptive routes
are under `artifacts/day7/`. Run the suite with
`.venv\Scripts\python.exe -m unittest discover -s tests -v`.

## Day 8 held-out benchmark

Run the four modes on the 30 test invoices using the frozen Day 6 settings.
The benchmark uses the dataset from Day 2 and the selected weights from Day 5.

```powershell
.venv\Scripts\python.exe -m scripts.day8_benchmark
```

The runner writes configuration metadata, aggregate metrics, reference and
OCR text, edit counts, routing decisions, and per-page timings to
`artifacts/day8/test.json`. The report describes the measured trade-offs
and failure cases. [Day 8 held-out results](BENCHMARKS.md#day-8-held-out-benchmark)

## Dependencies and release questions

| Component | License or sample provenance |
| --- | --- |
| Tesseract and English model | Apache 2.0. [Engine](https://github.com/tesseract-ocr/tesseract/blob/main/LICENSE) · [Model](https://github.com/tesseract-ocr/tessdata_fast/blob/main/LICENSE) |
| tesserocr | MIT. [License](https://github.com/sirfz/tesserocr/blob/master/LICENSE) |
| Pillow | MIT-CMU per installed package metadata. [Project license](https://github.com/python-pillow/Pillow/blob/main/LICENSE) |
| PyTorch | BSD-3-Clause with third-party notices. [License](https://github.com/pytorch/pytorch/blob/v2.7.1/LICENSE) |
| NumPy (installed for later work) | BSD-3-Clause upstream. [License](https://numpy.org/doc/stable/license.html) |
| OpenCV headless | Apache 2.0 upstream. The wheel lists bundled component terms. [Licensing](https://pypi.org/project/opencv-python-headless/5.1.0.95/#licensing) |
| Smoke-test sample | Fictional invoice generated in code with Pillow's bundled Aileron font. [Font terms](https://dotcolon.net/fonts/aileron/) |

Before public release, confirm which prototype and adaptive OCR details can be
disclosed under the pending patent application, choose the project's license,
and review the notices and terms for any bundled binaries, assets, or models.
