import tempfile
import unittest
from pathlib import Path
from etl_wore.extractors.csv_extractor import CsvExtractor
from etl_wore.loaders.csv_loader import CsvLoader
from etl_wore.exceptions import ExtractionError, LoadingError

class BlankHeaderTests(unittest.TestCase):
    def test_whitespace_name_is_rejected_on_read_and_write(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "input.csv"
            path.write_text("id,   \n1,2\n")
            with self.assertRaises(ExtractionError):
                list(CsvExtractor(str(path), delimiter=",").extract())
            target = Path(root) / "output.csv"
            with self.assertRaises(LoadingError):
                CsvLoader(str(target)).load([{"id": 1, " ": 2}])
            self.assertFalse(target.exists())
            with self.assertRaises(LoadingError):
                CsvLoader(str(path)).load([{"id": 3}])
            self.assertEqual(path.read_text(), "id,   \n1,2\n")
