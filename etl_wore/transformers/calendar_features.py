"""Derive deterministic UTC date/time features for tabular preprocessing."""
import re
from datetime import datetime, timezone

from ..exceptions import TransformationError
from ._records import boolean, field_name, field_mapping, record_copy
from .base import BaseTransformer

PARTS = {"year", "month", "day", "weekday", "hour", "minute", "day_of_year", "iso_week"}
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:\d{2})?)?$")

class CalendarFeatures(BaseTransformer):
    def __init__(self, field, mapping, overwrite=False):
        super().__init__()
        self.field = field_name(field)
        self.mapping = field_mapping(mapping)
        if not set(self.mapping) <= PARTS or len(set(self.mapping.values())) != len(self.mapping):
            raise ValueError("calendar parts must be supported and targets unique")
        self.overwrite = boolean(overwrite, "overwrite")

    def transform(self, record):
        result = record_copy(record)
        if not self.overwrite and set(self.mapping.values()) & result.keys():
            raise TransformationError("Calendar feature target already exists")
        value = result.get(self.field)
        if value is None:
            result.update({target: None for target in self.mapping.values()})
            return result
        try:
            if not isinstance(value, str) or not ISO_DATE.fullmatch(value):
                raise ValueError("expected an ISO calendar date or timestamp")
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            parsed = parsed.astimezone(timezone.utc)
        except (ValueError, OverflowError) as exc:
            raise TransformationError(f"Field {self.field!r}: {exc}") from exc
        features = {"year": parsed.year, "month": parsed.month, "day": parsed.day,
                    "weekday": parsed.weekday(), "hour": parsed.hour, "minute": parsed.minute,
                    "day_of_year": parsed.timetuple().tm_yday, "iso_week": parsed.isocalendar().week}
        result.update({target: features[part] for part, target in self.mapping.items()})
        return result
