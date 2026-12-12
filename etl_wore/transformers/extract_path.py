"""Copy a nested object value into a top-level field without flattening the record."""

from ..exceptions import TransformationError
from ._records import boolean, field_name, record_copy
from .base import BaseTransformer


class ExtractPath(BaseTransformer):
    def __init__(self, path, target, required=False, overwrite=False):
        super().__init__()
        if not isinstance(path, (list, tuple)) or not path:
            raise ValueError("path must be a nonempty sequence of object keys")
        self.path = tuple(field_name(item) for item in path)
        self.target = field_name(target)
        self.required = boolean(required, "required")
        self.overwrite = boolean(overwrite, "overwrite")

    def transform(self, record):
        result = record_copy(record)
        value = result
        for key in self.path:
            if not isinstance(value, dict) or key not in value:
                if self.required:
                    raise TransformationError(f"Missing object path: {self.path!r}")
                return result
            value = value[key]
        if self.target in result and not self.overwrite:
            raise TransformationError(f"Target {self.target!r} already exists")
        # Isolate the projected value even from edits to its copy in this output.
        from copy import deepcopy
        result[self.target] = deepcopy(value)
        return result
