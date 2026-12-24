# etl_wore

> Lightweight, extensible ETL (Extract, Transform, Load) Workflow and Orchestration Engine in Python.

[![CI](https://github.com/Ayushdevo/etl_wore/actions/workflows/ci.yml/badge.svg)](https://github.com/Ayushdevo/etl_wore/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

---

## Features

- **Extensible Architecture**: Clean object-oriented contracts (`BaseExtractor`, `BaseTransformer`, `BaseLoader`).
- **Built-in Extractors**: CSV (auto-sniffer), JSON, JSON Lines, and REST API with pagination.
- **Robust Transformers**: Type validation, schema casting, PII masking, deduplication, and ISO datetime normalization.
- **Versatile Sinks**: CSV, JSON Lines, and SQLite with transactional column additions.
- **Reliable Execution**: Built-in exponential backoff retries, parallel processing, and progress telemetry.
- **Declarative CLI**: JSON/YAML pipelines with component validation, dry runs, JSON summaries, and metrics reports.

---

## Quickstart

```bash
git clone https://github.com/Ayushdevo/etl_wore.git
cd etl_wore
pip install -e .
```

### Python Example

```python

from etl_wore.pipeline.engine import Pipeline
from etl_wore.extractors.csv_extractor import CsvExtractor
from etl_wore.transformers.sanitizer import DataSanitizer
from etl_wore.loaders.json_loader import JsonLinesLoader

pipeline = Pipeline("clean_customers")
pipeline.add_extractor(CsvExtractor("data/customers.csv"))
pipeline.add_transformer(DataSanitizer(strip_strings=True, mask_fields=["ssn"]))
pipeline.add_loader(JsonLinesLoader("data/output.jsonl"))

result = pipeline.run()
print(result.summary())
```

---

## Run a JSON or YAML specification

The checked-in customer example strips strings, masks emails, casts IDs, normalizes
dates to UTC, and removes duplicate customer/date pairs:

```bash
etl-wore --spec examples/customers.yaml --dry-run
etl-wore --spec examples/customers.yaml --summary json --metrics-path output/run.json
# The module entry point is equivalent:
python -m etl_wore --spec examples/customers.yaml --batch-size 100
```

File paths in a specification are relative to that file's directory, regardless
of the current working directory. `--metrics-path` is relative to the command's
working directory. A dry run validates component types, options and destination
collisions without reading records, contacting REST APIs, or creating outputs;
it does not prove that a source exists or that credentials work.

Each specification requires a nonempty `name`, `extractors` list and `loaders`
list. `transformers` defaults to an empty list and `batch_size` defaults to 500.
Unknown fields, duplicate JSON/YAML mapping keys and invalid option types are
errors. YAML uses a safe loader; duplicate keys introduced by YAML merges are
also rejected. UTF-8 BOM files are supported.

| Section | `type` | Required options | Optional options |
| --- | --- | --- | --- |
| extractors | `csv` | `filepath` | `delimiter`, `encoding` |
| extractors | `json` | `filepath` | `is_lines`, `encoding` |
| extractors | `rest` | `endpoint` | `headers`, `page_param`, `max_pages`, `timeout` |
| transformers | `sanitize` | — | `strip_strings`, `mask_fields` |
| transformers | `schema` | `schema` | `drop_invalid` |
| transformers | `deduplicate` | `key_fields` | — |
| transformers | `dates` | `date_fields` | `output_format` |
| loaders | `csv` | `output_path` | `delimiter` |
| loaders | `jsonl` | `output_path` | — |
| loaders | `sqlite` | `db_path`, `table_name` | — |

`schema` maps field names to `str`, `int`, `float` or `bool`. For example,
`{"type": "schema", "schema": {"id": "int", "active": "bool"}}` casts those
fields; `drop_invalid: true` drops records that cannot be cast. Date parsing
keeps unparseable values unchanged, treats naive dates as UTC, and converts
aware dates to UTC before formatting.

REST pagination starts at page 1 and stops on an empty page. `timeout` is a
finite positive number of seconds per request (default 10). `max_pages` is an
optional positive request limit, including the terminal empty page: if the
endpoint has not terminated within that limit, extraction fails explicitly.

Outputs append to existing files/tables; running a specification again appends
another run. Deduplication applies within a newly built pipeline, not against
previously saved output. SQLite can add new TEXT columns between batches;
rows with additional columns within the same batch are rejected. Multiple
outputs and batches do not share a transaction, so a failure can leave earlier
writes in place. Successful runs can write an atomic JSON metrics report.

Logs go to stderr. `--summary json` writes only the summary object to stdout.
Configuration and built-in processing errors return a nonzero exit code.
The console script and `python -m etl_wore` expose the same options.

For Python callers:

```python
from pathlib import Path
from etl_wore.builder import build_pipeline
from etl_wore.spec_parser import SpecParser

path = Path("examples/customers.yaml")
pipeline = build_pipeline(SpecParser.parse_file(path), base_dir=path.resolve().parent)
context = pipeline.run()
print(context.summary())
```

---

## Testing

```bash
pytest -v
```


---

## License

Released under the [MIT License](LICENSE).

## Additional record transformations

These optional built-ins work in Python and JSON/YAML specifications. Each transform returns a copy; field operations preserve missing/null fields unless stated otherwise. Invalid configuration fails during dry run. Invalid non-null data raises `TransformationError`.

| Type | Options (required first) | Behavior |
| --- | --- | --- |
| `select_fields` | `fields` (required), `require_all` | Project ordered fields; optionally require every selected field. |
| `drop_fields` | `fields` (required) | Remove selected fields, ignoring absent names. |
| `rename_fields` | `mapping` (required) | Rename fields simultaneously, support swaps, and reject overwrites. |
| `copy_fields` | `mapping` (required), `overwrite` | Copy original field values to new destinations; reject overwrites by default. |
| `defaults` | `values` (required), `replace_null` | Fill absent fields with independent default values; optionally replace nulls. |
| `missing_indicators` | `mapping` (required), `overwrite` | Map source fields to boolean indicators that distinguish absent/null from observed values. Run before imputation. |
| `constants` | `values` (required), `overwrite` | Attach constant fields such as source provenance, with optional overwrite protection. |
| `coalesce` | `fields` (required), `target` (required), `skip_empty` | Choose the first present non-null input field, preserving zero and false. |
| `require_fields` | `fields` (required), `drop_invalid`, `allow_null` | Require selected fields with explicit null and drop policies. |
| `filter_value` | `field` (required), `value` (required), `exclude` | Keep or exclude records matching one field value; distinguish missing, null, and booleans. |
| `filter_range` | `field` (required), `minimum`, `maximum` (at least one) | Keep numeric values within inclusive bounds; drop missing or null values. |
| `extract_path` | `path`, `target` (required), `required`, `overwrite` | Copy a nested value into a top-level field. Paths accept object keys and zero-based array indices, e.g. `["items", 0, "id"]`. |
| `calendar_features` | `field`, `mapping` (required), `overwrite` | Derive UTC year/month/day, weekday (Monday=0), hour, minute, day-of-year and ISO week from an ISO date or timestamp. Naive dates are UTC; missing inputs produce null features. |
| `dates` | `date_fields` (required), `input_format`, `output_format` | Normalize timestamps to UTC. Automatic parsing requires an explicit year, month, and day rather than filling missing parts from the run date. Use an input format for ambiguous dates; unparseable values stay unchanged. |
| `map_values` | `field` (required), `mapping` (required), `strict` | Map string categories to copied values; optionally reject unmapped values. |
| `string_case` | `fields` (required), `mode` | Normalize string case using lower, upper, Unicode casefold, or title. |
| `replace_text` | `fields` (required), `old` (required), `new` (required), `count` | Replace literal text with an optional nonnegative replacement limit. |
| `regex_replace` | `fields` (required), `pattern` (required), `replacement` (required), `count` | Replace regular-expression matches; validate patterns and backreferences during dry run. |
| `split_text` | `fields` (required), `separator` (required), `maxsplit` | Split string fields on a literal separator, preserving empty components. |
| `join_text` | `fields` (required), `separator` | Join arrays of strings without silently coercing numbers or scalar strings. |
| `truncate_text` | `fields` (required), `max_length` (required) | Limit string length by Unicode code points; permit zero-length output. |
| `scale_numbers` | `fields` (required), `factor`, `offset` | Apply a finite factor and offset, rejecting nonnumeric inputs and overflow. |
| `one_hot` | `field`, `categories` (required), `unknown`, `overwrite` | Encode a fixed string vocabulary into named 0/1 fields; unknown/missing values fail by default, or use `all_zero`. |
| `standardize_numbers` | `statistics` (required) | Apply fixed training statistics, e.g. `{"age":{"mean":40,"std":10}}`; no fitting on inference records. |
| `ratio_fields` | `numerator`, `denominator`, `target` (required), `zero`, `overwrite` | Derive a finite ratio; missing inputs produce null, while zero denominators raise unless `zero: "null"` is configured. |
| `log1p_numbers` | `fields` (required) | Safely transform finite values greater than −1 using log(1+x), preserving zero and small increments. |
| `round_numbers` | `fields` (required), `digits` | Round finite numbers using Python ties-to-even semantics and integer precision. |
| `clamp_numbers` | `fields` (required), `minimum`, `maximum` | Clip finite numbers to one or two validated bounds. |
| `parse_json` | `fields` (required) | Parse embedded JSON while rejecting duplicate keys and nonfinite numbers. |
| `encode_json` | `fields` (required), `sort_keys` | Encode values as compact UTF-8 JSON; reject nonfinite numbers and nonstring object keys. |
| `flatten` | `separator` | Flatten nested objects to separated paths, preserving arrays and empty objects; reject ambiguous keys. |
| `unflatten` | `separator` | Rebuild nested objects from separated paths; reject prefix collisions in either input order. |
| `hash_fields` | `fields` (required), `target` (required), `algorithm` | Compute stable field digests from strict canonical JSON; hashing alone does not anonymize personal data. |
| `strip_text` | `fields` (required) | Strip leading and trailing Unicode whitespace from selected text fields. |
| `normalize_unicode` | `fields` (required), `form` | Normalize text with NFC by default; support NFD, NFKC and NFKD explicitly. |
| `collapse_whitespace` | `fields` (required) | Replace runs of Unicode whitespace with single spaces and trim their edges. |
| `unescape_html` | `fields` (required) | Decode HTML character references once; this operation does not sanitize HTML. |
| `url_encode` | `fields` (required) | Percent-encode a complete UTF-8 URL component, including slashes and spaces. |
| `url_decode` | `fields` (required) | Decode percent-encoded UTF-8 components strictly; preserve literal plus signs. |
| `base64_encode` | `fields` (required) | Encode UTF-8 text with standard padded Base64. |
| `base64_decode` | `fields` (required) | Decode canonical standard Base64 to UTF-8 text; reject malformed or binary payloads. |
| `compact_arrays` | `fields` (required) | Remove only null array elements, preserving zero, false and empty strings. |
| `unique_arrays` | `fields` (required) | Deduplicate strict JSON array values in first-seen order; distinguish booleans from numbers. |
| `sort_arrays` | `fields` (required), `descending` | Sort homogeneous string or finite numeric arrays, optionally in descending order. |
| `array_statistics` | `fields` (required) | Convert finite numeric arrays to count, minimum, maximum and mean; an empty array has count zero and null statistics. |
| `array_quantile` | `fields`, `quantile` (required) | Replace each numeric array with its linearly interpolated quantile (0–1); empty arrays become null. |
| `slice_arrays` | `fields` (required), `start`, `stop`, `step` | Slice arrays using Python start, stop and nonzero step semantics, preserving input order. |
| `value_lengths` | `fields` (required) | Replace text, array or object fields with their lengths; text length counts Unicode code points. |
| `regex_extract` | `fields` (required), `pattern` (required), `group` | Extract the first regular-expression match or chosen group; unmatched fields become null. |
| `parse_booleans` | `fields` (required) | Parse true/false and 1/0 text or integer flags explicitly; preserve existing booleans. |

| `parse_numbers` | `fields` (required) | Parse signed decimal or exponent text into finite numbers; reject ambiguity and booleans. |
| `tokenize_fields` | `fields` (required), `delimiter`, `unique` | Split literal-delimited labels, trim whitespace, omit empty labels and optionally keep unique tokens. |
| `bucket_numbers` | `fields` (required), `cut_points` (required) | Map numeric values into zero-based bins; exact cut points belong to the upper bin. |

### Run the cleaning example

```bash
python -m etl_wore --spec examples/clean_records.json --dry-run
python -m etl_wore --spec examples/clean_records.json --summary json
```

The example composes the text, encoding, array and flag operations above and
appends one cleaned record to `output/clean_records.jsonl`. Input and output
paths resolve relative to the specification. URL operations act on components,
not complete URLs; literal plus signs remain plus signs when decoding. Base64
decoding requires canonical standard padding and UTF-8 text. Unicode
normalization defaults to NFC; compatibility normalization requires an explicit
NFKC or NFKD option. Array operations accept lists; nested nulls are preserved
by `compact_arrays`, and `unique_arrays` compares canonical JSON values.
HTML entity decoding does not make markup safe to render.
