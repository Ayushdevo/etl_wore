"""Apply fixed training-set means and positive standard deviations."""
from ._records import field_name, finite_number, record_copy
from .base import BaseTransformer
from ..exceptions import TransformationError


class StandardizeNumbers(BaseTransformer):
    def __init__(self, statistics):
        super().__init__()
        if not isinstance(statistics, dict) or not statistics:
            raise ValueError("statistics must map fields to mean and std")
        self.statistics = {}
        for field, stats in statistics.items():
            field_name(field)
            if not isinstance(stats, dict) or set(stats) != {"mean", "std"}:
                raise ValueError("each field requires mean and std")
            mean, std = finite_number(stats["mean"]), finite_number(stats["std"])
            if std <= 0:
                raise ValueError("std must be positive")
            self.statistics[field] = (mean, std)

    def transform(self, record):
        result = record_copy(record)
        for field, (mean, std) in self.statistics.items():
            if field not in result or result[field] is None:
                continue
            try:
                result[field] = finite_number((finite_number(result[field]) - mean) / std)
            except (TypeError, ValueError, OverflowError) as exc:
                raise TransformationError(f"Field {field!r}: {exc}") from exc
        return result
