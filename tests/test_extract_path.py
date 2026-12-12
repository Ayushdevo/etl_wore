import pytest

from etl_wore.exceptions import TransformationError
from etl_wore.transformers.extract_path import ExtractPath


def test_object_path_handles_literal_dots_and_repeated_levels():
    original = {"order.meta": {"order.meta": {"items": [1, 2]}}}
    result = ExtractPath(["order.meta", "order.meta"], "order").transform(original)
    assert result["order"] == {"items": [1, 2]}
    result["order"]["items"].append(3)
    assert result["order.meta"] == original["order.meta"]


def test_absent_path_and_present_null_have_distinct_policies():
    step = ExtractPath(["nested", "name"], "name", required=True)
    assert step.transform({"nested": {"name": None}})["name"] is None
    with pytest.raises(TransformationError, match="Missing object path"):
        step.transform({"nested": {}})
    assert ExtractPath(["nested", "name"], "name").transform({"nested": None}) == {"nested": None}
    with pytest.raises(TransformationError, match="already exists"):
        step.transform({"nested": {"name": "new"}, "name": "old"})
