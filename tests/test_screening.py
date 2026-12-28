import unittest

from openmedreview.screening import (
    prepare_export,
    summarize_decisions,
    summarize_dual_screening,
    validate_screening,
)


class ScreeningTests(unittest.TestCase):
    def test_include_needs_no_reason(self):
        validate_screening("Include")

    def test_maybe_needs_no_reason(self):
        validate_screening("Maybe")

    def test_not_screened_is_valid(self):
        validate_screening("Not screened")

    def test_exclude_requires_reason(self):
        with self.assertRaises(ValueError):
            validate_screening("Exclude")

    def test_exclude_accepts_reason(self):
        validate_screening("Exclude", "Wrong population")

    def test_export_validates_records(self):
        records = [{"decision": "Exclude", "exclusion_reason": "Wrong study design"}]
        self.assertEqual(prepare_export(records), records)

    def test_summary_counts_each_stage(self):
        records = [
            {"decision": "Not screened"},
            {"decision": "Include"},
            {"decision": "Exclude"},
            {"decision": "Maybe"},
        ]
        summary = summarize_decisions(records)
        self.assertEqual(summary["total"], 4)
        self.assertEqual(summary["screened"], 3)
        self.assertEqual(summary["not_screened"], 1)
        self.assertEqual(summary["included"], 1)
        self.assertEqual(summary["excluded"], 1)
        self.assertEqual(summary["maybe"], 1)
        self.assertEqual(summary["progress_percent"], 75)

    def test_empty_summary(self):
        summary = summarize_decisions([])
        self.assertEqual(summary["total"], 0)
        self.assertEqual(summary["progress_percent"], 0)

    def test_dual_screening_pending(self):
        records = [{
            "reviewer_1": {"decision": "Include"},
            "reviewer_2": {"decision": "Not screened"},
        }]
        summary = summarize_dual_screening(records)
        self.assertEqual(summary["pending"], 1)
        self.assertEqual(summary["completed"], 0)

    def test_dual_screening_agreement(self):
        records = [{
            "reviewer_1": {"decision": "Include"},
            "reviewer_2": {"decision": "Include"},
        }]
        summary = summarize_dual_screening(records)
        self.assertEqual(summary["agreement"], 1)
        self.assertEqual(summary["agreement_percent"], 100)

    def test_dual_screening_disagreement(self):
        records = [{
            "reviewer_1": {"decision": "Include"},
            "reviewer_2": {"decision": "Exclude"},
        }]
        summary = summarize_dual_screening(records)
        self.assertEqual(summary["disagreements"], 1)
        self.assertEqual(summary["agreement_percent"], 0)


if __name__ == "__main__":
    unittest.main()
