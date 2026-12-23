"""Project missing/null values to explicit boolean indicator fields."""
from ._records import boolean, field_mapping, record_copy
from .base import BaseTransformer
from ..exceptions import TransformationError


class MissingIndicators(BaseTransformer):
    def __init__(self, mapping, overwrite=False):
        super().__init__()
        self.mapping = field_mapping(mapping)
        if len(set(self.mapping.values())) != len(self.mapping):
            raise ValueError("indicator targets must be unique")
        self.overwrite = boolean(overwrite, "overwrite")

    def transform(self, record):
        result = record_copy(record)
        additions = {target: source not in record or record[source] is None
                     for source, target in self.mapping.items()}
        if not self.overwrite and additions.keys() & result.keys():
            raise TransformationError("Missing-value indicator target already exists")
        result.update(additions)
        return result
