import unittest
from etl_wore.exceptions import TransformationError
from etl_wore.transformers.bucket_numbers import BucketNumbers

class BucketNumberTests(unittest.TestCase):
    def test_boundaries_and_nulls(self):
        bucket = BucketNumbers(["value"], [0, 10, 20])
        for value, expected in ((-1,0),(0,1),(9.99,1),(10,2),(20,3),(None,None)):
            self.assertEqual(bucket.transform({"value":value})["value"], expected)
        self.assertEqual(bucket.transform({"other":1}), {"other":1})

    def test_invalid_bounds_or_observations_are_rejected(self):
        for cuts in ([],[1,1],[2,1],[False,2],[0,float("inf")]):
            with self.assertRaises(ValueError):
                BucketNumbers(["x"], cuts)
        with self.assertRaises(TransformationError):
            BucketNumbers(["x"], [0]).transform({"x": "1"})
