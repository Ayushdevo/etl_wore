from etl_wore.transformers.date_normalizer import DateNormalizer


def test_explicit_input_format_disambiguates_day_and_month():
    day_first = DateNormalizer(["date"], input_format="%d/%m/%Y")
    assert day_first.transform({"date": "03/05/2026"})["date"] == "2026-05-03T00:00:00Z"
    assert day_first.transform({"date": "2026-05-03"})["date"] == "2026-05-03"


def test_explicit_offset_is_converted_to_utc():
    operation = DateNormalizer(["date"], input_format="%d.%m.%Y %H:%M %z")
    result = operation.transform({"date": "03.05.2026 01:30 +0530"})
    assert result["date"] == "2026-05-02T20:00:00Z"


def test_automatic_parser_does_not_invent_missing_calendar_fields():
    operation = DateNormalizer(["date"])
    for value in ("2026", "2026-03", "May", "May 30", "Feb 29", "12:30Z", "14:00 +0530"):
        assert operation.transform({"date": value}) == {"date": value}


def test_complete_calendar_dates_still_allow_implicit_midnight_and_offsets():
    operation = DateNormalizer(["date"])
    assert operation.transform({"date": "March 31, 2026"})["date"] == "2026-03-31T00:00:00Z"
    assert operation.transform({"date": "2026-01-01 01:00 +0530"})["date"] == "2025-12-31T19:30:00Z"
