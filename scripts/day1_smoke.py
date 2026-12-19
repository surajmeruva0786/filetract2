"""Check PyTorch convolution and run direct OCR on a fictional invoice."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from filetract.ocr import recognize


def check_torch(require_cuda: bool) -> None:
    import torch

    print(f"PyTorch {torch.__version__}, CUDA build {torch.version.cuda}")
    has_cuda = torch.cuda.is_available()
    devices = ["cpu", "cuda"] if has_cuda else ["cpu"]
    for device in devices:
        layer = torch.nn.Conv2d(1, 4, 3, bias=False, device=device)
        with torch.no_grad():
            layer.weight.fill_(1)
        result = layer(torch.ones((2, 1, 128, 128), device=device))
        torch.testing.assert_close(result, torch.full_like(result, 9))
        result.sum().backward()
        expected_gradient = result.shape[0] * result.shape[2] * result.shape[3]
        torch.testing.assert_close(
            layer.weight.grad, torch.full_like(layer.weight, expected_gradient)
        )
        print(f"{device.upper()} convolution and gradients passed")
    if has_cuda:
        print(f"CUDA device: {torch.cuda.get_device_name()}")
    elif require_cuda:
        raise RuntimeError("CUDA was requested but PyTorch could not initialize it")
    else:
        print("CUDA unavailable")


def check_ocr(output: Path) -> None:
    lines = [
        "EXAMPLE INVOICE",
        "Invoice Number: INV-001",
        "Invoice Date: 2026-12-17",
        "Description: Sample supplies",
        "Total Due: INR 1500.00",
    ]
    output.mkdir(parents=True, exist_ok=True)
    png = output / "invoice.png"
    with Image.new("RGB", (960, 440), "white") as image:
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default(size=36)
        for index, line in enumerate(lines):
            draw.text((56, 40 + 72 * index), line, font=font, fill="black")
        image.save(png)

    result = recognize(png, Path(".tessdata"))
    (output / "ocr.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if result["text"].split() != " ".join(lines).split():
        raise RuntimeError(f"Unexpected invoice transcript: {result['text']!r}")
    if len(result["words"]) != len(" ".join(lines).split()):
        raise RuntimeError("Word boxes are missing from the invoice transcript")
    for word in result["words"]:
        left, top, right, bottom = word["box"]
        if not (
            0 <= left < right <= result["width"]
            and 0 <= top < bottom <= result["height"]
            and 0 <= word["confidence"] <= 100
        ):
            raise RuntimeError(f"Invalid OCR word result: {word}")
    print(f"{result['engine']} matched the invoice in {result['elapsed_ms']:.1f} ms")
    print(f"{len(result['words'])} words, mean confidence {result['mean_word_confidence']:.2f}/100")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-cuda", action="store_true")
    args = parser.parse_args()
    check_torch(args.require_cuda)
    check_ocr(Path("artifacts/day1"))
