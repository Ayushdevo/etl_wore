import math
import unittest
from etl_wore.builder import build_pipeline
from etl_wore.transformers.log1p_numbers import Log1pNumbers
from etl_wore.exceptions import TransformationError

class LogFeatureTests(unittest.TestCase):
    def test_numeric_boundaries(self):
        transform = Log1pNumbers(["x"])
        for value in (0, 1e-16, -0.5, 1e200):
            self.assertEqual(transform.transform({"x":value})["x"],math.log1p(value))
        for value in (True, -1, -2, float("nan"), float("inf"), "4"):
            with self.assertRaises(TransformationError):
                transform.transform({"x":value})
        self.assertEqual(transform.transform({"x":None}),{"x":None})

    def test_registered_component(self):
        pipeline = build_pipeline({"name":"log","extractors":[{"type":"json","filepath":"unused.json"}],
            "transformers":[{"type":"log1p_numbers","fields":["value"]}],
            "loaders":[{"type":"jsonl","output_path":"unused.jsonl"}]})
        self.assertIsInstance(pipeline.transformers[0],Log1pNumbers)
