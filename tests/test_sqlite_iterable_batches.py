import sqlite3
import tempfile
import unittest
from pathlib import Path
from etl_wore.loaders.sqlite_loader import SqliteLoader
from etl_wore.exceptions import LoadingError

class SqliteIterableTests(unittest.TestCase):
    def test_single_pass_records_and_empty_generator(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "output.db"
            loader = SqliteLoader(str(path), "records")
            try:
                loader.load(iter([]))
                self.assertFalse(path.exists())
                loader.load({"id": number} for number in range(3))
                with sqlite3.connect(path) as conn:
                    self.assertEqual(conn.execute("SELECT id FROM records").fetchall(), [("0",), ("1",), ("2",)])
            finally:
                loader.close()

    def test_generator_failure_does_not_write_partial_batch(self):
        def source():
            yield {"id": 1}
            raise RuntimeError("interrupted")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "output.db"
            with self.assertRaises(LoadingError):
                SqliteLoader(str(path), "records").load(source())
            self.assertFalse(path.exists())
