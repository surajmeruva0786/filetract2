"""Direct English OCR for a single PNG or JPEG."""

import argparse
from collections.abc import Callable
import json
from pathlib import Path
from time import perf_counter
from typing import BinaryIO

from PIL import Image
from tesserocr import OEM, PSM, RIL, PyTessBaseAPI, iterate_level, tesseract_version


OCR_SETTINGS = {"language": "eng", "oem": "LSTM_ONLY", "psm": "AUTO"}


def recognize(
    image_path: Path | BinaryIO,
    tessdata: Path,
    *,
    preprocess: Callable[[Image.Image], Image.Image] | None = None,
) -> dict:
    start = perf_counter()
    with Image.open(image_path, formats=("PNG", "JPEG")) as source:
        with (source.convert("RGB") if preprocess is None else preprocess(source)) as image:
            width, height = image.size
            with PyTessBaseAPI(
                path=str(tessdata.resolve()),
                lang=OCR_SETTINGS["language"],
                oem=getattr(OEM, OCR_SETTINGS["oem"]),
                psm=getattr(PSM, OCR_SETTINGS["psm"]),
            ) as engine:
                engine.SetImage(image)
                result_text = engine.GetUTF8Text().strip()
                words = []
                iterator = engine.GetIterator()
                if iterator is not None and result_text:
                    for word in iterate_level(iterator, RIL.WORD):
                        text = (word.GetUTF8Text(RIL.WORD) or "").strip()
                        box = word.BoundingBox(RIL.WORD)
                        if text and box is not None:
                            words.append(
                                {
                                    "text": text,
                                    "box": list(box),
                                    "confidence": word.Confidence(RIL.WORD),
                                }
                            )
    scores = [word["confidence"] for word in words if 0 <= word["confidence"] <= 100]
    return {
        "text": result_text,
        "words": words,
        "mean_word_confidence": sum(scores) / len(scores) if scores else None,
        "width": width,
        "height": height,
        "engine": tesseract_version().splitlines()[0],
        "language": OCR_SETTINGS["language"],
        "elapsed_ms": (perf_counter() - start) * 1000,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--tessdata", type=Path, default=Path(".tessdata"))
    args = parser.parse_args()
    print(json.dumps(recognize(args.image, args.tessdata), indent=2))


if __name__ == "__main__":
    main()
