'''Split delimited categorical labels with predictable whitespace and uniqueness.'''
from ._records import FieldTransform, boolean


class TokenizeFields(FieldTransform):
    def __init__(self, fields, delimiter=",", *, unique=False):
        super().__init__(fields)
        if not isinstance(delimiter, str) or not delimiter:
            raise ValueError("delimiter must be a nonempty string")
        self.delimiter = delimiter
        self.unique = boolean(unique, "unique")

    def convert(self, value):
        if not isinstance(value, str):
            raise ValueError("expected delimited text")
        tokens = [part.strip() for part in value.split(self.delimiter)]
        tokens = [part for part in tokens if part]
        return list(dict.fromkeys(tokens)) if self.unique else tokens
