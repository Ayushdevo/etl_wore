import unittest
from etl_wore.transformers.deduplicator import DeduplicationTransformer
from etl_wore.exceptions import TransformationError


class DedupNonfiniteKeysTest(unittest.TestCase):
    def test_invalid_float_keys_fail_at_any_nested_depth(self):
        transformer=DeduplicationTransformer(['id'])
        for value in (float('nan'),float('inf'),{'nested':[float('-inf')]}):
            with self.subTest(value=value), self.assertRaisesRegex(TransformationError,'finite'):
                transformer.transform({'id':value})

    def test_valid_nested_identity_remains_deterministic(self):
        transformer=DeduplicationTransformer(['id'])
        self.assertIsNotNone(transformer.transform({'id':{'x':[1,2]}}))
        self.assertIsNone(transformer.transform({'id':{'x':[1,2]}}))
