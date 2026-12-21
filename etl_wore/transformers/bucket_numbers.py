'''Assign a finite number to an ordered interval index using explicit cut points.'''
from bisect import bisect_right
from ._records import FieldTransform, finite_number


class BucketNumbers(FieldTransform):
    '''An exact cut point belongs to the upper bin: [cut, next_cut).'''
    def __init__(self, fields, cut_points):
        super().__init__(fields)
        if not isinstance(cut_points, (tuple, list)) or not cut_points:
            raise ValueError("cut_points must be a nonempty ordered sequence")
        self.cut_points = tuple(finite_number(value) for value in cut_points)
        if any(a >= b for a, b in zip(self.cut_points, self.cut_points[1:])):
            raise ValueError("cut_points must be strictly increasing")

    def convert(self, value):
        return bisect_right(self.cut_points, finite_number(value))
