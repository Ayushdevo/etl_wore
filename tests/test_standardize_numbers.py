import json
import tempfile
import unittest
from pathlib import Path
from etl_wore.builder import build_pipeline
from etl_wore.exceptions import TransformationError
from etl_wore.transformers.standardize_numbers import StandardizeNumbers

class StandardizeTests(unittest.TestCase):
    def test_fixed_statistics_batch_invariance(self):
        transform = StandardizeNumbers({"age":{"mean":40,"std":10},"spend":{"mean":100,"std":20}})
        first = {"age":50, "spend":50, "untouched":"x"}
        self.assertEqual(transform.transform(first), {"age":1, "spend":-2.5,"untouched":"x"})
        transform.transform({"age":400})
        self.assertEqual(transform.transform(first)["age"], 1)
        self.assertEqual(first["age"], 50)
        self.assertEqual(transform.transform({"age":None}), {"age":None})
        with self.assertRaises(TransformationError):
            transform.transform({"age":True})

    def test_configured_pipeline_and_invalid_std(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/"source.json").write_text('[{"x":3},{"x":7}]')
            pipeline = build_pipeline({"name":"standardize",
                "extractors":[{"type":"json","filepath":"source.json"}],
                "transformers":[{"type":"standardize_numbers","statistics":{"x":{"mean":5,"std":2}}}],
                "loaders":[{"type":"jsonl","output_path":"out.jsonl"}]}, base_dir=root)
            pipeline.run()
            self.assertEqual([json.loads(line) for line in (root/"out.jsonl").read_text().splitlines()], [{"x":-1},{"x":1}])
        for bad in (0,-1,True,float("inf")):
            with self.assertRaises(ValueError):
                StandardizeNumbers({"x":{"mean":5,"std":bad}})
