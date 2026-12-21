import unittest
from etl_wore.exceptions import TransformationError
from etl_wore.transformers.parse_numbers import ParseNumbers

class ParseNumbersTests(unittest.TestCase):
    def test_parses_decimal_and_exponent_text_without_mutating_input(self):
        original = {"a": " +12 ", "b": "-.5", "c": "1e2", "d": None}
        transform = ParseNumbers(["a","b","c","d","missing"])
        self.assertEqual(transform.transform(original), {"a":12,"b":-0.5,"c":100.0,"d":None})
        self.assertEqual(original["a"], " +12 ")

    def test_ambiguous_or_nonfinite_values_fail(self):
        transform = ParseNumbers(["x"])
        for value in (True, "1_000", "1,000", "NaN", "inf", "1e999", ""):
            with self.subTest(value=value), self.assertRaises(TransformationError):
                transform.transform({"x":value})
