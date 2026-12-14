"""
Date Normalizer to standard ISO 8601 formatting.
"""
import warnings
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
import dateutil.parser
from .base import BaseTransformer
from ._records import record_copy

def _parse_complete_date(value):
    # dateutil fills missing calendar fields from its default datetime.
    # Different default years, months and days reveal whether it guessed
    # any field. Both use midnight, which is still allowed for date-only input.
    primary = dateutil.parser.parse(value, default=datetime(2000, 1, 1))
    alternate = dateutil.parser.parse(value, default=datetime(2004, 2, 2))
    if primary.date() != alternate.date():
        raise ValueError("Expected an explicit year, month, and day")
    return primary


class DateNormalizer(BaseTransformer):
    def __init__(self, date_fields: List[str], output_format: str = "%Y-%m-%dT%H:%M:%SZ",
                 input_format: Optional[str] = None):
        super().__init__()
        if not isinstance(date_fields, (list, tuple)) or not date_fields or any(not isinstance(field, str) or not field for field in date_fields):
            raise ValueError("date_fields must be a nonempty sequence of field names")
        if not isinstance(output_format, str) or not output_format:
            raise ValueError("output_format must be a nonempty string")
        if input_format is not None and (not isinstance(input_format, str) or not input_format.strip()):
            raise ValueError("input_format must be a nonempty string")
        self.input_format = input_format
        self.date_fields = tuple(dict.fromkeys(date_fields))
        self.output_format = output_format

    def transform(self, record: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        out = record_copy(record)
        for field in self.date_fields:
            raw_val = out.get(field)
            if raw_val:
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("error", dateutil.parser.UnknownTimezoneWarning)
                        parsed = (
                            datetime.strptime(str(raw_val), self.input_format)
                            if self.input_format is not None else _parse_complete_date(str(raw_val))
                        )
                    if parsed.tzinfo is None:
                        parsed = parsed.replace(tzinfo=timezone.utc)
                    parsed = parsed.astimezone(timezone.utc)
                    out[field] = parsed.strftime(self.output_format)
                except (ValueError, OverflowError, dateutil.parser.UnknownTimezoneWarning):
                    pass
        return out
