"""Compare trained epochs on synthetic validation invoices and select a checkpoint."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import platform
import shutil
from time import perf_counter

import cv2
from tesserocr import tesseract_version
import torch

from filetract.metrics import error_counts
from filetract.ocr import recognize
from filetract.preprocessing import CLASSICAL_PRESET, classical
from filetract.tiling import restore_page
from ml.restoration import load_checkpoint
from scripts.day3_ocr import aggregate


TILING = {"tile_size": 128, "overlap": 32, "batch_size": 4}


def read_rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


def fingerprint(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def evaluate(dataset: Path, tessdata: Path, pages: list[dict], preprocess) -> dict:
    rows = []
    for page in pages:
        reference = page["reference"]
        start = perf_counter()
        error = None
        try:
            result = recognize(dataset / page["degraded_path"], tessdata, preprocess=preprocess)
            text = result["text"]
            elapsed = result["elapsed_ms"]
            confidence = result["mean_word_confidence"]
        except (OSError, RuntimeError, ValueError, cv2.error) as exc:
            text, confidence = "", None
            elapsed = (perf_counter() - start) * 1000
            error = f"{type(exc).__name__}: {exc}"
        rows.append({
            "variant_id": page["variant_id"],
            "layout_family": page["layout_family"],
            "severity": page["degradation"]["severity"],
            "text": text,
            "mean_word_confidence": confidence,
            "elapsed_ms": elapsed,
            "error": error,
            "counts": error_counts(reference, text),
        })
    return {"summary": aggregate(rows), "pages": rows}


def choose_checkpoint(candidates: list[dict]) -> dict:
    eligible = [candidate for candidate in candidates if candidate["summary"]["failures"] == 0]
    if not eligible:
        raise RuntimeError("No checkpoint completed OCR on every validation page")
    return min(eligible, key=lambda c: (c["summary"]["cer"], c["summary"]["wer"], c["epoch"]))


def run(dataset: Path, training: Path, tessdata: Path, output: Path, threads: int) -> dict:
    if threads < 1:
        raise ValueError("CPU threads must be positive")
    torch.set_num_threads(threads)
    cv2.setNumThreads(1)
    manifest = dataset / "validation_pages.jsonl"
    pages = read_rows(manifest)
    if not pages or any(row["split"] != "validation" for row in pages):
        raise ValueError("Expected a nonempty, validation-only manifest")
    if len({row["source_id"] for row in pages}) != len(pages):
        raise ValueError("Expected one validation variant per source invoice")
    for page in pages:
        truth = json.loads((dataset / page["ground_truth_path"]).read_text(encoding="utf-8"))
        if not truth["text"].split():
            raise ValueError(f"Empty reference for {page['variant_id']}")
        page["reference"] = truth["text"]

    trained = read_rows(training / "epochs.jsonl")
    if not trained or len({row["epoch"] for row in trained}) != len(trained):
        raise ValueError("Expected a training log with at least one checkpoint and unique epochs")
    for row in trained:
        if fingerprint(training / row["checkpoint"]) != row["checkpoint_sha256"]:
            raise ValueError(f"Checkpoint SHA-256 mismatch: {row['checkpoint']}")

    metadata = {
        "manifest": str(manifest),
        "manifest_sha256": fingerprint(manifest),
        "training_log": str(training / "epochs.jsonl"),
        "english_model_sha256": fingerprint(tessdata / "eng.traineddata"),
        "engine": tesseract_version().splitlines()[0],
        "engine_settings": {"language": "eng", "oem": "LSTM_ONLY", "psm": "AUTO"},
        "python": platform.python_version(),
        "torch": str(torch.__version__),
        "opencv": cv2.__version__,
        "cpu_threads": threads,
        "tiling": TILING,
        "classical_preset": CLASSICAL_PRESET,
    }
    output.mkdir(parents=True)
    write_json(output / "config.json", metadata)

    def record(name: str, preprocess) -> dict:
        result = evaluate(dataset, tessdata, pages, preprocess)
        write_json(output / f"{name}.json", result)
        summary = result["summary"]
        print(f"{name}: CER {summary['cer']:.2%}, WER {summary['wer']:.2%}, "
              f"median {summary['median_ms']:.0f} ms, failures {summary['failures']}", flush=True)
        return summary

    baselines = {"direct": record("direct", None), "classical": record("classical", classical)}
    candidates = []
    for row in sorted(trained, key=lambda entry: entry["epoch"]):
        path = training / row["checkpoint"]
        model = load_checkpoint(path)
        summary = record(path.stem, lambda image: restore_page(image, model, **TILING))
        candidates.append({
            "epoch": row["epoch"],
            "training_l1": row["mean_train_l1"],
            "checkpoint": str(path),
            "sha256": row["checkpoint_sha256"],
            "summary": summary,
        })
    best = choose_checkpoint(candidates)
    selected_path = output / "selected.pt"
    shutil.copyfile(best["checkpoint"], selected_path)
    if fingerprint(selected_path) != best["sha256"]:
        raise RuntimeError("Selected checkpoint copy failed checksum validation")
    sample = torch.linspace(0, 1, 128 * 128).reshape(1, 1, 128, 128)
    with torch.inference_mode():
        original = load_checkpoint(Path(best["checkpoint"]))(sample)
        reloaded = load_checkpoint(selected_path)(sample)
        torch.testing.assert_close(reloaded, original, rtol=0, atol=0)
        if reloaded.shape != sample.shape or not torch.isfinite(reloaded).all():
            raise RuntimeError("Selected checkpoint failed the CPU forward check")
    selection = {
        **best, "selected_checkpoint": str(selected_path), "cpu_reload_passed": True,
        "rule": "Zero execution failures, then lowest aggregate CER, WER, and epoch in that order",
    }
    write_json(output / "selection.json", selection)
    result = {"config": metadata, "baselines": baselines, "candidates": candidates,
              "selected": selection}
    write_json(output / "summary.json", result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("artifacts/day2"))
    parser.add_argument("--training", type=Path, default=Path("artifacts/day4/training"))
    parser.add_argument("--tessdata", type=Path, default=Path(".tessdata"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/day5"))
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    result = run(args.dataset, args.training, args.tessdata, args.output, args.threads)
    print(json.dumps(result["selected"], indent=2))
