import pytest
from unittest.mock import Mock
from etl_wore.extractors.api_extractor import RestApiExtractor
from etl_wore.exceptions import ExtractionError
@pytest.mark.parametrize('payload', [None, 1, 'text', {}, {'items': None}, {'items': {}}, {'data': 'abc'}, [{'id': 1}, 2]])
def test_malformed_pages_fail_before_any_record_is_yielded(payload):
    source = RestApiExtractor('https://example.test', max_pages=1)
    source._fetch_page = Mock(return_value=payload)
    with pytest.raises(ExtractionError):
        next(source.extract())
@pytest.mark.parametrize('payload', [[], {'items': []}, {'data': []}])
def test_empty_collections_end_pagination(payload):
    source = RestApiExtractor('https://example.test')
    source._fetch_page = Mock(return_value=payload)
    assert list(source.extract()) == []


def test_no_content_finishes_without_parsing_json(monkeypatch):
    response = Mock(status_code=204)
    monkeypatch.setattr("etl_wore.extractors.api_extractor.requests.get", Mock(return_value=response))
    assert list(RestApiExtractor("https://example.test").extract()) == []
    response.json.assert_not_called()
    response.close.assert_called_once()


@pytest.mark.parametrize("payload", [b'[{"id":1,"id":2}]', b'[{"x":1e999}]', b'[{"x":NaN}]'])
def test_rest_rejects_ambiguous_or_nonfinite_json(monkeypatch, payload):
    import requests

    response = requests.Response()
    response.status_code = 200
    response._content = payload
    response._content_consumed = True
    monkeypatch.setattr("etl_wore.extractors.api_extractor.requests.get", Mock(return_value=response))
    with pytest.raises(ExtractionError, match="page 1"):
        next(RestApiExtractor("https://example.test").extract())
