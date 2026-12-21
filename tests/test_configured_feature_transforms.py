import json
import tempfile
import unittest
from pathlib import Path
from etl_wore.builder import build_pipeline

class ConfiguredFeatureTests(unittest.TestCase):
    def test_configured_text_to_features_pipeline(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)
            (path / "input.json").write_text(json.dumps([{"value": "10.5", "tags": "a|b|a"}]))
            pipeline = build_pipeline({
                "name": "feature-transform", "extractors": [{"type": "json", "filepath": "input.json"}],
                "transformers": [{"type": "parse_numbers", "fields": ["value"]},
                                 {"type": "bucket_numbers", "fields": ["value"], "cut_points": [0,10,20]},
                                 {"type": "tokenize_fields", "fields": ["tags"], "delimiter": "|", "unique": True}],
                "loaders": [{"type": "jsonl", "output_path": "output.jsonl"}]
            }, base_dir=path)
            pipeline.run()
            self.assertEqual(json.loads((path / "output.jsonl").read_text()), {"value": 2, "tags": ["a", "b"]})
