"""Case-preserving OCR error counts."""

from collections.abc import Sequence


def edit_distance(reference: Sequence[str], hypothesis: Sequence[str]) -> int:
    if len(reference) < len(hypothesis):
        reference, hypothesis = hypothesis, reference
    previous = list(range(len(hypothesis) + 1))
    for row, expected in enumerate(reference, 1):
        current = [row]
        for column, predicted in enumerate(hypothesis, 1):
            current.append(min(
                previous[column] + 1,
                current[column - 1] + 1,
                previous[column - 1] + (expected != predicted),
            ))
        previous = current
    return previous[-1]


def error_counts(reference: str, hypothesis: str) -> dict[str, int]:
    expected, predicted = reference.split(), hypothesis.split()
    expected_text, predicted_text = " ".join(expected), " ".join(predicted)
    return {
        "character_edits": edit_distance(expected_text, predicted_text),
        "reference_characters": len(expected_text),
        "word_edits": edit_distance(expected, predicted),
        "reference_words": len(expected),
    }
