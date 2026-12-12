"""Keep records within inclusive numeric bounds."""

from ..exceptions import TransformationError
from ._records import field_name, finite_number, record_copy
from .base import BaseTransformer


class FilterRange(BaseTransformer):
    def __init__(self, field, minimum=None, maximum=None):
        super().__init__()
        self.field = field_name(field)
        self.minimum = finite_number(minimum) if minimum is not None else None
        self.maximum = finite_number(maximum) if maximum is not None else None
        if self.minimum is None and self.maximum is None:
            raise ValueError("filter_range requires at least one bound")
        if self.minimum is not None and self.maximum is not None and self.minimum > self.maximum:
            raise ValueError("minimum must not exceed maximum")

    def transform(self, record):
        out = record_copy(record)
        value = out.get(self.field)
        if value is None:
            return None
        try:
            value = finite_number(value)
        except ValueError as exc:
            raise TransformationError(f"Field {self.field!r}: {exc}") from exc
        if (self.minimum is not None and value < self.minimum
                or self.maximum is not None and value > self.maximum):
            return None
        return out
