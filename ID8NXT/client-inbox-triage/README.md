# Client inbox triage

A local, rule-based first-hour inbox triage tool based on the provided Kelvin Home Appliances sample. It classifies each message as `AUTO`, `REVIEW`, `ESCALATE`, or `NO_REPLY`, explains the decision, masks personal identifiers, and creates fact-grounded drafts where appropriate.

## Safety and scope

- The sample has 24 messages and a 07:00 service ticket snapshot. The expected result is 7 AUTO, 10 REVIEW, 5 ESCALATE, and 2 NO_REPLY.
- AUTO is limited to first-contact status questions on existing scheduled tickets. Risk gates run first; unclear cases default to REVIEW.
- Aadhaar and phone numbers are masked in generated reports and in the review screen. The tool makes no model calls and requires no API key.
- Sending is not implemented. The Streamlit screen can save an edit and record a local approval in `out/approvals.json`; approval never contacts a customer.
- The snapshot does not verify ticket ownership or technician arrival. It has no refund/order status for the two refund messages.

## Requirements

- Python 3.10 or newer
- Streamlit (installed from `requirements.txt` for the review screen)

## Run

From this directory, create and use a project-local environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

This reads `data/client-inbox.json` and writes:

- `out/triage.json` — all 24 masked results, reasons, outcomes, and drafts
- `out/review-sheet.md` — a readable review sheet

Start the review screen:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed by Streamlit. Running Streamlit as a Python module keeps it on the same environment as the installed dependencies. Filter by outcome, search the queue, expand a message to inspect its masked content and reason, edit a draft, and save or approve it. Approval is stored locally and sends nothing.

## Tests

```powershell
python -m unittest discover -v
```

The tests cover the 24 expected outcomes, risky-message gates (including adversarial status-plus-safety cases), ticket contact counts, mistyped identifiers, Hinglish handling, AUTO draft grounding, and output redaction.

## Project layout

```text
app.py                   Streamlit review screen
run.py                   One-command report generator
triage/                  Redaction, extraction, classification, gate, drafts, reports
data/client-inbox.json   Supplied sample inbox and ticket snapshot
tests/                   Standard-library unittest suite
docs/client-note.md      Short client-facing note
out/                     Generated local reports and approvals
```

## What I would change first

Measure a full week of real mail before changing the categories or enabling any sending. The 24-message sample is too small to estimate the real workload mix. Next, connect a live ticket lookup with sender-to-ticket ownership checks and add verified order data for refunds.
