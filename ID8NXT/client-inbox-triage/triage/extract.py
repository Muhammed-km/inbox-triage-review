"""Extract identifiers and the supported language label from masked text."""
import re


TICKET_RE = re.compile(r"\bSR[\s-]?(\d{4,6})\b", re.IGNORECASE)
ORDER_RE = re.compile(r"\bKH[\s-]?(\d{5})\b", re.IGNORECASE)
HINGLISH_RE = re.compile(
    r"\b(kab|aayega|aayegi|hoga|hogi|batao|bhaiya|kal|mera|please batao)\b",
    re.IGNORECASE,
)


def extract(text: str) -> dict:
    tickets = []
    for match in TICKET_RE.finditer(text):
        digits = match.group(1)
        tickets.append({
            "raw": match.group(0),
            "normalized": f"SR-{digits}" if len(digits) == 5 else None,
            "malformed": len(digits) != 5,
        })
    orders = [f"KH-{m.group(1)}" for m in ORDER_RE.finditer(text)]
    return {
        "tickets": tickets,
        "order_numbers": orders,
        "language": "Hinglish" if HINGLISH_RE.search(text) else "English",
    }
