"""Shared OCR pipeline for direct, classical, always-restore, and adaptive modes."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter
from typing import BinaryIO, Literal, get_args

import cv2
from tesserocr import tesseract_version
import torch

from filetract.ocr import OCR_SETTINGS, recognize
from filetract.preprocessing import CLASSICAL_PRESET, classical
from filetract.routing import AdaptivePolicy
from filetract.tiling import restore_page
from ml.restoration import load_checkpoint


Mode = Literal["direct", "classical", "always-restore", "adaptive"]
MODES = get_args(Mode)
DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "configs" / "day6.json"


def fingerprint(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


class OcrPipeline:
    def __init__(self, config_path: Path = DEFAULT_CONFIG):
        self.config = json.loads(config_path.read_text(encoding="utf-8"))
        config = self.config
        if config["schema_version"] != 1:
            raise ValueError("Unsupported pipeline configuration")
        if config["classical_preset"] != CLASSICAL_PRESET:
            raise ValueError("Configured classical preprocessing does not match this pipeline")
        if config["opencv_version"] != cv2.__version__:
            raise ValueError("Configured OpenCV version does not match the installation")
        if config["ocr"]["engine"] != tesseract_version().splitlines()[0]:
            raise ValueError("Configured Tesseract version does not match the installed engine")
        if any(config["ocr"][key] != value for key, value in OCR_SETTINGS.items()):
            raise ValueError("Configured Tesseract settings do not match this pipeline")
        self.tessdata = (config_path.parent / config["ocr"]["tessdata"]).resolve()
        if fingerprint(self.tessdata / "eng.traineddata") != config["ocr"]["english_model_sha256"]:
            raise ValueError("English OCR weights do not match the configuration")
        self.checkpoint = (config_path.parent / config["model"]["checkpoint"]).resolve()
        self.policy = AdaptivePolicy(**config["adaptive"])
        self.model = None
        torch.set_num_threads(config["cpu_threads"])
        cv2.setNumThreads(config["opencv_threads"])

    def prepare(self, mode: str) -> None:
        """Load and verify the CPU model before timing a neural mode."""
        if mode not in MODES:
            raise ValueError(f"Unknown pipeline mode: {mode}")
        if mode in ("always-restore", "adaptive") and self.model is None:
            if fingerprint(self.checkpoint) != self.config["model"]["sha256"]:
                raise ValueError("Restoration checkpoint does not match the configuration")
            self.model = load_checkpoint(self.checkpoint)

    def process(self, image_path: Path | BinaryIO, mode: str) -> dict:
        self.prepare(mode)
        start = perf_counter()
        candidates = {}
        flags = []
        route = mode
        selected = mode
        if mode in ("direct", "adaptive"):
            candidates["direct"] = recognize(image_path, self.tessdata)
            selected = "direct"
        if mode == "classical":
            candidates["classical"] = recognize(image_path, self.tessdata, preprocess=classical)

        if mode == "always-restore" or (
            mode == "adaptive" and self.policy.needs_restoration(candidates["direct"])
        ):
            candidates["restored"] = recognize(
                image_path,
                self.tessdata,
                preprocess=lambda image: restore_page(image, self.model, **self.config["tiling"]),
            )
            selected = "restored"
            if mode == "adaptive":
                route = "re-ocr"
                selected, flags = self.policy.select(candidates["direct"], candidates["restored"])
        elif mode == "adaptive":
            route = "bypass"

        result = candidates[selected]
        if not result["text"].strip() and "empty_ocr" not in flags:
            flags.append("empty_ocr")
        restoration_applied = "restored" in candidates
        return {
            "mode": mode,
            "route": route,
            "selected_candidate": selected,
            "text": result["text"],
            "words": result["words"],
            "mean_word_confidence": result["mean_word_confidence"],
            "page_box": [0, 0, result["width"], result["height"]],
            "restoration_applied": restoration_applied,
            "candidates": candidates,
            "review_required": bool(flags),
            "review_flags": flags,
            "elapsed_ms": (perf_counter() - start) * 1000,
            "ocr_version": result["engine"],
            "model_version": self.config["model"]["sha256"] if restoration_applied else None,
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--mode", choices=(*MODES, "all"), default="all")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    args = parser.parse_args()
    pipeline = OcrPipeline(args.config)
    if args.mode == "all":
        output = {mode: pipeline.process(args.image, mode) for mode in MODES}
    else:
        output = pipeline.process(args.image, args.mode)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
