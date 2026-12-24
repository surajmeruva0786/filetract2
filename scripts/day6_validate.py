"""Measure the frozen four-mode pipeline on the validation cohort."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import cv2

from filetract.metrics import error_counts
from filetract.pipeline import DEFAULT_CONFIG, MODES, OcrPipeline, fingerprint
from scripts.day3_ocr import aggregate


def run(dataset: Path, config_path: Path, output: Path) -> dict:
    pipeline = OcrPipeline(config_path)
    manifest = dataset / "validation_pages.jsonl"
    digest = fingerprint(manifest)
    if digest != pipeline.config["evaluation"]["validation_manifest_sha256"]:
        raise ValueError("Validation manifest does not match the frozen configuration")
    pages = [json.loads(line) for line in manifest.read_bytes().splitlines() if line.strip()]
    if not pages or any(page["split"] != "validation" for page in pages):
        raise ValueError("Expected a validation-only manifest")
    pipeline.prepare("always-restore")
    rows = {mode: [] for mode in MODES}
    for index, page in enumerate(pages):
        truth = json.loads((dataset / page["ground_truth_path"]).read_text(encoding="utf-8"))
        # Rotate order so each mode runs in different positions across the cohort.
        offset = index % len(MODES)
        for mode in (*MODES[offset:], *MODES[:offset]):
            start = perf_counter()
            error = None
            try:
                result = pipeline.process(dataset / page["degraded_path"], mode)
            except (OSError, ValueError, RuntimeError, cv2.error) as exc:
                result = {
                    "text": "", "elapsed_ms": (perf_counter() - start) * 1000,
                    "route": None, "restoration_applied": None, "selected_candidate": None,
                    "review_flags": [],
                }
                error = f"{type(exc).__name__}: {exc}"
            rows[mode].append({
                **{key: result[key] for key in (
                    "text", "elapsed_ms", "route", "restoration_applied",
                    "selected_candidate", "review_flags",
                )},
                "variant_id": page["variant_id"],
                "error": error,
                "counts": error_counts(truth["text"], result["text"]),
            })
    modes = {
        mode: {
            **aggregate(results),
            "restored_pages": sum(row["restoration_applied"] is True for row in results),
            "review_pages": sum(bool(row["review_flags"]) for row in results),
        }
        for mode, results in rows.items()
    }
    report = {
        "config_sha256": fingerprint(config_path),
        "manifest_sha256": digest,
        "modes": modes,
        "pages": rows,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(modes, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("artifacts/day2"))
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--output", type=Path, default=Path("artifacts/day6/validation.json"))
    args = parser.parse_args()
    run(args.dataset, args.config, args.output)
