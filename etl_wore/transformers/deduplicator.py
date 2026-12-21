"""
Deduplication transformer using key hashes.
"""
from typing import Dict, Any, Optional, List
import math
from .base import BaseTransformer
from ..exceptions import TransformationError

def _freeze(value):
    """Make nested JSON values hashable without depending on mapping order."""
    if isinstance(value, dict):
        if any(not isinstance(key, str) for key in value):
            raise TransformationError("Deduplication object keys must be strings")
        return (dict, frozenset((key, _freeze(item)) for key, item in value.items()))
    if isinstance(value, list):
        return (list, tuple(_freeze(item) for item in value))
    if isinstance(value, float) and not math.isfinite(value):
        raise TransformationError("Deduplication key must contain finite numbers")
    return (type(value), value)


class DeduplicationTransformer(BaseTransformer):
    def __init__(self, key_fields: List[str]):
        super().__init__()
        if not isinstance(key_fields, (list, tuple)) or not key_fields or any(not isinstance(key, str) or not key for key in key_fields):
            raise ValueError("key_fields must be a nonempty sequence of field names")
        if len(set(key_fields)) != len(key_fields):
            raise ValueError("Deduplication key fields must be unique")
        self.key_fields = tuple(key_fields)
        self._seen_keys = set()

    def start_run(self):
        self._seen_keys.clear()

    def transform(self, record: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not isinstance(record, dict):
            raise TransformationError("Record must be an object")
        try:
            composite_key = tuple((k in record, _freeze(record.get(k))) for k in self.key_fields)
            hash(composite_key)
        except (TypeError, RecursionError) as exc:
            raise TransformationError("Deduplication key must be an acyclic hashable value") from exc
        if composite_key in self._seen_keys:
            return None  # Drop duplicate
        self._seen_keys.add(composite_key)
        return record

