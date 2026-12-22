import unittest

from scripts.day5_validate import choose_checkpoint


def candidate(epoch: int, cer: float, wer: float, failures: int = 0) -> dict:
    return {"epoch": epoch, "summary": {"cer": cer, "wer": wer, "failures": failures}}


class CheckpointSelectionTests(unittest.TestCase):
    def test_failed_checkpoints_are_excluded_and_cer_is_primary(self):
        apparently_best = candidate(3, 0.01, 0.01, failures=1)
        best = candidate(2, 0.2, 0.4)
        self.assertEqual(choose_checkpoint([candidate(1, 0.3, 0.2), best, apparently_best]), best)

    def test_ties_use_wer_then_earlier_epoch(self):
        best = candidate(2, 0.2, 0.3)
        self.assertEqual(choose_checkpoint([candidate(1, 0.2, 0.4), candidate(3, 0.2, 0.3), best]), best)

    def test_all_failed_checkpoints_are_rejected(self):
        with self.assertRaises(RuntimeError):
            choose_checkpoint([candidate(1, 1.0, 1.0, failures=30)])
