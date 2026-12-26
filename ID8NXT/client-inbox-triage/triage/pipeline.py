"""End-to-end privacy-first deterministic triage pipeline."""
import json
from pathlib import Path

from .classify import classify
from .draft import make_draft
from .extract import extract
from .gate import decide
from .lookup import contact_counts, ticket_index
from .redact import redact
from .report import write_reports


def triage_data(data: dict) -> list[dict]:
    messages = data["inbox"]
    extracted = {}
    prepared = {}
    for message in messages:
        safe_subject = redact(message.get("subject", ""))
        safe_body = redact(message.get("body", ""))
        # Re-redacting a joined subject/body makes downstream protection explicit.
        safe_text = redact(f"{safe_subject.text}\n{safe_body.text}")
        extracted[message["id"]] = extract(safe_text.text)
        prepared[message["id"]] = {
            "subject": safe_subject.text,
            "body": safe_body.text,
            "text": safe_text.text,
            "has_aadhaar": safe_subject.has_aadhaar or safe_body.has_aadhaar or safe_text.has_aadhaar,
            "has_phone": safe_subject.has_phone or safe_body.has_phone or safe_text.has_phone,
        }

    ordinals = contact_counts(messages, extracted)
    tickets = ticket_index(data)
    results = []
    export = data["open_tickets_export"]
    for message in messages:
        item = prepared[message["id"]]
        ids = extracted[message["id"]]
        first = ids["tickets"][0] if ids["tickets"] else None
        ticket_number = first["normalized"] if first else None
        if first and first["malformed"]:
            ticket_number = first["raw"].upper().replace(" ", "-")
        ticket = tickets.get(ticket_number.upper()) if first and first["normalized"] else None
        contact_number = ordinals.get(message["id"], 0)
        category = classify(item["subject"], item["body"], item, contact_number)
        outcome, reason = decide(
            text=item["text"], category=category, ticket_number=ticket_number,
            ticket=ticket, contact_count=contact_number, has_aadhaar=item["has_aadhaar"],
        )
        draft, reviewer_note, escalation_summary = make_draft(
            outcome=outcome, language=ids["language"], ticket=ticket,
            ticket_number=ticket_number, received=message["received"],
            exported_at=export["exported_at"], category=category, body=item["body"],
        )
        results.append({
            "message_id": message["id"],
            "received": message["received"],
            "subject": item["subject"],
            "body": item["body"],
            "language": ids["language"],
            "ticket_number": ticket_number,
            "ticket_found": ticket is not None,
            "order_numbers": ids["order_numbers"],
            "contact_number": contact_number,
            "category": category,
            "outcome": outcome,
            "reason": reason,
            "draft": draft,
            "reviewer_note": reviewer_note,
            "escalation_summary": escalation_summary,
            "approved": False,
        })
    return results


def run(input_path: Path, output_dir: Path) -> list[dict]:
    data = json.loads(input_path.read_text(encoding="utf-8"))
    results = triage_data(data)
    write_reports(results, output_dir)
    return results
