import unittest
from etl_wore.transformers.deduplicator import DeduplicationTransformer
from etl_wore.exceptions import TransformationError

class DedupMappingTests(unittest.TestCase):
    def test_nonstring_keys_and_duplicate_field_configuration_are_rejected(self):
        with self.assertRaises(ValueError):
            DeduplicationTransformer(["key", "key"])
        transformer = DeduplicationTransformer(["key"])
        for value in ({True: "x"}, {"nested": {1: "x"}}):
            with self.assertRaises(TransformationError):
                transformer.transform({"key": value})
        self.assertIsNotNone(transformer.transform({"key": {"1": "x"}}))
        self.assertIsNone(transformer.transform({"key": {"1": "x"}}))
