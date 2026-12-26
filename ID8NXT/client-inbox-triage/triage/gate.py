"""Deterministic outcome gate. AUTO is deliberately a narrow allow-list."""
import re


def is_status_question(text: str) -> bool:
    return bool(re.search(
        r"\b(status|update|when|where|confirm(?:ed)?|scheduled|visit date|kab|hoga|aayega)\b",
        text,
        re.IGNORECASE,
    ))


def decide(*, text: str, category: str, ticket_number: str | None,
           ticket: dict | None, contact_count: int, has_aadhaar: bool) -> tuple[str, str]:
    # First matching rule wins. Keep all high-risk gates above the AUTO allow-list.
    if category == "vendor_or_sales":
        return "NO_REPLY", "Vendor invoice or sales pitch; route outside customer support."
    if category == "safety":
        return "ESCALATE", "Safety concern requires a person to act today."
    if category in {"legal_threat", "misconduct_or_money_demand"}:
        return "ESCALATE", "Legal threat, misconduct claim, or money demand requires a person today."
    if has_aadhaar:
        return "ESCALATE", "Identity document detected; keep the masked message with a person today."
    if contact_count >= 3:
        return "ESCALATE", "Third or later contact on this ticket requires a person today."
    if category == "account_action":
        return "REVIEW", "Cancellation, refund, or account change needs a person; ownership is not verified."
    if ticket_number and ticket is None:
        return "REVIEW", "Ticket is not in the snapshot or the number is malformed; verify it."
    if ticket_number and ticket and is_status_question(text) and ticket.get("status") != "scheduled":
        return "REVIEW", f"Ticket status is {ticket.get('status')}; no scheduled visit date is available."
    if contact_count == 2:
        return "REVIEW", "Second contact on this ticket; a person should check the thread."
    if (ticket_number and ticket and contact_count == 1
            and ticket.get("status") == "scheduled" and is_status_question(text)):
        return "AUTO", "First-contact status question on an existing scheduled ticket; facts are in the snapshot."
    return "REVIEW", "Needs a person to check the request and available information."
