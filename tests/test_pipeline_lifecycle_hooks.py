import unittest
from unittest.mock import Mock
from etl_wore.pipeline.engine import Pipeline


class PipelineLifecycleHookTest(unittest.TestCase):
    def test_hooks_run_in_order_without_mutating_records_or_metrics(self):
        source=Mock()
        source.extract.return_value=iter([{'id':1},{'id':2}])
        sink=Mock()
        pipeline=Pipeline('hooks').add_extractor(source).add_loader(sink)
        events=[]
        pipeline.hooks.register_on_start(lambda: events.append('start'))
        def record_hook(record):
            events.append(record['id'])
            record['id']=99
        pipeline.hooks.register_on_record(record_hook)
        def finish_hook(summary):
            events.append(('finish',summary['loaded']))
            summary['loaded']=0
        pipeline.hooks.register_on_finish(finish_hook)
        result=pipeline.run()
        self.assertEqual(events,['start',1,2,('finish',2)])
        sink.load.assert_called_once_with([{'id':1},{'id':2}])
        sink.close.assert_called_once()
        self.assertEqual(result.records_loaded,2)
