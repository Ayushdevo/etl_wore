import unittest
from unittest.mock import patch, Mock
import requests
from etl_wore.extractors.api_extractor import RestApiExtractor
from etl_wore.exceptions import ExtractionError

class RestDiagnosticPrivacyTests(unittest.TestCase):
    def test_http_error_and_retry_logs_omit_sensitive_url(self):
        secret = "PRIVATE_TOKEN_EXAMPLE"
        url = "https://example.org/items?token=" + secret
        response = Mock(status_code=429)
        response.raise_for_status.side_effect = requests.HTTPError(url, response=response)
        extractor = RestApiExtractor(url)
        self.assertNotIn(secret, extractor.name)
        with patch("etl_wore.extractors.api_extractor.requests.get",return_value=response), patch("etl_wore.utils.retry.time.sleep"):
            with self.assertLogs("etl_wore.utils.retry", level="WARNING") as logs:
                with self.assertRaisesRegex(ExtractionError, "HTTP 429") as ctx:
                    list(extractor.extract())
            self.assertNotIn(secret, str(ctx.exception))
            self.assertNotIn(secret, "\n".join(logs.output))
        self.assertEqual(response.close.call_count,3)
    def test_url_embedded_credentials_are_rejected(self):
        with self.assertRaises(ValueError):
            RestApiExtractor("https://user:password@example.org/items")
