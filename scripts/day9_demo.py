"""Verify the local API over HTTP and save responses for both adaptive routes."""

import argparse
from io import BytesIO
import json
from pathlib import Path

import httpx2
from PIL import Image


def run(base_url: str, dataset: Path, output: Path, *, save_inputs: bool = False) -> None:
    validation = dataset / "validation"
    with Image.open(validation / "ledger-0002/ledger-0002-v1.png") as source:
        jpeg = BytesIO()
        source.save(jpeg, format="JPEG", quality=95)
    png = (validation / "ledger-0006/ledger-0006-v1.png").read_bytes()
    cases = (
        ("bypass", "JPEG", ("invoice.jpg", jpeg.getvalue(), "image/jpeg"), {"direct"}),
        ("re-ocr", "PNG", ("invoice.png", png, "image/png"), {"direct", "restored"}),
    )
    output.mkdir(parents=True, exist_ok=True)
    with httpx2.Client(base_url=base_url, timeout=30, trust_env=False) as client:
        health = client.get("/health").raise_for_status()
        if health.json() != {"status": "ok"}:
            raise RuntimeError("Unexpected health response")
        client.get("/docs").raise_for_status()
        for route, image_format, upload, candidates in cases:
            response = client.post("/api/v1/process", files={"file": upload})
            result = response.raise_for_status().json()
            if (
                result["route"] != route
                or result["image_format"] != image_format
                or result["page_box"] != [0, 0, 960, 840]
                or result["page_count"] != 1
                or set(result["candidates"]) != candidates
                or result["restoration_applied"] != (route == "re-ocr")
                or not result["text"].strip()
                or not result["words"]
            ):
                raise RuntimeError(f"Unexpected adaptive response for {route}")
            if route == "re-ocr" and (
                "ocr_disagreement" not in result["review_flags"] or not result["model_version"]
            ):
                raise RuntimeError("Restored result is missing the review flag or model version")
            path = output / f"adaptive-{route}.json"
            path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            if save_inputs:
                (output / f"adaptive-{route}{Path(upload[0]).suffix}").write_bytes(upload[1])
            print(f"HTTP {response.status_code}: {image_format} {route}, {len(candidates)} candidate(s)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--dataset", type=Path, default=Path("artifacts/day2"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/day9/demo"))
    parser.add_argument("--save-inputs", action="store_true")
    args = parser.parse_args()
    run(args.url, args.dataset, args.output, save_inputs=args.save_inputs)
