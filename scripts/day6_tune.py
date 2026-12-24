"""Tune adaptive OCR on the paired Day 5 validation outputs."""

import argparse
from dataclasses import asdict
from itertools import product
import json
from pathlib import Path

from filetract.pipeline import fingerprint
from filetract.routing import AdaptivePolicy
from scripts.day3_ocr import aggregate


THRESHOLDS = (60, 65, 70, 75, 80, 85, 90, 92, 94, 96, 98, 100)
GAINS = (1, 3, 5, 8)
LENGTH_RATIOS = (0.70, 0.80, 0.90)
MAX_RESTORATION_RATE = 0.70


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def replay(policy: AdaptivePolicy, pairs: list[tuple[dict, dict]]) -> tuple[dict, list[dict]]:
    rows = []
    for direct, restored in pairs:
        routed = policy.needs_restoration(direct)
        selected, flags = policy.select(direct, restored) if routed else ("direct", [])
        candidate = restored if selected == "restored" else direct
        rows.append({
            **candidate,
            "elapsed_ms": direct["elapsed_ms"] + (restored["elapsed_ms"] if routed else 0),
            "restoration_applied": routed,
            "selected_candidate": selected,
            "review_flags": flags,
        })
    summary = {
        **aggregate(rows),
        "restoration_rate": sum(row["restoration_applied"] for row in rows) / len(rows),
        "restored_selected": sum(row["selected_candidate"] == "restored" for row in rows),
        "review_pages": sum(bool(row["review_flags"]) for row in rows),
    }
    return summary, rows


def run(day5: Path, manifest: Path, output: Path) -> dict:
    config = read_json(day5 / "config.json")
    selected = read_json(day5 / "selection.json")
    if fingerprint(manifest) != config["manifest_sha256"]:
        raise ValueError("Manifest does not match the Day 5 validation cohort")
    pages = [json.loads(line) for line in manifest.read_bytes().splitlines() if line.strip()]
    if any(page["split"] != "validation" for page in pages):
        raise ValueError("Tuning requires validation pages only")
    direct = read_json(day5 / "direct.json")["pages"]
    restored = read_json(day5 / f"epoch-{selected['epoch']:03d}.json")["pages"]
    for page, original, neural in zip(pages, direct, restored, strict=True):
        if (page["variant_id"] != original["variant_id"]
                or original["variant_id"] != neural["variant_id"]
                or original["error"] is not None or neural["error"] is not None):
            raise ValueError("Tuning requires aligned, successful paired OCR evaluations")
    pairs = list(zip(direct, restored, strict=True))
    grid = []
    for threshold, gain, ratio in product(THRESHOLDS, GAINS, LENGTH_RATIOS):
        policy = AdaptivePolicy(threshold, gain, ratio)
        scores, _ = replay(policy, pairs)
        grid.append({"policy": asdict(policy), "summary": scores})
    best = min(
        (trial for trial in grid if trial["summary"]["restoration_rate"] <= MAX_RESTORATION_RATE),
        key=lambda trial: (
            trial["summary"]["character_edits"], trial["summary"]["word_edits"],
            trial["summary"]["restoration_rate"], -trial["policy"]["min_confidence_gain"],
            -trial["policy"]["min_length_ratio"], trial["policy"]["threshold"],
        ),
    )
    _, rows = replay(AdaptivePolicy(**best["policy"]), pairs)
    result = {
        "validation_manifest_sha256": config["manifest_sha256"],
        "checkpoint_sha256": selected["sha256"],
        "max_restoration_rate": MAX_RESTORATION_RATE,
        "selected": best,
        "grid": grid,
        "pages": rows,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return best


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--day5", type=Path, default=Path("artifacts/day5"))
    parser.add_argument("--manifest", type=Path, default=Path("artifacts/day2/validation_pages.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/day6/tuning.json"))
    args = parser.parse_args()
    print(json.dumps(run(args.day5, args.manifest, args.output), indent=2))
