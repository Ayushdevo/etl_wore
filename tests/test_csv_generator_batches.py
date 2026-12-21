import csv
import tempfile
import unittest
from pathlib import Path
from etl_wore.loaders.csv_loader import CsvLoader
from etl_wore.exceptions import LoadingError

class CsvGeneratorTests(unittest.TestCase):
    def test_generator_rows_are_not_consumed_during_validation(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "out.csv"
            loader = CsvLoader(str(path))
            loader.load({"id": i} for i in range(3))
            with path.open(newline="") as stream:
                self.assertEqual(list(csv.DictReader(stream)), [{"id":"0"},{"id":"1"},{"id":"2"}])
            before = path.read_bytes()
            with self.assertRaises(LoadingError):
                loader.load(item for item in [{"id":3}, {"other":4}])
            self.assertEqual(path.read_bytes(), before)
