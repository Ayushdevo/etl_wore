import json
import tempfile
import unittest
from pathlib import Path
from etl_wore.loaders.json_loader import JsonLinesLoader
from etl_wore.exceptions import LoadingError

class JsonlGeneratorTests(unittest.TestCase):
    def test_generator_is_materialized_once_and_validated_before_append(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "out.jsonl"
            loader = JsonLinesLoader(str(path))
            loader.load({"id": i} for i in range(3))
            self.assertEqual([json.loads(line) for line in path.read_text().splitlines()], [{"id":0},{"id":1},{"id":2}])
            before = path.read_bytes()
            with self.assertRaises(LoadingError):
                loader.load(item for item in [{"id":3}, None])
            self.assertEqual(path.read_bytes(), before)
