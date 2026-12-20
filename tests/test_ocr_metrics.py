import unittest

from filetract.metrics import edit_distance, error_counts
from scripts.day3_ocr import aggregate


class OcrMetricTests(unittest.TestCase):
    def test_edit_distance_handles_insertions_deletions_and_substitutions(self):
        self.assertEqual(edit_distance("kitten", "sitting"), 3)
        self.assertEqual(edit_distance([], ["word", "word"]), 2)
        self.assertEqual(edit_distance(["word", "word"], []), 2)

    def test_metrics_collapse_whitespace_and_preserve_case(self):
        self.assertEqual(error_counts("A\tcat\n", " a  cat "), {
            "character_edits": 1,
            "reference_characters": 5,
            "word_edits": 1,
            "reference_words": 2,
        })

    def test_aggregate_keeps_failed_pages_and_weights_by_reference_length(self):
        rows = [
            {"counts": error_counts("A B", ""), "elapsed_ms": 10, "error": "OCR failure", "text": ""},
            {"counts": error_counts("Longer text", "Longer text"), "elapsed_ms": 20,
             "error": None, "text": "Longer text"},
        ]
        summary = aggregate(rows)
        self.assertEqual(summary["failures"], 1)
        self.assertEqual(summary["empty_outputs"], 1)
        self.assertEqual(summary["cer"], 3 / 14)
        self.assertEqual(summary["wer"], 2 / 4)
