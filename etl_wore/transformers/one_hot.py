"""Encode a categorical field with a fixed vocabulary and output names."""
from ._records import boolean, field_mapping, field_name, record_copy
from .base import BaseTransformer
from ..exceptions import TransformationError


class OneHotEncode(BaseTransformer):
    def __init__(self, field, categories, unknown="error", overwrite=False):
        super().__init__()
        self.field = field_name(field)
        self.categories = field_mapping(categories)
        if len(set(self.categories.values())) != len(self.categories):
            raise ValueError("one-hot output fields must be unique")
        if unknown not in ("error", "all_zero"):
            raise ValueError("unknown must be error or all_zero")
        self.unknown = unknown
        self.overwrite = boolean(overwrite, "overwrite")

    def transform(self, record):
        result = record_copy(record)
        value = record.get(self.field)
        if not isinstance(value, str) and value is not None:
            raise TransformationError(f"Field {self.field!r}: expected a categorical string")
        if value not in self.categories and self.unknown == "error":
            raise TransformationError(f"Field {self.field!r}: unknown category")
        if not self.overwrite and set(self.categories.values()) & result.keys():
            raise TransformationError("One-hot output field already exists")
        result.update({target: int(value == category) for category, target in self.categories.items()})
        return result
