"""Compare direct and fixed classical OCR on the validation manifest."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import platform
from statistics import median, quantiles
from time import perf_counter

import cv2
from tesserocr import tesseract_version

from filetract.metrics import error_counts
from filetract.ocr import recognize
from filetract.preprocessing import CLASSICAL_PRESET, classical


def aggregate(rows: list[dict]) -> dict:
    if not rows:
        raise ValueError("The validation manifest is empty")
    counts = Counter()
    for row in rows:
        counts.update(row["counts"])
    elapsed = [row["elapsed_ms"] for row in rows]
    return {
        **counts,
        "pages": len(rows),
        "failures": sum(row["error"] is not None for row in rows),
        "empty_outputs": sum(not row["text"] for row in rows),
        "cer": counts["character_edits"] / counts["reference_characters"],
        "wer": counts["word_edits"] / counts["reference_words"],
        "median_ms": median(elapsed),
        "p95_ms": quantiles(elapsed, n=20, method="inclusive")[-1] if len(elapsed) > 1 else elapsed[0],
    }


def run(dataset: Path, tessdata: Path, output: Path) -> dict:
    manifest = dataset / "validation_pages.jsonl"
    manifest_bytes = manifest.read_bytes()
    pages = [json.loads(line) for line in manifest_bytes.splitlines() if line.strip()]
    if any(page["split"] != "validation" for page in pages):
        raise ValueError("Day 3 benchmark requires validation pages only")
    model_sha256 = sha256((tessdata / "eng.traineddata").read_bytes()).hexdigest()
    cv2.setNumThreads(1)
    rows = {"direct": [], "classical": []}
    for index, page in enumerate(pages):
        truth = json.loads((dataset / page["ground_truth_path"]).read_text(encoding="utf-8"))
        reference = truth["text"]
        if not reference.split():
            raise ValueError(f"Missing reference text for {page['variant_id']}")
        # Alternate arm order so engine startup and caching do not favor one arm.
        modes = [("direct", None), ("classical", classical)]
        if index % 2:
            modes.reverse()
        for name, preprocess in modes:
            start = perf_counter()
            error = None
            try:
                result = recognize(dataset / page["degraded_path"], tessdata, preprocess=preprocess)
                text, elapsed = result["text"], result["elapsed_ms"]
                confidence = result["mean_word_confidence"]
            except (OSError, RuntimeError, ValueError, cv2.error) as exc:
                text, confidence = "", None
                elapsed = (perf_counter() - start) * 1000
                error = f"{type(exc).__name__}: {exc}"
            rows[name].append({
                "variant_id": page["variant_id"],
                "layout_family": page["layout_family"],
                "severity": page["degradation"]["severity"],
                "text": text,
                "mean_word_confidence": confidence,
                "elapsed_ms": elapsed,
                "error": error,
                "counts": error_counts(reference, text),
            })
    report = {
        "manifest": str(manifest),
        "manifest_sha256": sha256(manifest_bytes).hexdigest(),
        "english_model_sha256": model_sha256,
        "python": platform.python_version(),
        "engine": tesseract_version().splitlines()[0],
        "engine_settings": {"language": "eng", "oem": "LSTM_ONLY", "psm": "AUTO"},
        "opencv": cv2.__version__,
        "classical_preset": CLASSICAL_PRESET,
        "modes": {name: aggregate(results) for name, results in rows.items()},
        "pages": rows,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("artifacts/day2"))
    parser.add_argument("--tessdata", type=Path, default=Path(".tessdata"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/day3/ocr.json"))
    args = parser.parse_args()
    print(json.dumps(run(args.dataset, args.tessdata, args.output)["modes"], indent=2))
