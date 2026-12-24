"""Confidence-based routing and conservative OCR candidate selection."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AdaptivePolicy:
    threshold: float
    min_confidence_gain: float
    min_length_ratio: float

    def __post_init__(self) -> None:
        if not (0 <= self.threshold <= 100 and 0 < self.min_confidence_gain <= 100
                and 0 < self.min_length_ratio <= 1):
            raise ValueError("Invalid adaptive threshold, confidence gain, or length ratio")

    def needs_restoration(self, direct: dict) -> bool:
        confidence = direct["mean_word_confidence"]
        return not direct["text"].strip() or confidence is None or confidence < self.threshold

    def select(self, direct: dict, restored: dict) -> tuple[str, list[str]]:
        direct_text = " ".join(direct["text"].split())
        restored_text = " ".join(restored["text"].split())
        if not restored_text:
            return "direct", ["empty_restored_ocr"] if direct_text else ["empty_ocr"]
        if not direct_text:
            return "restored", ["rescued_empty_direct"]
        if direct_text == restored_text:
            return "direct", []

        confidence_before = direct["mean_word_confidence"]
        confidence_after = restored["mean_word_confidence"]
        length_ratio = min(len(direct_text), len(restored_text)) / max(
            len(direct_text), len(restored_text)
        )
        improved = (
            confidence_before is not None
            and confidence_after is not None
            and confidence_after - confidence_before >= self.min_confidence_gain
            and length_ratio >= self.min_length_ratio
        )
        return ("restored" if improved else "direct"), ["ocr_disagreement"]
