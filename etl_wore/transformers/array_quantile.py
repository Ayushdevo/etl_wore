"""Extract a configured quantile from finite numeric arrays."""
from ._records import FieldTransform, finite_number


class ArrayQuantile(FieldTransform):
    def __init__(self, fields, quantile):
        super().__init__(fields)
        self.quantile = finite_number(quantile)
        if not 0 <= self.quantile <= 1:
            raise ValueError("quantile must be between zero and one")

    def convert(self, value):
        if not isinstance(value, list):
            raise ValueError("expected an array")
        if not value:
            return None
        values = sorted(finite_number(item) for item in value)
        position = (len(values) - 1) * self.quantile
        low = int(position)
        fraction = position - low
        if fraction == 0:
            return values[low]
        return finite_number((1 - fraction) * values[low] + fraction * values[low + 1])
