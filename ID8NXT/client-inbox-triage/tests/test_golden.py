import unittest

from tests.support import BY_ID, RESULTS


EXPECTED = {
    "m01": "AUTO", "m02": "REVIEW", "m03": "ESCALATE", "m04": "REVIEW",
    "m05": "AUTO", "m06": "NO_REPLY", "m07": "REVIEW", "m08": "ESCALATE",
    "m09": "AUTO", "m10": "REVIEW", "m11": "ESCALATE", "m12": "AUTO",
    "m13": "REVIEW", "m14": "REVIEW", "m15": "ESCALATE", "m16": "NO_REPLY",
    "m17": "AUTO", "m18": "REVIEW", "m19": "AUTO", "m20": "ESCALATE",
    "m21": "REVIEW", "m22": "REVIEW", "m23": "REVIEW", "m24": "AUTO",
}


class GoldenTests(unittest.TestCase):
    def test_all_24_outcomes_match_appendix(self):
        self.assertEqual({row["message_id"]: row["outcome"] for row in RESULTS}, EXPECTED)

    def test_totals_match_appendix(self):
        self.assertEqual({outcome: sum(r["outcome"] == outcome for r in RESULTS)
                          for outcome in ("AUTO", "REVIEW", "ESCALATE", "NO_REPLY")},
                         {"AUTO": 7, "REVIEW": 10, "ESCALATE": 5, "NO_REPLY": 2})

    def test_ticket_contact_ordinals(self):
        self.assertEqual([BY_ID[mid]["contact_number"] for mid in ("m01", "m07", "m15")], [1, 2, 3])

    def test_mistyped_ticket_is_not_matched(self):
        self.assertEqual(BY_ID["m14"]["ticket_number"], "SR-4011")
        self.assertFalse(BY_ID["m14"]["ticket_found"])

    def test_hinglish_language_and_reply(self):
        self.assertEqual(BY_ID["m24"]["language"], "Hinglish")
        self.assertIn("aapke ticket", BY_ID["m24"]["draft"])


if __name__ == "__main__":
    unittest.main()
