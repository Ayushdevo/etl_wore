import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import Mock
from etl_wore.pipeline.parallel import ParallelBatchLoader

class ParallelCloseBarrierTests(unittest.TestCase):
    def test_second_close_waits_for_the_underlying_flush(self):
        entered, release = Event(), Event()
        base = Mock()
        def close():
            entered.set()
            self.assertTrue(release.wait(3))
        base.close.side_effect = close
        loader = ParallelBatchLoader(base, max_workers=1)
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(loader.close)
            self.assertTrue(entered.wait(3))
            second = pool.submit(loader.close)
            try:
                with self.assertRaises(TimeoutError):
                    second.result(timeout=0.05)
            finally:
                release.set()
            first.result(timeout=3)
            second.result(timeout=3)
        base.close.assert_called_once()
