import unittest

from openmedreview.screening import prepare_export, validate_screening


class ScreeningTests(unittest.TestCase):
    def test_include_needs_no_reason(self):
        validate_screening("Include")

    def test_maybe_needs_no_reason(self):
        validate_screening("Maybe")

    def test_exclude_requires_reason(self):
        with self.assertRaises(ValueError):
            validate_screening("Exclude")

    def test_exclude_accepts_reason(self):
        validate_screening("Exclude", "Wrong population")

    def test_export_validates_records(self):
        records = [{"decision": "Exclude", "exclusion_reason": "Wrong study design"}]
        self.assertEqual(prepare_export(records), records)


if __name__ == "__main__":
    unittest.main()
