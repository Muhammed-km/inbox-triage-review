"""Fixed, fact-grounded English and Hinglish draft templates."""
from datetime import date, datetime


def _date_phrase(iso_date: str, received: str) -> str:
    visit = date.fromisoformat(iso_date)
    arrived = datetime.fromisoformat(received).date()
    relation = "today" if visit == arrived else "tomorrow" if (visit - arrived).days == 1 else None
    formatted = f"{visit.strftime('%A')}, {visit.day} {visit.strftime('%b %Y')}"
    if relation:
        return f"{relation} ({formatted})"
    return formatted


def make_draft(*, outcome: str, language: str, ticket: dict | None,
               ticket_number: str | None, received: str, exported_at: str,
               category: str, body: str) -> tuple[str | None, str | None, str | None]:
    if outcome == "NO_REPLY":
        return None, None, None
    if outcome == "ESCALATE":
        summary = f"{category.replace('_', ' ').title()}: {body[:260]}"
        return None, "Assign to the safety, legal, or customer operations owner today and follow their process.", summary

    if outcome == "AUTO" and ticket:
        phrase = _date_phrase(ticket["visit_date"], received)
        slot = ticket["slot"]
        exported = datetime.fromisoformat(exported_at)
        export_time = f"{exported:%H:%M} on {exported.day} {exported:%b}"
        if language == "Hinglish":
            return (
                f"Namaste, aapke ticket {ticket_number} ke liye visit {phrase}, {slot} par scheduled hai. "
                f"Yeh jaankari service export ke hisaab se {export_time} ki hai. Is export se technician ke pahunchne ki pushti nahi hoti.",
                "Confirm the snapshot is still current before enabling any live sending.", None,
            )
        return (
            f"Hello, ticket {ticket_number} has a visit scheduled for {phrase}, {slot}. "
            f"This is according to the service export as of {export_time}. The export does not confirm technician arrival.",
            "Confirm the snapshot is still current before enabling any live sending.", None,
        )

    known = f" The snapshot lists ticket {ticket_number} as {ticket['status']}." if ticket_number and ticket else ""
    if language == "Hinglish":
        draft = f"Namaste, aapka message mil gaya hai.{known} Team details check karke aapko update karegi."
    else:
        draft = f"Hello, we received your message.{known} Our team will check the details and follow up."
    # A follow-up promise is disallowed; keep the draft neutral and reviewer-gated.
    draft = draft.replace(" Our team will check the details and follow up.", " Please allow our team to review the details.")
    draft = draft.replace(" Team details check karke aapko update karegi.", " Kripya team ko details check karne dein.")
    note = "Check the live ticket or order record and verify ownership before approving; the export may be incomplete."
    return draft, note, None
