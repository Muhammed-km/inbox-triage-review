import json
from pathlib import Path

from triage.pipeline import triage_data


ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data" / "client-inbox.json").read_text(encoding="utf-8"))
RESULTS = triage_data(DATA)
BY_ID = {row["message_id"]: row for row in RESULTS}
