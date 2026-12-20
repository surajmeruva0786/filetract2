"""Lightweight grayscale residual U-Net."""

from pathlib import Path

import torch
from torch import nn


def conv_block(input_channels: int, output_channels: int) -> nn.Sequential:
    return nn.Sequential(
        nn.Conv2d(input_channels, output_channels, 3, padding=1),
        nn.ReLU(inplace=True),
        nn.Conv2d(output_channels, output_channels, 3, padding=1),
        nn.ReLU(inplace=True),
    )


class RestorationUNet(nn.Module):
    def __init__(self, widths: tuple[int, int, int, int] = (16, 32, 64, 128)):
        super().__init__()
        self.widths = widths
        self.encoders = nn.ModuleList(
            conv_block(before, after) for before, after in zip((1, *widths[:2]), widths[:3])
        )
        self.pool = nn.MaxPool2d(2)
        self.bottleneck = conv_block(widths[2], widths[3])
        stages = list(zip(widths[:0:-1], widths[-2::-1]))
        self.upsamplers = nn.ModuleList(nn.ConvTranspose2d(a, b, 2, stride=2) for a, b in stages)
        self.decoders = nn.ModuleList(conv_block(2 * b, b) for _, b in stages)
        self.output = nn.Conv2d(widths[0], 1, 1)
        nn.init.zeros_(self.output.weight)
        nn.init.zeros_(self.output.bias)

    def forward(self, image: torch.Tensor) -> torch.Tensor:
        """Predict an unclamped image. Height and width must be multiples of eight."""
        skips = []
        features = image
        for encoder in self.encoders:
            features = encoder(features)
            skips.append(features)
            features = self.pool(features)
        features = self.bottleneck(features)
        for upsample, decoder, skip in zip(self.upsamplers, self.decoders, reversed(skips), strict=True):
            features = decoder(torch.cat((upsample(features), skip), dim=1))
        return image + self.output(features)


def load_checkpoint(path: Path) -> RestorationUNet:
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    if checkpoint["schema_version"] != 1 or checkpoint["architecture"] != "residual-unet":
        raise ValueError(f"Unsupported restoration checkpoint: {path}")
    model = RestorationUNet(tuple(checkpoint["widths"]))
    model.load_state_dict(checkpoint["model_state"])
    return model.eval()
