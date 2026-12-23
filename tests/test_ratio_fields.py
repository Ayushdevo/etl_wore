import unittest
from etl_wore.transformers.ratio_fields import RatioFields
from etl_wore.builder import build_pipeline
from etl_wore.exceptions import TransformationError

class RatioTests(unittest.TestCase):
    def test_ratio_and_missing_policy(self):
        transform=RatioFields("spend","orders","average")
        self.assertEqual(transform.transform({"spend":70,"orders":2})["average"],35)
        self.assertIsNone(transform.transform({"spend":70})["average"])
        for row in ({"spend":70,"orders":0},{"spend":True,"orders":2},
                    {"spend":1e308,"orders":1e-308},{"spend":70,"orders":2,"average":1}):
            with self.assertRaises(TransformationError):
                transform.transform(row)
        self.assertIsNone(RatioFields("spend","orders","average",zero="null").transform({"spend":7,"orders":0})["average"])

    def test_builder(self):
        p=build_pipeline({"name":"ratio","extractors":[{"type":"json","filepath":"unused.json"}],
            "transformers":[{"type":"ratio_fields","numerator":"total","denominator":"count","target":"mean","zero":"null"}],
            "loaders":[{"type":"jsonl","output_path":"unused.jsonl"}]})
        self.assertEqual(p.transformers[0].transform({"total":6,"count":3})["mean"],2)
