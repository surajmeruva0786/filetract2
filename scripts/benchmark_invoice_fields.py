"""Measure field accuracy and review rates on a labeled local image manifest."""

import argparse
from collections import Counter
from dataclasses import asdict
from decimal import Decimal
import json
from pathlib import Path

from filetract.fields import FIELD_NAMES, extract_invoice_fields
from filetract.pipeline import DEFAULT_CONFIG, MODES, OcrPipeline, fingerprint


def field_metrics(rows: list[dict], name: str) -> dict:
    counts = Counter(
        correct=0, labeled=0, review=0, missing=0, unflagged_wrong=0, unflagged_labeled=0,
    )
    for row in rows:
        expected = row["reference"][name]
        field = row["fields"][name]
        value = field["value"]
        counts["review"] += field["review_required"]
        counts["missing"] += value is None
        if expected is None:
            continue
        counts["labeled"] += 1
        correct = value == expected
        if name == "total" and value is not None:
            correct = Decimal(value) == Decimal(expected)
        counts["correct"] += correct
        if not field["review_required"]:
            counts["unflagged_labeled"] += 1
            counts["unflagged_wrong"] += not correct
    return {
        **counts,
        "pages": len(rows),
        "exact_match": counts["correct"] / counts["labeled"] if counts["labeled"] else None,
        "review_rate": counts["review"] / len(rows),
    }


def run(manifest: Path, config: Path, mode: str) -> dict:
    records = [json.loads(line) for line in manifest.read_text(encoding="utf-8").splitlines()
               if line.strip()]
    if not records or len({row["id"] for row in records}) != len(records):
        raise ValueError("Manifest must contain at least one invoice and unique document IDs")
    for row in records:
        reference = row["reference"]
        if set(reference) != set(FIELD_NAMES) or any(
            value is not None and (not isinstance(value, str) or not value.strip())
            for value in reference.values()
        ):
            raise ValueError("References must have exactly three fields with nonempty strings or null")
    pipeline = OcrPipeline(config)
    pipeline.prepare(mode)
    rows = []
    for record in records:
        result = pipeline.process(manifest.parent / record["image"], mode)
        fields = extract_invoice_fields(
            result["candidates"], result["selected_candidate"], result["review_flags"],
        )
        rows.append({
            "id": record["id"],
            "reference": record["reference"],
            "route": result["route"],
            "fields": {name: asdict(field) for name, field in fields.items()},
        })
    return {
        "mode": mode,
        "manifest_sha256": fingerprint(manifest),
        "config_sha256": fingerprint(config),
        "pages": len(rows),
        "fields": {name: field_metrics(rows, name) for name in FIELD_NAMES},
        "rows": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--mode", choices=MODES, default="adaptive")
    parser.add_argument("--output", type=Path, default=Path("artifacts/v02-fcc/results.json"))
    args = parser.parse_args()
    report = run(args.manifest, args.config, args.mode)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["fields"], indent=2))
