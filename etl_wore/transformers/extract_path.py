"""Copy a nested object or array value into a top-level field."""

from ..exceptions import TransformationError
from ._records import boolean, field_name, record_copy
from .base import BaseTransformer


class ExtractPath(BaseTransformer):
    def __init__(self, path, target, required=False, overwrite=False):
        super().__init__()
        if not isinstance(path, (list, tuple)) or not path:
            raise ValueError("path must be a nonempty sequence of object keys or array indices")
        if any(not ((isinstance(item, str) and item)
                   or (type(item) is int and item >= 0)) for item in path):
            raise ValueError("path segments must be nonempty keys or nonnegative integer indices")
        self.path = tuple(path)
        self.target = field_name(target)
        self.required = boolean(required, "required")
        self.overwrite = boolean(overwrite, "overwrite")

    def transform(self, record):
        result = record_copy(record)
        value = result
        for key in self.path:
            if isinstance(key, str) and isinstance(value, dict) and key in value:
                value = value[key]
            elif type(key) is int and isinstance(value, list) and key < len(value):
                value = value[key]
            else:
                if self.required:
                    raise TransformationError(f"Missing object path: {self.path!r}")
                return result
        if self.target in result and not self.overwrite:
            raise TransformationError(f"Target {self.target!r} already exists")
        # Isolate the projected value even from edits to its copy in this output.
        from copy import deepcopy
        result[self.target] = deepcopy(value)
        return result
