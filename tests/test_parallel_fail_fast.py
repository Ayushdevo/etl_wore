import unittest
from unittest.mock import Mock
from etl_wore.pipeline.parallel import ParallelBatchLoader


class ParallelFailFastTest(unittest.TestCase):
    def test_known_failed_worker_prevents_additional_sink_writes(self):
        destination=Mock()
        destination.load.side_effect=ValueError('worker failed')
        loader=ParallelBatchLoader(destination,max_workers=1)
        loader.load([{'id':1}])
        loader.load([{'id':2}])
        with self.assertRaisesRegex(ValueError,'worker failed'):
            loader.load([{'id':3}])
        with self.assertRaisesRegex(ValueError,'worker failed'):
            loader.close()
        self.assertEqual(destination.load.call_count,2)
        destination.close.assert_called_once()
