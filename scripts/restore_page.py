"""Restore an image on CPU using a trained checkpoint and overlap blending."""

import argparse
import json
from pathlib import Path
from time import perf_counter

from PIL import Image
import torch

from filetract.tiling import restore_page
from ml.restoration import load_checkpoint


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tile-size", type=int, default=128)
    parser.add_argument("--overlap", type=int, default=32)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    if args.threads < 1:
        parser.error("--threads must be positive")
    if args.output.exists():
        parser.error("--output must be a new file")
    torch.set_num_threads(args.threads)
    model = load_checkpoint(args.checkpoint)
    start = perf_counter()
    with Image.open(args.image, formats=("PNG", "JPEG")) as source:
        with restore_page(source, model, tile_size=args.tile_size, overlap=args.overlap,
                          batch_size=args.batch_size) as restored:
            elapsed = perf_counter() - start
            args.output.parent.mkdir(parents=True, exist_ok=True)
            restored.save(args.output, format="PNG")
            summary = {
                "size": list(restored.size),
                "mode": restored.mode,
                "pixel_range": list(restored.getextrema()),
                "cpu_ms_excluding_checkpoint_load_and_png_write": elapsed * 1000,
                "output": str(args.output),
            }
    print(json.dumps(summary, indent=2))
