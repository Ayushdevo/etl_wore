import pytest

from etl_wore.exceptions import TransformationError
from etl_wore.transformers.array_statistics import ArrayStatistics


def test_array_statistics_handle_empty_and_extreme_observations():
    operation = ArrayStatistics(["signal"])
    assert operation.transform({"signal": [1e308, 1e308]}) == {
        "signal": {"count": 2, "min": 1e308, "max": 1e308, "mean": 1e308},
    }
    assert operation.transform({"signal": []}) == {
        "signal": {"count": 0, "min": None, "max": None, "mean": None},
    }
    assert operation.transform({"signal": None}) == {"signal": None}


@pytest.mark.parametrize("invalid", [[True], [float('nan')], ["2"], 1])
def test_numeric_array_statistics_reject_invalid_values(invalid):
    with pytest.raises(TransformationError, match="signal"):
        ArrayStatistics(["signal"]).transform({"signal": invalid})
