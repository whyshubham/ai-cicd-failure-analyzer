import json
import unittest
from unittest.mock import MagicMock, patch

import analyze_log


class GeminiAnalysisTest(unittest.TestCase):
    @patch("analyze_log.urllib.request.urlopen")
    def test_sends_failure_details_to_gemini_and_returns_its_response(self, urlopen):
        response_text = "Root cause: TEST_FAILURE_SENTINEL is incorrect."
        response = MagicMock()
        response.read.return_value = json.dumps(
            {
                "candidates": [
                    {"content": {"parts": [{"text": response_text}]}}
                ]
            }
        ).encode()
        response.__enter__.return_value = response
        urlopen.return_value = response

        result = analyze_log.analyze_with_gemini(
            "[ERROR] TEST_FAILURE_SENTINEL expected <clean> but was <broken>",
            "test-api-key",
        )

        request = urlopen.call_args.args[0]
        payload = json.loads(request.data)
        prompt = payload["contents"][0]["parts"][0]["text"]
        self.assertIn("TEST_FAILURE_SENTINEL", prompt)
        self.assertEqual("test-api-key", request.get_header("X-goog-api-key"))
        self.assertNotIn("test-api-key", request.full_url)
        self.assertEqual(response_text, result)


if __name__ == "__main__":
    unittest.main()
