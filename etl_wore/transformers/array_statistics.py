"""Summarize finite numeric arrays without coercing booleans or strings."""

from statistics import mean

from ._records import FieldTransform, finite_number


class ArrayStatistics(FieldTransform):
    def convert(self, value):
        if not isinstance(value, list):
            raise ValueError("expected an array")
        if not value:
            return {"count": 0, "min": None, "max": None, "mean": None}
        numbers = [finite_number(item) for item in value]
        average = finite_number(mean(numbers))
        return {"count": len(numbers), "min": min(numbers), "max": max(numbers), "mean": average}
