"""Ticket lookup and per-ticket contact counting."""


def ticket_index(data: dict) -> dict:
    return {row["ticket"].upper(): row for row in data["open_tickets_export"]["tickets"]}


def contact_counts(messages: list[dict], extracted_by_id: dict) -> dict:
    totals = {}
    ordinals = {}
    for message in sorted(messages, key=lambda item: item["received"]):
        extracted = extracted_by_id[message["id"]]
        seen = set()
        for item in extracted["tickets"]:
            if item["normalized"]:
                seen.add(item["normalized"])
        for ticket in seen:
            totals[ticket] = totals.get(ticket, 0) + 1
            ordinals[message["id"]] = max(ordinals.get(message["id"], 0), totals[ticket])
    return ordinals
