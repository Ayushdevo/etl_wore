import json
import tempfile
import unittest
from pathlib import Path
from etl_wore.builder import build_pipeline
from etl_wore.transformers.array_quantile import ArrayQuantile
from etl_wore.exceptions import TransformationError

class QuantileTests(unittest.TestCase):
    def test_pipeline_feature(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data.json").write_text('[{"samples":[40,10,30,20]}, {"samples":[]}]')
            pipeline = build_pipeline({"name":"quantiles",
                "extractors":[{"type":"json","filepath":"data.json"}],
                "transformers":[{"type":"array_quantile","fields":["samples"],"quantile":0.25}],
                "loaders":[{"type":"jsonl","output_path":"out.jsonl"}]}, base_dir=root)
            pipeline.run()
            self.assertEqual([json.loads(line) for line in (root/"out.jsonl").read_text().splitlines()],
                             [{"samples":17.5}, {"samples":None}])

    def test_bounds_types_and_interpolation(self):
        for q, expected in [(0, -1e308), (0.5, 0), (1, 1e308)]:
            self.assertEqual(ArrayQuantile(["x"], q).transform({"x":[1e308,-1e308]})["x"], expected)
        for q in (True, -0.1, 1.01, float("nan")):
            with self.assertRaises(ValueError):
                ArrayQuantile(["x"], q)
        with self.assertRaises(TransformationError):
            ArrayQuantile(["x"], .5).transform({"x":[False, 1]})
