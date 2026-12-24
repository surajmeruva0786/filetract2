import unittest

from filetract.routing import AdaptivePolicy


def candidate(text: str, confidence: float | None) -> dict:
    return {"text": text, "mean_word_confidence": confidence}


class AdaptiveRoutingTests(unittest.TestCase):
    policy = AdaptivePolicy(threshold=80, min_confidence_gain=8, min_length_ratio=0.9)

    def test_route_uses_strict_threshold_and_handles_missing_or_empty_ocr(self):
        self.assertFalse(self.policy.needs_restoration(candidate("Total 100", 80)))
        self.assertTrue(self.policy.needs_restoration(candidate("Total 100", 79)))
        self.assertTrue(self.policy.needs_restoration(candidate("Total 100", None)))
        self.assertTrue(self.policy.needs_restoration(candidate(" \n ", 90)))

    def test_nonempty_rescue_and_empty_fallback(self):
        empty, text = candidate("", None), candidate("Total 100", 75)
        self.assertEqual(self.policy.select(empty, text), ("restored", ["rescued_empty_direct"]))
        self.assertEqual(self.policy.select(text, empty), ("direct", ["empty_restored_ocr"]))
        self.assertEqual(self.policy.select(empty, empty), ("direct", ["empty_ocr"]))

    def test_disagreement_is_flagged_when_confidence_gain_passes(self):
        direct = candidate("Total 100", 65)
        restored = candidate("Total 109", 73)
        self.assertEqual(self.policy.select(direct, restored), ("restored", ["ocr_disagreement"]))

    def test_disagreement_is_flagged_when_direct_is_retained(self):
        direct = candidate("Total 100", 65)
        for restored in (candidate("Total 109", 72), candidate("109", 95),
                         candidate("Total 109", None)):
            with self.subTest(restored=restored):
                self.assertEqual(self.policy.select(direct, restored),
                                 ("direct", ["ocr_disagreement"]))

    def test_whitespace_only_changes_are_not_disagreements(self):
        self.assertEqual(
            self.policy.select(candidate("Total\n100", 65), candidate(" Total  100 ", 90)),
            ("direct", []),
        )
