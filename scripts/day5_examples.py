"""Export validation pages illustrating OCR gains and regressions."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import torch

from filetract.tiling import restore_page
from ml.restoration import load_checkpoint
from scripts.day5_validate import fingerprint, read_rows, write_json


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def change(before: dict, after: dict, field: str) -> float:
    count, length = {"cer": ("character_edits", "reference_characters"),
                     "wer": ("word_edits", "reference_words")}[field]
    return (after["counts"][count] - before["counts"][count]) / before["counts"][length]


def export(validation: Path, dataset: Path) -> None:
    selection = load_json(validation / "selection.json")
    config = load_json(validation / "config.json")
    manifest = dataset / "validation_pages.jsonl"
    if fingerprint(manifest) != config["manifest_sha256"]:
        raise ValueError("Example dataset does not match the evaluated validation manifest")
    by_id = {page["variant_id"]: page for page in read_rows(manifest)}
    if any(page["split"] != "validation" for page in by_id.values()):
        raise ValueError("Expected validation-only examples")
    direct = load_json(validation / "direct.json")["pages"]
    neural = load_json(validation / f"epoch-{selection['epoch']:03d}.json")["pages"]
    pairs = list(zip(direct, neural, strict=True))
    if any(before["variant_id"] != after["variant_id"] for before, after in pairs):
        raise ValueError("Validation pages must align between OCR reports")

    cer_gain = min(pairs, key=lambda pair: change(*pair, "cer"))
    cer_regression = max(pairs, key=lambda pair: change(*pair, "cer"))
    cases = [
        ("largest-cer-gain", cer_gain, change(*cer_gain, "cer") < 0),
        ("largest-cer-regression", cer_regression, change(*cer_regression, "cer") > 0),
    ]
    seen = {pair[0]["variant_id"] for _, pair, include in cases if include}
    remaining = (pair for pair in pairs if pair[0]["variant_id"] not in seen)
    wer_regression = max(remaining, key=lambda pair: change(*pair, "wer"), default=None)
    if wer_regression is not None and change(*wer_regression, "wer") > 0:
        cases.append(("largest-wer-regression", wer_regression, True))
    output = validation / "examples"
    output.mkdir(exist_ok=True)
    torch.set_num_threads(config["cpu_threads"])
    checkpoint = Path(selection["selected_checkpoint"])
    if fingerprint(checkpoint) != selection["sha256"]:
        raise ValueError("Example checkpoint does not match the selected weights")
    model = load_checkpoint(checkpoint)
    font = ImageFont.load_default(20)
    details = {}
    for name, (before, after), include in cases:
        if not include:
            continue
        page = by_id[before["variant_id"]]
        with Image.open(dataset / page["degraded_path"]) as degraded:
            with Image.open(dataset / page["clean_path"]) as clean:
                with restore_page(degraded, model, **config["tiling"]) as restored:
                    sheet = Image.new("RGB", (1500, 486), "white")
                    draw = ImageDraw.Draw(sheet)
                    panels = (("Degraded", degraded), ("Restored", restored), ("Clean reference", clean))
                    for index, (label, panel) in enumerate(panels):
                        x = 10 + index * 500
                        draw.text((x, 10), label, font=font, fill="black")
                        sheet.paste(panel.resize((480, 420), Image.Resampling.LANCZOS), (x, 42))
                    sheet.save(output / f"{name}.png")
        truth = load_json(dataset / page["ground_truth_path"])
        details[name] = {
            "variant_id": page["variant_id"],
            "severity": page["degradation"]["severity"],
            "reference_text": truth["text"],
            "reference_fields": truth["fields"],
            "cer_difference": change(before, after, "cer"),
            "wer_difference": change(before, after, "wer"),
            "direct": before,
            "restored": after,
        }
    write_json(output / "examples.json", details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validation", type=Path, default=Path("artifacts/day5"))
    parser.add_argument("--dataset", type=Path, default=Path("artifacts/day2"))
    args = parser.parse_args()
    export(args.validation, args.dataset)
