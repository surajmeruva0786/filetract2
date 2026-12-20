"""Fixed classical preprocessing for English invoice OCR."""

import cv2
import numpy as np
from PIL import Image


CLASSICAL_PRESET = "grayscale / median 3 / Gaussian background sigma 15 / divide / Otsu"


def classical(image: Image.Image) -> Image.Image:
    grayscale = np.asarray(image.convert("L"))
    denoised = cv2.medianBlur(grayscale, 3)
    background = cv2.GaussianBlur(denoised, (0, 0), sigmaX=15, sigmaY=15)
    normalized = cv2.divide(denoised, np.maximum(background, 1), scale=255)
    _, binary = cv2.threshold(normalized, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    return Image.fromarray(binary).convert("RGB")
