import unittest

from filetract.fields import extract_invoice_fields


def candidate(*rows, confidence=95):
    words = []
    for index, row in enumerate(rows):
        x, y = 10, 10 + index * 24
        for word in row.split():
            right = x + len(word) * 8
            words.append({"text": word, "box": [x, y, right, y + 12], "confidence": confidence})
            x = right + 4
    return {"words": list(reversed(words))}


class InvoiceFieldTests(unittest.TestCase):
    def test_reads_labeled_fields_and_uses_only_value_boxes(self):
        result = extract_invoice_fields({"direct": candidate(
            "Invoice No. INV-123", "Invoice Date: 23/02/2026",
            "Subtotal 8.50", "Total Due: INR 1,008.50",
        )}, "direct", [])
        self.assertEqual(result["invoice_number"].value, "INV-123")
        self.assertEqual(result["invoice_number"].evidence[0].box, (98, 10, 154, 22))
        self.assertEqual(result["invoice_date"].value, "2026-02-23")
        self.assertEqual(result["total"].value, "1008.50")
        self.assertEqual(result["total"].currency, "INR")
        self.assertFalse(result["total"].review_required)

    def test_skips_ambiguous_date_and_multiple_totals(self):
        result = extract_invoice_fields({"direct": candidate(
            "Invoice Date 03/04/2026", "Grand Total 10.00", "Amount Due 20.00",
        )}, "direct", [])
        self.assertIsNone(result["invoice_date"].value)
        self.assertIn("ambiguous_date", result["invoice_date"].review_flags)
        self.assertIsNone(result["total"].value)
        self.assertEqual(result["total"].review_flags, ["multiple_values"])
        self.assertEqual(len(result["total"].evidence), 2)

    def test_compares_candidates_and_preserves_the_selected_ocr_value(self):
        result = extract_invoice_fields({
            "direct": candidate("Total Due USD 157.50"),
            "restored": candidate("Total Due USD 167.50", "Invoice No 12", confidence=69),
        }, "direct", [])
        self.assertEqual(result["total"].value, "157.50")
        self.assertEqual(result["total"].review_flags, ["low_confidence", "candidate_disagreement"])
        self.assertEqual([ev.value for ev in result["total"].evidence], ["157.50", "167.50"])
        self.assertIsNone(result["invoice_number"].value)
        self.assertIn("missing", result["invoice_number"].review_flags)

    def test_empty_rescue_requires_review_and_subtotal_is_never_the_total(self):
        result = extract_invoice_fields({
            "direct": candidate(),
            "restored": candidate("Invoice No 12", "Subtotal 120.00"),
        }, "restored", ["rescued_empty_direct"])
        self.assertEqual(result["invoice_number"].value, "12")
        self.assertIn("rescued_empty_direct", result["invoice_number"].review_flags)
        self.assertEqual(result["total"].review_flags, ["missing"])
