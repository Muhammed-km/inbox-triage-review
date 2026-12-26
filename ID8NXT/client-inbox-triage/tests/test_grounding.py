import json
import unittest
from datetime import date, datetime
from pathlib import Path

from tests.support import DATA, RESULTS
from triage.pipeline import run


class GroundingTests(unittest.TestCase):
    def test_every_auto_uses_date_and_slot_from_its_export_row(self):
        tickets = {row["ticket"]: row for row in DATA["open_tickets_export"]["tickets"]}
        received = {row["id"]: row["received"] for row in DATA["inbox"]}
        for row in RESULTS:
            if row["outcome"] != "AUTO":
                continue
            ticket = tickets[row["ticket_number"]]
            arrival = datetime.fromisoformat(received[row["message_id"]]).date()
            visit = date.fromisoformat(ticket["visit_date"])
            with self.subTest(message_id=row["message_id"]):
                self.assertIn(ticket["slot"], row["draft"])
                self.assertIn(f"{visit.day} {visit:%b %Y}", row["draft"])
                self.assertIn("07:00 on 11 Dec", row["draft"])
                self.assertTrue(visit >= arrival)
                self.assertNotIn("technician is on the way", row["draft"].lower())
                self.assertNotIn("will arrive", row["draft"].lower())

    def test_report_files_never_contain_sample_personal_numbers(self):
        with __import__("tempfile").TemporaryDirectory() as directory:
            run(Path(__file__).resolve().parents[1] / "data" / "client-inbox.json", Path(directory))
            content = "\n".join(path.read_text(encoding="utf-8") for path in Path(directory).iterdir())
            parsed = json.loads((Path(directory) / "triage.json").read_text(encoding="utf-8"))
            self.assertEqual(len(parsed["results"]), 24)
            sheet = (Path(directory) / "review-sheet.md").read_text(encoding="utf-8")
            self.assertEqual(sum(line.startswith("| m") for line in sheet.splitlines()), 24)
            self.assertNotIn("4521 8890 1234", content)
            self.assertNotIn("+91 90000 11223", content)
            self.assertNotIn("90000 11223", content)


if __name__ == "__main__":
    unittest.main()
