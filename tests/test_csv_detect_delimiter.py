import pytest

from etl_wore.exceptions import ExtractionError
from etl_wore.extractors.csv_extractor import CsvExtractor


@pytest.mark.parametrize("delimiter", [";", "\t", "|"])
def test_sniffed_dialect_still_reports_a_short_record(tmp_path, delimiter):
    source = tmp_path / "rows.csv"
    source.write_text(
        f"code{delimiter}name\n1{delimiter}Alice\n2\n",
        encoding="utf-8",
    )
    with pytest.raises(ExtractionError, match="line 3.*header width"):
        list(CsvExtractor(str(source)).extract())


def test_sniffing_reads_a_delimiter_after_a_long_first_column_name(tmp_path):
    source = tmp_path / "wide.csv"
    column = "long_" + "a" * 2200
    source.write_text(f"{column};name\n1;Alice\n", encoding="utf-8")
    assert list(CsvExtractor(str(source)).extract()) == [{column: "1", "name": "Alice"}]


def test_quoted_delimiters_in_a_single_column_header_do_not_set_the_dialect(tmp_path):
    source = tmp_path / "names.csv"
    source.write_text('"last; first"\nAlice\nBob\n', encoding="utf-8")
    assert list(CsvExtractor(str(source)).extract()) == [
        {"last; first": "Alice"},
        {"last; first": "Bob"},
    ]
