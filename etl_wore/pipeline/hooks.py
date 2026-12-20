"""
Lifecycle hooks and callbacks for pipeline execution events.
"""
from typing import Callable, List, Dict, Any
from copy import deepcopy

class PipelineHooks:
    def __init__(self):
        self._on_start: List[Callable[[], None]] = []
        self._on_record: List[Callable[[Dict[str, Any]], None]] = []
        self._on_finish: List[Callable[[Dict[str, Any]], None]] = []

    def register_on_start(self, callback: Callable[[], None]):
        self._on_start.append(callback)

    def register_on_record(self, callback: Callable[[Dict[str, Any]], None]):
        self._on_record.append(callback)

    def register_on_finish(self, callback: Callable[[Dict[str, Any]], None]):
        self._on_finish.append(callback)

    def trigger_start(self):
        for cb in tuple(self._on_start):
            cb()

    def trigger_record(self, record: Dict[str, Any]):
        for cb in tuple(self._on_record):
            cb(deepcopy(record))

    def trigger_finish(self, summary: Dict[str, Any]):
        for cb in tuple(self._on_finish):
            cb(deepcopy(summary))
