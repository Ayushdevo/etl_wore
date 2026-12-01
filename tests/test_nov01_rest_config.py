from unittest.mock import patch

import pytest

from etl_wore.extractors.api_extractor import RestApiExtractor


@pytest.mark.parametrize(
    "options",
    [
        {"endpoint": "file:///tmp/x"},
        {"endpoint": "http://"},
        {"endpoint": "https://example.test", "page_param": ""},
        {"endpoint": "https://example.test", "headers": {"A": 1}},
    ],
)
def test_invalid_request_settings_fail_at_construction(options):
    with pytest.raises(ValueError):
        RestApiExtractor(**options)


def test_headers_are_snapshotted():
    headers = {"Authorization": "token"}
    source = RestApiExtractor("https://example.test", headers=headers)
    headers.clear()
    with patch("etl_wore.extractors.api_extractor.requests.get") as get:
        source._fetch_page(1)
        assert get.call_args.kwargs["headers"] == {"Authorization": "token"}


@pytest.mark.parametrize("headers", [{" X": "ok"}, {"X-Label": "line one\nline two"}])
def test_malformed_header_fails_before_any_request(headers):
    with pytest.raises(ValueError, match="header"):
        RestApiExtractor("https://example.test", headers=headers)
