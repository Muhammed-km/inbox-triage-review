import unittest

from triage.redact import redact
from tests.support import BY_ID


class RedactionTests(unittest.TestCase):
    def test_aadhaar_and_phone_are_masked(self):
        result = redact("Aadhaar 4521 8890 1234; call +91 90000 11223")
        self.assertTrue(result.has_aadhaar)
        self.assertTrue(result.has_phone)
        self.assertNotIn("4521 8890 1234", result.text)
        self.assertNotIn("90000 11223", result.text)
        self.assertIn("[REDACTED Aadhaar]", result.text)
        self.assertIn("[REDACTED phone]", result.text)

    def test_message_outputs_are_masked(self):
        self.assertNotIn("4521 8890 1234", BY_ID["m08"]["body"])
        self.assertNotIn("90000 11223", BY_ID["m03"]["body"])


if __name__ == "__main__":
    unittest.main()
