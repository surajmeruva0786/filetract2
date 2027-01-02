import unittest

from scripts.benchmark_invoice_fields import field_metrics


class FieldBenchmarkTests(unittest.TestCase):
    def test_missing_values_lower_accuracy_and_review_counts_all_pages(self):
        rows = [
            {"reference": {"total": reference},
             "fields": {"total": {"value": value, "review_required": review}}}
            for reference, value, review in (
                ("12.00", "12.0", False),
                ("12.00", None, True),
                ("12.00", "21.00", False),
                (None, None, True),
            )
        ]
        result = field_metrics(rows, "total")
        self.assertEqual(result["exact_match"], 1 / 3)
        self.assertEqual(result["review_rate"], 2 / 4)
        self.assertEqual(result["unflagged_wrong"], 1)
        self.assertEqual(result["missing"], 2)
