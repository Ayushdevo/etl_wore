"""
Core Pipeline execution engine.
"""

from copy import deepcopy
from typing import List

from ..exceptions import ExtractionError, TransformationError
from ..extractors.base import BaseExtractor
from ..loaders.base import BaseLoader
from ..logger import setup_logger
from ..transformers.base import BaseTransformer
from .context import PipelineContext
from .hooks import PipelineHooks

logger = setup_logger("etl_wore.pipeline.engine")


class Pipeline:
    def __init__(self, name: str, batch_size: int = 500):
        if isinstance(batch_size, bool) or not isinstance(batch_size, int) or batch_size < 1:
            raise ValueError("batch_size must be a positive integer")
        self.name = name
        self.batch_size = batch_size
        self.extractors: List[BaseExtractor] = []
        self.transformers: List[BaseTransformer] = []
        self.loaders: List[BaseLoader] = []
        self.hooks = PipelineHooks()

    def add_extractor(self, extractor: BaseExtractor) -> "Pipeline":
        if any(item is extractor for item in self.extractors):
            raise ValueError("Component instance is already registered")
        self.extractors.append(extractor)
        return self

    def add_transformer(self, transformer: BaseTransformer) -> "Pipeline":
        if any(item is transformer for item in self.transformers):
            raise ValueError("Component instance is already registered")
        self.transformers.append(transformer)
        return self

    def add_loader(self, loader: BaseLoader) -> "Pipeline":
        if any(item is loader for item in self.loaders):
            raise ValueError("Component instance is already registered")
        self.loaders.append(loader)
        return self

    def run(self) -> PipelineContext:
        ctx = PipelineContext(self.name)
        logger.info(f"Starting pipeline '{self.name}'...")

        run_completed = False
        try:
            self.hooks.trigger_start()
            for transformer in self.transformers:
                if isinstance(transformer, BaseTransformer):
                    transformer.start_run()
            batch = []
            for extractor in self.extractors:
                iterator = iter(extractor.extract())
                iteration_completed = False
                try:
                    for record in iterator:
                        ctx.records_extracted += 1
                        if not isinstance(record, dict):
                            raise ExtractionError("Extractor records must be objects")
                        curr = deepcopy(record)
                        for transformer in self.transformers:
                            curr = transformer.transform(curr)
                            if curr is None:
                                ctx.records_dropped += 1
                                break
                            if not isinstance(curr, dict):
                                raise TransformationError("Transformers must return an object or None")
                        if curr is not None:
                            ctx.records_transformed += 1
                            self.hooks.trigger_record(curr)
                            batch.append(deepcopy(curr))

                        if len(batch) >= self.batch_size:
                            self._flush_batch(batch, ctx)
                            batch = []
                    iteration_completed = True
                finally:
                    close = getattr(iterator, "close", None)
                    if close is not None:
                        try:
                            close()
                        except Exception:
                            if iteration_completed:
                                raise

            if batch:
                self._flush_batch(batch, ctx)
            run_completed = True

        finally:
            # Attempt every close, preserve an active processing error, and finalize metrics.
            close_error = None
            for loader in self.loaders:
                try:
                    loader.close()
                except Exception as exc:
                    if close_error is None:
                        close_error = exc
            ctx.finish()
            if close_error is not None and run_completed:
                raise close_error

        self.hooks.trigger_finish(ctx.summary())
        logger.info(f"Pipeline '{self.name}' finished. Stats: {ctx.summary()}")
        return ctx

    def _flush_batch(self, batch: List, ctx: PipelineContext):
        for loader in self.loaders:
            loader.load(deepcopy(batch))
        if self.loaders:
            ctx.records_loaded += len(batch)
