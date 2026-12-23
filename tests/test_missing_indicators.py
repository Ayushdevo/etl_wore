import json
import tempfile
import unittest
from pathlib import Path
from etl_wore.builder import build_pipeline
from etl_wore.transformers.missing_indicators import MissingIndicators
from etl_wore.exceptions import TransformationError

class MissingIndicatorTests(unittest.TestCase):
    def test_distinguishes_null_absence_and_observed_zero(self):
        transformer = MissingIndicators({"value":"was_missing"})
        for record, expected in (({},True), ({"value":None},True), ({"value":0},False), ({"value":False},False)):
            self.assertEqual(transformer.transform(record)["was_missing"], expected)
            self.assertNotIn("was_missing",record)
        with self.assertRaises(TransformationError):
            transformer.transform({"value":1,"was_missing":True})
        with self.assertRaises(ValueError):
            MissingIndicators({"a":"indicator","b":"indicator"})

    def test_pipeline_preserves_missingness_before_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/"in.json").write_text('[{},{"value":0}]')
            pipeline=build_pipeline({"name":"missing","extractors":[{"type":"json","filepath":"in.json"}],
                "transformers":[{"type":"missing_indicators","mapping":{"value":"missing"}},
                                {"type":"defaults","values":{"value":0}}],
                "loaders":[{"type":"jsonl","output_path":"out.jsonl"}]},base_dir=root)
            pipeline.run()
            self.assertEqual([json.loads(x) for x in (root/"out.jsonl").read_text().splitlines()],
                             [{"missing":True,"value":0},{"missing":False,"value":0}])
