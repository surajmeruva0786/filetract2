"""Overlap-and-blend restoration at the source page dimensions."""

from itertools import islice, product

import numpy as np
from PIL import Image
import torch
from torch import nn
from torch.nn import functional as F


def axis_starts(length: int, tile_size: int, stride: int) -> range:
    steps = (max(0, length - tile_size) + stride - 1) // stride
    return range(0, stride * steps + 1, stride)


def blend_weights(tile_size: int, overlap: int) -> torch.Tensor:
    weights = torch.ones(tile_size, dtype=torch.float32)
    if overlap:
        # Keep the page edges positively weighted, even where there is only one tile.
        ramp = torch.arange(1, overlap + 1, dtype=torch.float32) / (overlap + 1)
        weights[:overlap] *= ramp
        weights[-overlap:] *= ramp.flip(0)
    return torch.outer(weights, weights)


@torch.inference_mode()
def restore_page(image: Image.Image, model: nn.Module, *, tile_size: int = 128,
                 overlap: int = 32, batch_size: int = 4) -> Image.Image:
    """Restore a grayscale copy of a page with an inference-ready FP32 model."""
    if tile_size < 8 or tile_size % 8 or not 0 <= overlap < tile_size or overlap % 8:
        raise ValueError("Tile size and overlap must be multiples of eight with 0 <= overlap < tile size")
    if batch_size < 1:
        raise ValueError("Tile batch size must be positive")
    width, height = image.size
    if min(width, height) < 1:
        raise ValueError("Source page dimensions must be positive")

    with image.convert("L") as grayscale:
        page = torch.from_numpy(np.array(grayscale, dtype=np.float32)).div_(255)
    stride = tile_size - overlap
    columns = axis_starts(width, tile_size, stride)
    rows = axis_starts(height, tile_size, stride)
    padded_width, padded_height = columns[-1] + tile_size, rows[-1] + tile_size
    padded = F.pad(page[None, None], (0, padded_width - width, 0, padded_height - height),
                   mode="replicate")[0, 0]
    accumulated = torch.zeros_like(padded)
    weight_sum = torch.zeros_like(padded)
    weights = blend_weights(tile_size, overlap)
    device = next(model.parameters()).device
    positions = product(rows, columns)

    while locations := list(islice(positions, batch_size)):
        regions = [
            (slice(y, y + tile_size), slice(x, x + tile_size)) for y, x in locations
        ]
        batch = torch.stack([padded[region] for region in regions]).unsqueeze(1).to(device)
        predictions = model(batch).cpu()
        if predictions.shape != batch.shape:
            raise ValueError("Restoration model must preserve the tile tensor shape")
        for prediction, region in zip(predictions[:, 0], regions, strict=True):
            accumulated[region] += prediction * weights
            weight_sum[region] += weights

    restored = accumulated[:height, :width] / weight_sum[:height, :width]
    if not torch.isfinite(restored).all():
        raise ValueError("Restoration produced non-finite pixels")
    pixels = restored.clamp_(0, 1).mul_(255).round_().to(torch.uint8).numpy()
    return Image.fromarray(pixels)
