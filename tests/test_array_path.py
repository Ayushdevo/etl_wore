import unittest
from etl_wore.transformers.extract_path import ExtractPath
from etl_wore.exceptions import TransformationError

class ArrayPathTests(unittest.TestCase):
    def test_nested_mixed_segments(self):
        source = {"items": [{"id": ["a", "b"]}]}
        output = ExtractPath(["items", 0, "id", 1], "value").transform(source)
        self.assertEqual(output["value"], "b")
        self.assertNotIn("value", source)

    def test_invalid_or_missing_indices(self):
        for invalid in (-1, True, 0.5):
            with self.assertRaises(ValueError):
                ExtractPath(["items", invalid], "value")
        with self.assertRaises(TransformationError):
            ExtractPath(["items", 1], "value", required=True).transform({"items": []})
        self.assertEqual(ExtractPath(["items", 1], "value").transform({"items": []}), {"items": []})
