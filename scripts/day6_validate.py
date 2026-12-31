"""Measure the frozen four-mode pipeline on the validation cohort."""

import argparse
import json
from pathlib import Path
import platform
from time import perf_counter

import cv2
import torch

from filetract.metrics import error_counts
from filetract.pipeline import DEFAULT_CONFIG, MODES, OcrPipeline, fingerprint
from scripts.day3_ocr import aggregate


def run(dataset: Path, config_path: Path, output: Path, *, split: str = "validation") -> dict:
    if split not in ("validation", "test"):
        raise ValueError("Expected validation or test split")
    pipeline = OcrPipeline(config_path)
    manifest = dataset / f"{split}_pages.jsonl"
    digest = fingerprint(manifest)
    if split == "validation" and digest != pipeline.config["evaluation"]["validation_manifest_sha256"]:
        raise ValueError("Validation manifest does not match the frozen configuration")
    pages = [json.loads(line) for line in manifest.read_bytes().splitlines() if line.strip()]
    if not pages or any(page["split"] != split for page in pages):
        raise ValueError(f"Expected a nonempty {split}-only manifest")
    if len({page["source_id"] for page in pages}) != len(pages):
        raise ValueError("Expected one variant per source invoice")
    pipeline.prepare("always-restore")
    rows = {mode: [] for mode in MODES}
    for index, page in enumerate(pages):
        truth = json.loads((dataset / page["ground_truth_path"]).read_text(encoding="utf-8"))
        if not truth["text"].split():
            raise ValueError(f"Empty reference for {page['variant_id']}")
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
                "layout_family": page["layout_family"],
                "severity": page["degradation"]["severity"],
                "reference": truth["text"],
                "error": error,
                "counts": error_counts(truth["text"], result["text"]),
            })
    modes = {
        mode: {
            **aggregate(results),
            "restored_pages": sum(row["restoration_applied"] is True for row in results),
            "restoration_rate": sum(row["restoration_applied"] is True for row in results) / len(results),
            "review_pages": sum(bool(row["review_flags"]) for row in results),
        }
        for mode, results in rows.items()
    }
    report = {
        "split": split,
        "manifest": str(manifest),
        "config_sha256": fingerprint(config_path),
        "manifest_sha256": digest,
        "config": pipeline.config,
        "environment": {
            "platform": platform.platform(),
            "processor": platform.processor(),
            "python": platform.python_version(),
            "torch": str(torch.__version__),
            "device": "cpu",
        },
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
