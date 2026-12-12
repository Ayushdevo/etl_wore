import json

import pytest

from etl_wore.cli import main
from etl_wore.exceptions import TransformationError
from etl_wore.transformers.filter_range import FilterRange


def test_inclusive_range_keeps_edges_without_editing_record():
    operation = FilterRange("amount", 2, 5)
    for value in [2, 3, 5]:
        record = {"amount": value, "metadata": {"name": "test"}}
        result = operation.transform(record)
        assert result == record
        assert result["metadata"] is not record["metadata"]
    for value in [1.9, 5.1, None]:
        assert operation.transform({"amount": value}) is None
    with pytest.raises(TransformationError, match="amount"):
        operation.transform({"amount": True})


def test_cli_keeps_only_rows_within_the_range(tmp_path, capsys):
    (tmp_path / "input.json").write_text('[{"amount":1},{"amount":2},{"amount":5},{"amount":6}]')
    spec = tmp_path / "pipeline.json"
    spec.write_text(json.dumps({
        "name": "range",
        "extractors": [{"type": "json", "filepath": "input.json"}],
        "transformers": [{"type": "filter_range", "field": "amount", "minimum": 2, "maximum": 5}],
        "loaders": [{"type": "jsonl", "output_path": "output.jsonl"}],
    }))
    assert main(["--spec", str(spec), "--summary", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["dropped"] == 2
    assert [json.loads(line)["amount"] for line in (tmp_path / "output.jsonl").read_text().splitlines()] == [2, 5]
