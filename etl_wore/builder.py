"""Construct pipelines from a closed, validated set of built-in components."""

import io
import math
import os
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlparse

from .exceptions import ConfigurationError
from .extractors.api_extractor import RestApiExtractor
from .extractors.csv_extractor import CsvExtractor
from .extractors.json_extractor import JsonExtractor
from .loaders.csv_loader import CsvLoader
from .loaders.json_loader import JsonLinesLoader
from .loaders.sqlite_loader import SqliteLoader, _identifier_key
from .pipeline.engine import Pipeline
from .transformers.strip_text import StripText
from .transformers.normalize_unicode import NormalizeUnicode
from .transformers.collapse_whitespace import CollapseWhitespace
from .transformers.unescape_html import UnescapeHtml
from .transformers.url_encode import UrlEncode
from .transformers.url_decode import UrlDecode
from .transformers.base64_encode import Base64Encode
from .transformers.base64_decode import Base64Decode
from .transformers.compact_arrays import CompactArrays
from .transformers.unique_arrays import UniqueArrays
from .transformers.sort_arrays import SortArrays
from .transformers.array_statistics import ArrayStatistics
from .transformers.array_quantile import ArrayQuantile
from .transformers.slice_arrays import SliceArrays
from .transformers.value_lengths import ValueLengths
from .transformers.regex_extract import RegexExtract
from .transformers.parse_booleans import ParseBooleans
from .transformers.bucket_numbers import BucketNumbers
from .transformers.tokenize_fields import TokenizeFields
from .transformers.parse_numbers import ParseNumbers
from .transformers.select_fields import SelectFields
from .transformers.drop_fields import DropFields
from .transformers.rename_fields import RenameFields
from .transformers.copy_fields import CopyFields
from .transformers.defaults import DefaultFields
from .transformers.missing_indicators import MissingIndicators
from .transformers.constants import ConstantFields
from .transformers.coalesce import CoalesceFields
from .transformers.require_fields import RequireFields
from .transformers.filter_value import FilterValue
from .transformers.filter_range import FilterRange
from .transformers.extract_path import ExtractPath
from .transformers.map_values import MapValues
from .transformers.one_hot import OneHotEncode
from .transformers.string_case import StringCase
from .transformers.replace_text import ReplaceText
from .transformers.regex_replace import RegexReplace
from .transformers.split_text import SplitText
from .transformers.join_text import JoinText
from .transformers.truncate_text import TruncateText
from .transformers.scale_numbers import ScaleNumbers
from .transformers.ratio_fields import RatioFields
from .transformers.log1p_numbers import Log1pNumbers
from .transformers.standardize_numbers import StandardizeNumbers
from .transformers.round_numbers import RoundNumbers
from .transformers.clamp_numbers import ClampNumbers
from .transformers.parse_json import ParseJsonFields
from .transformers.encode_json import EncodeJsonFields
from .transformers.flatten import FlattenRecord
from .transformers.unflatten import UnflattenRecord
from .transformers.hash_fields import HashFields
from .transformers.date_normalizer import DateNormalizer
from .transformers.calendar_features import CalendarFeatures
from .transformers.deduplicator import DeduplicationTransformer
from .transformers.sanitizer import DataSanitizer
from .transformers.schema_validator import SchemaValidator


def _string(value):
    return isinstance(value, str) and bool(value.strip())


def _boolean(value):
    return isinstance(value, bool)


def _positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _positive_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value > 0
    )


def _strings(value):
    return isinstance(value, list) and all(_string(item) for item in value)


def _delimiter(value):
    return isinstance(value, str) and len(value) == 1 and value not in '"\r\n\0'


def _encoding(value):
    if not _string(value):
        return False
    try:
        with io.TextIOWrapper(io.BytesIO(), encoding=value):
            return True
    except (LookupError, ValueError):
        return False


def _headers(value):
    return isinstance(value, dict) and all(
        _string(key) and isinstance(item, str) for key, item in value.items()
    )


def _http_url(value):
    if not _string(value):
        return False
    try:
        parts = urlparse(value)
        return parts.scheme in {"http", "https"} and bool(parts.hostname)
    except ValueError:
        return False


_SCHEMA_TYPES = {"str": str, "int": int, "float": float, "bool": bool}


def _schema(value):
    return (
        isinstance(value, dict)
        and bool(value)
        and all(
            _string(key) and isinstance(kind, str) and kind in _SCHEMA_TYPES
            for key, kind in value.items()
        )
    )


def _schema_validator(schema, drop_invalid=False):
    return SchemaValidator(
        {key: _SCHEMA_TYPES[kind] for key, kind in schema.items()}, drop_invalid=drop_invalid
    )


# Entries are (constructor, required options, option validators). No dynamic imports.
_EXTRACTORS = {
    "rest": (
        RestApiExtractor,
        ["endpoint"],
        {
            "endpoint": _http_url,
            "headers": _headers,
            "page_param": _string,
            "max_pages": _positive_int,
            "timeout": _positive_number,
        },
    ),
    "json": (
        JsonExtractor,
        ["filepath"],
        {"filepath": _string, "is_lines": _boolean, "encoding": _encoding},
    ),
    "csv": (
        CsvExtractor,
        ["filepath"],
        {"filepath": _string, "delimiter": _delimiter, "encoding": _encoding},
    ),
}
_TRANSFORMERS = {
    'parse_numbers': (ParseNumbers, ['fields'], {'fields': _strings}),
    'tokenize_fields': (TokenizeFields, ['fields'], {'fields': _strings, 'delimiter': _string, 'unique': _boolean}),
    'bucket_numbers': (BucketNumbers, ['fields', 'cut_points'], {'fields': _strings, 'cut_points': lambda value: isinstance(value, list)}),
    'parse_booleans': (ParseBooleans, ['fields'], {'fields': _strings}),
    'regex_extract': (RegexExtract, ['fields', 'pattern'], {'fields': _strings, 'pattern': lambda value: True, 'group': lambda value: True}),
    'value_lengths': (ValueLengths, ['fields'], {'fields': _strings}),
    'slice_arrays': (SliceArrays, ['fields'], {'fields': _strings, 'start': lambda value: True, 'stop': lambda value: True, 'step': lambda value: True}),
    'sort_arrays': (SortArrays, ['fields'], {'fields': _strings, 'descending': lambda value: True}),
    'array_statistics': (ArrayStatistics, ['fields'], {'fields': _strings}),
    'array_quantile': (ArrayQuantile, ['fields', 'quantile'], {'fields': _strings, 'quantile': lambda value: True}),
    'unique_arrays': (UniqueArrays, ['fields'], {'fields': _strings}),
    'compact_arrays': (CompactArrays, ['fields'], {'fields': _strings}),
    'base64_decode': (Base64Decode, ['fields'], {'fields': _strings}),
    'base64_encode': (Base64Encode, ['fields'], {'fields': _strings}),
    'url_decode': (UrlDecode, ['fields'], {'fields': _strings}),
    'url_encode': (UrlEncode, ['fields'], {'fields': _strings}),
    'unescape_html': (UnescapeHtml, ['fields'], {'fields': _strings}),
    'collapse_whitespace': (CollapseWhitespace, ['fields'], {'fields': _strings}),
    'normalize_unicode': (NormalizeUnicode, ['fields'], {'fields': _strings, 'form': lambda value: True}),
    'strip_text': (StripText, ['fields'], {'fields': _strings}),
    'hash_fields': (HashFields, ['fields', 'target'], {'fields': lambda value: True, 'target': lambda value: True, 'algorithm': lambda value: True}),
    'unflatten': (UnflattenRecord, [], {'separator': lambda value: True}),
    'flatten': (FlattenRecord, [], {'separator': lambda value: True}),
    'encode_json': (EncodeJsonFields, ['fields'], {'fields': lambda value: True, 'sort_keys': lambda value: True}),
    'parse_json': (ParseJsonFields, ['fields'], {'fields': lambda value: True}),
    'clamp_numbers': (ClampNumbers, ['fields'], {'fields': lambda value: True, 'minimum': lambda value: True, 'maximum': lambda value: True}),
    'round_numbers': (RoundNumbers, ['fields'], {'fields': lambda value: True, 'digits': lambda value: True}),
    'scale_numbers': (ScaleNumbers, ['fields'], {'fields': lambda value: True, 'factor': lambda value: True, 'offset': lambda value: True}),
    'standardize_numbers': (StandardizeNumbers, ['statistics'], {'statistics': lambda value: isinstance(value, dict)}),
    'log1p_numbers': (Log1pNumbers, ['fields'], {'fields': _strings}),
    'ratio_fields': (RatioFields, ['numerator', 'denominator', 'target'], {'numerator': _string, 'denominator': _string, 'target': _string, 'zero': _string, 'overwrite': _boolean}),
    'truncate_text': (TruncateText, ['fields', 'max_length'], {'fields': lambda value: True, 'max_length': lambda value: True}),
    'join_text': (JoinText, ['fields'], {'fields': lambda value: True, 'separator': lambda value: True}),
    'split_text': (SplitText, ['fields', 'separator'], {'fields': lambda value: True, 'separator': lambda value: True, 'maxsplit': lambda value: True}),
    'regex_replace': (RegexReplace, ['fields', 'pattern', 'replacement'], {'fields': lambda value: True, 'pattern': lambda value: True, 'replacement': lambda value: True, 'count': lambda value: True}),
    'replace_text': (ReplaceText, ['fields', 'old', 'new'], {'fields': lambda value: True, 'old': lambda value: True, 'new': lambda value: True, 'count': lambda value: True}),
    'string_case': (StringCase, ['fields'], {'fields': lambda value: True, 'mode': lambda value: True}),
    'map_values': (MapValues, ['field', 'mapping'], {'field': lambda value: True, 'mapping': lambda value: True, 'strict': lambda value: True}),
    'one_hot': (OneHotEncode, ['field', 'categories'], {'field': _string, 'categories': lambda value: isinstance(value, dict), 'unknown': _string, 'overwrite': _boolean}),
    'filter_value': (FilterValue, ['field', 'value'], {'field': lambda value: True, 'value': lambda value: True, 'exclude': lambda value: True}),
    'filter_range': (FilterRange, ['field'], {'field': _string, 'minimum': lambda value: True, 'maximum': lambda value: True}),
    'extract_path': (ExtractPath, ['path', 'target'], {'path': lambda value: isinstance(value, list) and bool(value) and all(_string(item) or (type(item) is int and item >= 0) for item in value), 'target': _string, 'required': _boolean, 'overwrite': _boolean}),
    'require_fields': (RequireFields, ['fields'], {'fields': lambda value: True, 'drop_invalid': lambda value: True, 'allow_null': lambda value: True}),
    'coalesce': (CoalesceFields, ['fields', 'target'], {'fields': lambda value: True, 'target': lambda value: True, 'skip_empty': lambda value: True}),
    'constants': (ConstantFields, ['values'], {'values': lambda value: True, 'overwrite': lambda value: True}),
    'defaults': (DefaultFields, ['values'], {'values': lambda value: True, 'replace_null': lambda value: True}),
    'missing_indicators': (MissingIndicators, ['mapping'], {'mapping': lambda value: isinstance(value, dict), 'overwrite': _boolean}),
    'copy_fields': (CopyFields, ['mapping'], {'mapping': lambda value: True, 'overwrite': lambda value: True}),
    'rename_fields': (RenameFields, ['mapping'], {'mapping': lambda value: True}),
    'drop_fields': (DropFields, ['fields'], {'fields': lambda value: True}),
    'select_fields': (SelectFields, ['fields'], {'fields': lambda value: True, 'require_all': lambda value: True}),
    "calendar_features": (CalendarFeatures, ["field", "mapping"], {"field": _string, "mapping": lambda value: isinstance(value, dict), "overwrite": _boolean}),
    "dates": (
        DateNormalizer,
        ["date_fields"],
        {"date_fields": lambda value: _strings(value) and bool(value), "output_format": _string, "input_format": _string},
    ),
    "deduplicate": (
        DeduplicationTransformer,
        ["key_fields"],
        {"key_fields": lambda value: _strings(value) and bool(value)},
    ),
    "schema": (_schema_validator, ["schema"], {"schema": _schema, "drop_invalid": _boolean}),
    "sanitize": (DataSanitizer, [], {"strip_strings": _boolean, "mask_fields": _strings}),
}
_LOADERS = {
    "sqlite": (
        SqliteLoader,
        ["db_path", "table_name"],
        {"db_path": _string, "table_name": _string},
    ),
    "jsonl": (JsonLinesLoader, ["output_path"], {"output_path": _string}),
    "csv": (CsvLoader, ["output_path"], {"output_path": _string, "delimiter": _delimiter}),
}


def validate_spec(spec):
    """Validate the pipeline envelope without opening sources or destinations."""
    if not isinstance(spec, dict):
        raise ConfigurationError("Pipeline specification must be a mapping")
    unknown = set(spec) - {"name", "batch_size", "extractors", "transformers", "loaders"}
    if unknown:
        raise ConfigurationError(f"Unknown pipeline options: {sorted(map(str, unknown))}")
    if not _string(spec.get("name")):
        raise ConfigurationError("name must be a nonempty string")
    if not _positive_int(spec.get("batch_size", 500)):
        raise ConfigurationError("batch_size must be a positive integer")
    for section in ("extractors", "transformers", "loaders"):
        entries = spec.get(section, [])
        if not isinstance(entries, list):
            raise ConfigurationError(f"{section} must be a list")
        if section != "transformers" and not entries:
            raise ConfigurationError(f"{section} must contain at least one component")
        for index, entry in enumerate(entries):
            if not isinstance(entry, dict) or not _string(entry.get("type")):
                raise ConfigurationError(
                    f"{section}[{index}] must be a mapping with a nonempty type"
                )


def _component(entry, registry, location, base_dir=None):
    kind = entry["type"]
    if kind not in registry:
        raise ConfigurationError(f"{location}: unsupported component type {kind!r}")
    constructor, required, validators = registry[kind]
    options = {key: deepcopy(value) for key, value in entry.items() if key != "type"}
    unknown = set(options) - set(validators)
    if unknown:
        raise ConfigurationError(f"{location}: unknown options {sorted(map(str, unknown))}")
    for name in required:
        if name not in options:
            raise ConfigurationError(f"{location}: missing required option {name}")
    for name, value in options.items():
        try:
            valid = validators[name](value)
        except (TypeError, ValueError, OverflowError):
            valid = False
        if not valid:
            raise ConfigurationError(f"{location}: invalid option {name}")
    if base_dir is not None:
        for name in ("filepath", "output_path", "db_path"):
            if name in options:
                if name == "db_path" and options[name] == ":memory:":
                    continue
                try:
                    options[name] = str((Path(base_dir) / options[name]).resolve())
                except (OSError, ValueError, RuntimeError) as exc:
                    raise ConfigurationError(f"{location}: invalid {name}: {exc}") from exc
    try:
        return constructor(**options)
    except (TypeError, ValueError) as exc:
        raise ConfigurationError(f"{location}: {exc}") from exc


def _same_path(left, right):
    try:
        if Path(left).resolve() == Path(right).resolve():
            return True
    except (OSError, ValueError, RuntimeError) as exc:
        raise ConfigurationError(f"Invalid file path: {exc}") from exc
    try:
        return os.path.samefile(left, right)
    except OSError:
        return False


def _validate_destinations(pipeline):
    sources = [source.filepath for source in pipeline.extractors if hasattr(source, "filepath")]
    destinations = []
    for sink in pipeline.loaders:
        target = getattr(sink, "output_path", getattr(sink, "db_path", None))
        if isinstance(sink, SqliteLoader) and target == ":memory:":
            continue  # Each connection owns a distinct in-memory database.
        if any(_same_path(source, target) for source in sources):
            raise ConfigurationError("An output destination must not overwrite an input source")
        for previous in destinations:
            previous_target = getattr(previous, "output_path", getattr(previous, "db_path", None))
            if _same_path(target, previous_target):
                distinct_tables = (
                    isinstance(sink, SqliteLoader)
                    and isinstance(previous, SqliteLoader)
                    and _identifier_key(sink.table_name) != _identifier_key(previous.table_name)
                )
                if not distinct_tables:
                    raise ConfigurationError("Output destinations must be distinct")
        destinations.append(sink)


def build_pipeline(spec, base_dir=None):
    """Build components without reading records, writing outputs or making network requests."""
    validate_spec(spec)
    base_dir = Path.cwd() if base_dir is None else Path(base_dir)
    pipeline = Pipeline(spec["name"], batch_size=spec.get("batch_size", 500))
    for section, registry, add in (
        ("extractors", _EXTRACTORS, pipeline.add_extractor),
        ("transformers", _TRANSFORMERS, pipeline.add_transformer),
        ("loaders", _LOADERS, pipeline.add_loader),
    ):
        for index, entry in enumerate(spec.get(section, [])):
            add(_component(entry, registry, f"{section}[{index}]", base_dir=base_dir))
    _validate_destinations(pipeline)
    return pipeline
