"""Stably compute log(1 + x) for finite numeric inputs."""
import math

from ._records import FieldTransform, finite_number


class Log1pNumbers(FieldTransform):
    def convert(self, value):
        value = finite_number(value)
        if value <= -1:
            raise ValueError("log1p requires values greater than -1")
        return finite_number(math.log1p(value))
