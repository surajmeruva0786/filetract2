# FileTract v0.1.0 local release

FileTract processes single-frame English invoice images on CPU. It offers
direct Tesseract OCR, classical OpenCV preprocessing, U-Net restoration on
every page, and confidence-based adaptive restoration. The API provides OCR
text, word boxes, candidate transcripts, review flags, and version metadata.

## Bundle contents

| Path | Contents |
| --- | --- |
| `artifacts/day5/selected.pt` | CPU-loadable epoch-10 checkpoint |
| `.tessdata/eng.traineddata` | English Tesseract weights |
| `SHA256SUMS.txt` | SHA-256 checksums for both model assets |
| `artifacts/day2/` | Seeded synthetic dataset and all split manifests |
| `artifacts/day8/` | Held-out benchmark, manifest, and failure case transcripts |
| `artifacts/day9/` | Fresh-install test log, package versions, and benchmark reproduction |
| `artifacts/day10/` | Final smoke checks, benchmark, and paired demo uploads and responses |

Unzip the local archive and follow the Windows CPU setup steps in the
[README](README.md#clean-windows-cpu-setup). The bundle uses Python 3.11 and
requires installation of the listed Python dependencies. The weights and
synthetic dataset are included.

## Demo and benchmark

Start Uvicorn on localhost using the README command. Submit one of the bundled
images to see the corresponding route.

```powershell
curl.exe --fail-with-body -F "file=@artifacts/day10/demo/adaptive-bypass.jpg" http://127.0.0.1:8000/api/v1/process
curl.exe --fail-with-body -F "file=@artifacts/day10/demo/adaptive-re-ocr.png" http://127.0.0.1:8000/api/v1/process
```

The JSON examples in the same folder show both routes and a blank page that
requires review. Run `.venv\Scripts\python.exe -m scripts.day8_benchmark` to
reproduce the frozen four-mode evaluation from the bundled dataset. See the
[benchmark report](BENCHMARKS.md#day-8-held-out-benchmark) for accuracy,
timing, and representative failures.

## Scope and release status

The benchmark covers 30 synthetic invoices from two held-out layout
families. Real scans, additional layouts, and broader document types remain
unverified. Recognition and restoration can corrupt amounts or miss
sections. Review source evidence before relying on extracted values.
Use the API on localhost for this release.

The archive is for local or private use. Public distribution of the bundle
remains subject to project licensing and patent-related disclosure review.
See the [dependency and asset notes](README.md#dependencies-and-release-questions).
