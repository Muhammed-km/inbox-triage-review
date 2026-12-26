"""Write complete, locally reviewable JSON and Markdown reports."""
import json
from pathlib import Path


OUTCOMES = ("AUTO", "REVIEW", "ESCALATE", "NO_REPLY")


def write_reports(results: list[dict], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    counts = {outcome: sum(row["outcome"] == outcome for row in results) for outcome in OUTCOMES}
    payload = {
        "generated_by": "client-inbox-triage",
        "sending_enabled": False,
        "counts": counts,
        "results": results,
    }
    (output_dir / "triage.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    lines = [
        "# Inbox triage review sheet", "",
        "Sending is disabled. AUTO entries are drafts for review; no customer messages are sent.", "",
        "| ID | Outcome | Category | Ticket | Contact # | Reason | Draft / summary |",
        "|---|---|---|---|---:|---|---|",
    ]
    for row in results:
        content = row.get("draft") or row.get("escalation_summary") or "(no reply)"
        content = content.replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| {row['message_id']} | {row['outcome']} | {row['category']} | "
            f"{row.get('ticket_number') or '—'} | {row['contact_number']} | "
            f"{row['reason']} | {content} |"
        )
    (output_dir / "review-sheet.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
