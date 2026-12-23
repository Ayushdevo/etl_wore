import json
import tempfile
import unittest
from pathlib import Path
from etl_wore.builder import build_pipeline
from etl_wore.transformers.one_hot import OneHotEncode
from etl_wore.exceptions import TransformationError

class OneHotEncodingTests(unittest.TestCase):
    def test_fixed_vocabulary_and_collisions(self):
        encode=OneHotEncode("country",{"IN":"in","US":"us"})
        record={"country":"IN"}
        self.assertEqual(encode.transform(record),{"country":"IN","in":1,"us":0})
        self.assertEqual(record,{"country":"IN"})
        for record in ({},{"country":"UK"},{"country":True},{"country":"IN","us":1}):
            with self.assertRaises(TransformationError):
                encode.transform(record)
        self.assertEqual(OneHotEncode("country",{"IN":"in"},unknown="all_zero").transform({"country":"UK"})["in"],0)

    def test_configured_columns_remain_identical_for_inference(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/"in.json").write_text('[{"color":"red"},{"color":"white"}]')
            pipeline=build_pipeline({"name":"categorical","extractors":[{"type":"json","filepath":"in.json"}],
                "transformers":[{"type":"one_hot","field":"color","categories":{"red":"color_red","blue":"color_blue"},"unknown":"all_zero"}],
                "loaders":[{"type":"jsonl","output_path":"out.jsonl"}]},base_dir=root)
            pipeline.run()
            rows=[json.loads(line) for line in (root/"out.jsonl").read_text().splitlines()]
            self.assertEqual(rows,[{"color":"red","color_red":1,"color_blue":0},{"color":"white","color_red":0,"color_blue":0}])
