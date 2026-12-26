"""Keyword-based categories; classification never grants send permission."""
import re


def classify(subject: str, body: str, flags: dict, contact_count: int) -> str:
    text = f"{subject} {body}".lower()
    vendor_invoice = (
        "invoice" in text and re.search(r"payment reminder|accounts|supplier|components pvt", text)
    )
    sales_pitch = re.search(r"sales pitch|partnership|show you how|platform used by", text)
    if vendor_invoice or sales_pitch:
        return "vendor_or_sales"
    if re.search(r"burning|smoke|sparks?|electric shock|fire", text):
        return "safety"
    if re.search(r"consumer forum|legal action|court|lawyer|police", text):
        return "legal_threat"
    if re.search(r"rude|misconduct|cash|asked for.*extra|demanded", text):
        return "misconduct_or_money_demand"
    if flags.get("has_aadhaar"):
        return "identity_document"
    if contact_count >= 3:
        return "repeated_contact"
    if re.search(r"cancel|refund|change my|reschedule", text):
        return "account_action"
    if re.search(r"status|update|when|where|confirm|scheduled|visit date|\bkab\b|\bhoga\b|\baayega\b", text):
        return "service_status"
    if re.search(r"book|installation|install", text):
        return "new_service_request"
    return "other"
