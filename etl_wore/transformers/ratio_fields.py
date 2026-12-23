"""Derive a ratio from two aligned numeric input fields."""
from ._records import boolean, field_name, finite_number, record_copy
from .base import BaseTransformer
from ..exceptions import TransformationError


class RatioFields(BaseTransformer):
    def __init__(self, numerator, denominator, target, zero="error", overwrite=False):
        super().__init__()
        self.numerator = field_name(numerator)
        self.denominator = field_name(denominator)
        self.target = field_name(target)
        if zero not in ("error", "null"):
            raise ValueError("zero must be error or null")
        self.zero = zero
        self.overwrite = boolean(overwrite, "overwrite")

    def transform(self, record):
        result = record_copy(record)
        if self.target in result and not self.overwrite:
            raise TransformationError(f"Target {self.target!r} already exists")
        try:
            numerator, denominator = result.get(self.numerator), result.get(self.denominator)
            if numerator is None or denominator is None:
                value = None
            else:
                numerator, denominator = finite_number(numerator), finite_number(denominator)
                if denominator == 0:
                    if self.zero == "error":
                        raise ValueError("denominator is zero")
                    value = None
                else:
                    value = finite_number(numerator / denominator)
        except (TypeError, ValueError, OverflowError) as exc:
            raise TransformationError(f"Ratio {self.target!r}: {exc}") from exc
        result[self.target] = value
        return result
