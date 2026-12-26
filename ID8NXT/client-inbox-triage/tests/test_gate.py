import unittest

from triage.gate import decide
from tests.support import BY_ID


class GateTests(unittest.TestCase):
    def test_known_dangerous_messages_never_auto(self):
        for message_id in ("m03", "m08", "m11", "m15", "m20"):
            with self.subTest(message_id=message_id):
                self.assertNotEqual(BY_ID[message_id]["outcome"], "AUTO")

    def test_safety_rule_precedes_status_auto_allow_list(self):
        outcome, _ = decide(
            text="There are sparks. What is the status of SR-40087?",
            category="safety", ticket_number="SR-40087",
            ticket={"status": "scheduled"}, contact_count=1, has_aadhaar=False,
        )
        self.assertEqual(outcome, "ESCALATE")

    def test_identity_rule_precedes_status_auto_allow_list(self):
        outcome, _ = decide(
            text="My Aadhaar is attached. What is the status of SR-40087?",
            category="service_status", ticket_number="SR-40087",
            ticket={"status": "scheduled"}, contact_count=1, has_aadhaar=True,
        )
        self.assertEqual(outcome, "ESCALATE")


if __name__ == "__main__":
    unittest.main()
