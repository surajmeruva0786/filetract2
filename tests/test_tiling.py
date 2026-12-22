import unittest

import numpy as np
from PIL import Image
import torch
from torch import nn

from filetract.tiling import restore_page


class ConstantPerTile(nn.Module):
    def __init__(self):
        super().__init__()
        self.offset = nn.Parameter(torch.zeros(()))

    def forward(self, batch):
        return batch[..., :1, :1].expand_as(batch) + self.offset


class TiledRestorationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous = torch.get_num_threads()
        cls.addClassCleanup(torch.set_num_threads, previous)
        torch.set_num_threads(1)

    def test_alignment_for_tiny_odd_and_exact_grid_pages(self):
        model = nn.Conv2d(1, 1, 1, bias=False).eval()
        with torch.no_grad():
            model.weight.fill_(1)
        for width, height, overlap in ((1, 1, 8), (13, 17, 8), (113, 103, 8),
                                       (80, 80, 8), (64, 64, 0)):
            with self.subTest(size=(width, height), overlap=overlap):
                pixels = np.random.default_rng(17).integers(0, 256, (height, width), dtype=np.uint8)
                result = restore_page(Image.fromarray(pixels).convert("RGB"), model,
                                      tile_size=32, overlap=overlap, batch_size=3)
                self.assertEqual(result.mode, "L")
                np.testing.assert_array_equal(np.asarray(result), pixels)

    def test_positive_blend_across_overlap(self):
        pixels = np.zeros((32, 56), dtype=np.uint8)
        pixels[:, 24:] = 255
        restored = np.asarray(restore_page(Image.fromarray(pixels), ConstantPerTile().eval(),
                                           tile_size=32, overlap=8, batch_size=2))
        self.assertEqual(restored[0, 23], 0)
        self.assertEqual(restored[0, 32], 255)
        self.assertTrue(np.all(np.diff(restored[0, 23:33].astype(int)) > 0))

    def test_clamp_before_grayscale_conversion(self):
        model = nn.Conv2d(1, 1, 1, bias=False).eval()
        with torch.no_grad():
            model.weight.fill_(2)
        result = restore_page(Image.new("L", (7, 13), 200), model)
        self.assertEqual(result.getextrema(), (255, 255))
