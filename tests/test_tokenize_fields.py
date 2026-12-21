import unittest
from etl_wore.exceptions import TransformationError
from etl_wore.transformers.tokenize_fields import TokenizeFields

class TokenizeFieldsTests(unittest.TestCase):
    def test_literal_separator_trim_and_stable_unique(self):
        record = {"tags": " Python | SQL | Python || ", "null": None}
        operation = TokenizeFields(["tags","null"], "|", unique=True)
        self.assertEqual(operation.transform(record), {"tags":["Python","SQL"],"null":None})
        self.assertEqual(record["tags"], " Python | SQL | Python || ")
        self.assertEqual(TokenizeFields(["tags"], "|").transform(record)["tags"], ["Python","SQL","Python"])

    def test_invalid_field_and_options(self):
        with self.assertRaises(ValueError):
            TokenizeFields(["tags"], "")
        with self.assertRaises(TransformationError):
            TokenizeFields(["tags"]).transform({"tags": ["Python"]})
