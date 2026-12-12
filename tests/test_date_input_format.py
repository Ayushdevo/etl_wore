from etl_wore.transformers.date_normalizer import DateNormalizer


def test_explicit_input_format_disambiguates_day_and_month():
    day_first = DateNormalizer(["date"], input_format="%d/%m/%Y")
    assert day_first.transform({"date": "03/05/2026"})["date"] == "2026-05-03T00:00:00Z"
    assert day_first.transform({"date": "2026-05-03"})["date"] == "2026-05-03"


def test_explicit_offset_is_converted_to_utc():
    operation = DateNormalizer(["date"], input_format="%d.%m.%Y %H:%M %z")
    result = operation.transform({"date": "03.05.2026 01:30 +0530"})
    assert result["date"] == "2026-05-02T20:00:00Z"
