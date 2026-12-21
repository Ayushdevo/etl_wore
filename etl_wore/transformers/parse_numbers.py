'''Parse finite decimal text into numeric values without accepting booleans.'''
import re
from ._records import FieldTransform, finite_number

DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


class ParseNumbers(FieldTransform):
    '''Preserve numbers and nulls; fail on invalid or non-finite numeric text.'''
    def convert(self, value):
        if isinstance(value, str):
            text = value.strip()
            if DECIMAL.fullmatch(text) is None:
                raise ValueError("expected decimal numeric text")
            value = float(text) if any(mark in text for mark in ".eE") else int(text)
        return finite_number(value)
