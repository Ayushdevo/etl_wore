"""
CSV file extractor with delimiter sniffing.
"""
import csv
import os
from typing import Generator, Dict, Any
from .base import BaseExtractor
from ..exceptions import ExtractionError

_DELIMITERS = ",;\t|"


def _header_delimiter(sample):
    """Recover an unambiguous delimiter when a malformed row defeats Sniffer."""
    header = next((line for line in sample.replace("\r\n", "\n").replace("\r", "\n").split("\n") if line), "")
    candidates = []
    for delimiter in _DELIMITERS:
        try:
            row = next(csv.reader([header], delimiter=delimiter, strict=True))
        except csv.Error:
            continue
        if len(row) > 1:
            candidates.append(delimiter)
    return candidates[0] if len(candidates) == 1 else ","


class CsvExtractor(BaseExtractor):
    def __init__(self, filepath: str, delimiter: str = None, encoding: str = "utf-8-sig"):
        super().__init__(name=f"CsvExtractor({os.path.basename(filepath)})")
        self.filepath = filepath
        if delimiter is not None and (not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in '"\r\n\0'):
            raise ValueError("delimiter must be one non-control character or None")
        self.delimiter = delimiter
        self.encoding = encoding

    def extract(self) -> Generator[Dict[str, Any], None, None]:
        if not os.path.isfile(self.filepath):
            raise ExtractionError(f"CSV file not found: {self.filepath}")

        try:
            with open(self.filepath, mode="r", encoding=self.encoding, newline="") as f:
                if not self.delimiter:
                    sample = f.read(2048)
                    next_character = f.read(1)
                    if next_character:
                        # Avoid sniffing a partial row. If the first line itself
                        # exceeds the sample size, use that complete line.
                        boundary = max(sample.rfind("\n"), sample.rfind("\r"))
                        if boundary >= 0:
                            sample = sample[:boundary + 1]
                        elif next_character in "\r\n":
                            sample += next_character
                        else:
                            sample += next_character + f.readline(csv.field_size_limit())
                    f.seek(0)
                    if not sample:
                        return
                    try:
                        delimiter = csv.Sniffer().sniff(sample, delimiters=_DELIMITERS).delimiter
                    except csv.Error:
                        delimiter = _header_delimiter(sample)
                else:
                    delimiter = self.delimiter

                reader = csv.DictReader(f, delimiter=delimiter, strict=True)
                while reader.fieldnames == []:
                    reader.fieldnames = next(reader.reader, None)
                    if reader.fieldnames is None:
                        return
                headers = reader.fieldnames
                if headers is not None and (any(not name.strip() or "\x00" in name for name in headers) or len(set(headers)) != len(headers)):
                    raise ExtractionError("CSV column names must be nonempty and unique")
                for row_idx, row in enumerate(reader):
                    if None in row or any(value is None for value in row.values()):
                        raise ExtractionError(f"CSV record at line {reader.line_num} does not match the header width")
                    if any("\x00" in value for value in row.values()):
                        raise ExtractionError(f"CSV record at line {reader.line_num} contains a NUL byte")
                    yield dict(row)
        except Exception as e:
            raise ExtractionError(f"Error reading CSV {self.filepath}: {e}") from e

