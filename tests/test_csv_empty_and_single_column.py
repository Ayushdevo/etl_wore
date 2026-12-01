import pytest
from etl_wore.extractors.csv_extractor import CsvExtractor

@pytest.mark.parametrize("text, expected", [("", []), ("id\n1\n2\n", [{"id": "1"}, {"id": "2"}]), ('id,name\n1,"hello\r\nworld"\n', [{"id": "1", "name": "hello\r\nworld"}])])
def test_csv_shapes(tmp_path, text, expected):
    path = tmp_path / "data.csv"
    path.write_bytes(text.encode())
    assert list(CsvExtractor(str(path)).extract()) == expected


def test_delimiter_detection_with_long_first_field(tmp_path):
    path = tmp_path / "long.csv"
    value = "x" * 3000
    path.write_text(f"id;label\n{value};yes\n")
    assert list(CsvExtractor(path).extract()) == [{"id": value, "label": "yes"}]


def test_blank_records_before_csv_header(tmp_path):
    path = tmp_path / "export.csv"
    path.write_bytes(b"\r\n\r\nid,name\r\n1,Ada\r\n")
    assert list(CsvExtractor(path).extract()) == [{"id": "1", "name": "Ada"}]
