"""
CSV destination loader.
"""
import csv
import io
import os
from threading import Lock
from typing import List, Dict, Any
from .base import BaseLoader
from ..exceptions import LoadingError

class CsvLoader(BaseLoader):
    def __init__(self, output_path: str, delimiter: str = ","):
        super().__init__(name=f"CsvLoader({os.path.basename(output_path)})")
        self.output_path = output_path
        if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in '"\r\n\0':
            raise ValueError("delimiter must be one non-control character")
        self.delimiter = delimiter
        self._initialized = False
        self._lock = Lock()

    def load(self, records: List[Dict[str, Any]]):
        with self._lock:
            self._append_records(records)

    def _append_records(self, records):
        try:
            records = list(records)
            if not records:
                return
            if any(not isinstance(record, dict) for record in records):
                raise ValueError("CSV records must be objects")
            os.makedirs(os.path.dirname(os.path.abspath(self.output_path)), exist_ok=True)
            headers = list(records[0].keys())
            has_content = os.path.exists(self.output_path) and os.path.getsize(self.output_path) > 0
            if has_content:
                with open(self.output_path, newline="", encoding="utf-8-sig") as existing:
                    existing_headers = next(csv.reader(existing, delimiter=self.delimiter, strict=True), None)
                if existing_headers is None:
                    has_content = False
                else:
                    headers = existing_headers
            if not headers or any(not isinstance(name, str) or not name.strip() for name in headers) or len(set(headers)) != len(headers):
                raise ValueError("CSV column names must be nonempty, unique strings")
            # Validate the whole batch before appending any rows.
            header_names = set(headers)
            if any(record.keys() - header_names for record in records):
                raise ValueError("Record contains columns absent from the CSV header")
            mode = "a" if has_content else "w"
            write_header = not has_content

            needs_separator = False
            if has_content:
                with open(self.output_path, "rb") as existing:
                    existing.seek(-1, os.SEEK_END)
                    needs_separator = existing.read(1) not in (b"\n", b"\r")
            # Serialize and encode the full batch before opening the destination.
            buffer = io.StringIO(newline='')
            writer = csv.DictWriter(buffer, fieldnames=headers, delimiter=self.delimiter)
            if write_header:
                writer.writeheader()
            writer.writerows(records)
            text = buffer.getvalue()
            if '\x00' in text:
                raise ValueError('CSV output must not contain NUL bytes')
            text.encode('utf-8')
            with open(self.output_path, mode=mode, newline="", encoding="utf-8") as f:
                if needs_separator:
                    f.write("\n")
                f.write(text)

            self._initialized = True
        except Exception as e:
            raise LoadingError(f"Failed to write CSV records to {self.output_path}: {e}") from e

