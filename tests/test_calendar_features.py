import json
from pathlib import Path
import tempfile
import unittest
from etl_wore.transformers.calendar_features import CalendarFeatures
from etl_wore.exceptions import TransformationError
from etl_wore.builder import build_pipeline

class CalendarFeatureTests(unittest.TestCase):
    def test_offset_rollover_and_leap_day(self):
        transform=CalendarFeatures("date", {"year":"yr","month":"mo","day":"d","weekday":"dow","hour":"h","day_of_year":"ordinal"})
        original={"date":"2024-03-01T00:30:00+01:00"}
        result=transform.transform(original)
        self.assertEqual(result, {**original,"yr":2024,"mo":2,"d":29,"dow":3,"h":23,"ordinal":60})
        self.assertEqual(original,{"date":"2024-03-01T00:30:00+01:00"})
        self.assertEqual(transform.transform({})["ordinal"],None)
        for value in ("2024-02-30","2024",True,"01/02/2024"):
            with self.assertRaises(TransformationError):
                transform.transform({"date":value})
        with self.assertRaises(TransformationError):
            transform.transform({"date":"2024-01-01","yr":0})
    def test_registered_spec_pipeline(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/"src.json").write_text('[{"d":"2024-01-01"}]')
            pipeline=build_pipeline({"name":"calendar","extractors":[{"type":"json","filepath":"src.json"}],
                "transformers":[{"type":"calendar_features","field":"d","mapping":{"iso_week":"week"}}],
                "loaders":[{"type":"jsonl","output_path":"out.jsonl"}]},base_dir=root)
            pipeline.run()
            self.assertEqual(json.loads((root/"out.jsonl").read_text())["week"],1)
