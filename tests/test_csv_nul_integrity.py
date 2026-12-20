import tempfile
import unittest
from pathlib import Path
from etl_wore.extractors.csv_extractor import CsvExtractor
from etl_wore.loaders.csv_loader import CsvLoader
from etl_wore.exceptions import ExtractionError,LoadingError


class CsvNulIntegrityTest(unittest.TestCase):
    def test_corrupt_header_or_field_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            file=Path(directory)/'data.csv'
            for raw in ('name\x00,value\nx,1\n','name,value\nx,1\x00\n'):
                file.write_text(raw)
                with self.assertRaises(ExtractionError):
                    list(CsvExtractor(file,delimiter=',').extract())

    def test_invalid_batch_cannot_append_nul_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            file=Path(directory)/'data.csv'
            loader=CsvLoader(file)
            loader.load([{'name':'valid'}])
            before=file.read_bytes()
            with self.assertRaisesRegex(LoadingError,'NUL'):
                loader.load([{'name':'valid too'},{'name':'bad\x00data'}])
            self.assertEqual(file.read_bytes(),before)
