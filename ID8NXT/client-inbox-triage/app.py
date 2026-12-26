"""Local Streamlit review screen. This app never sends messages."""
import html
import json
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parent
TRIAGE_PATH = ROOT / "out" / "triage.json"
APPROVALS_PATH = ROOT / "out" / "approvals.json"

OUTCOMES = ("AUTO", "REVIEW", "ESCALATE", "NO_REPLY")
OUTCOME_LABELS = {
    "AUTO": "Ready to review",
    "REVIEW": "Needs review",
    "ESCALATE": "Act today",
    "NO_REPLY": "No reply",
}
OUTCOME_COLORS = {
    "AUTO": ("#0f766e", "#ccfbf1"),
    "REVIEW": ("#b45309", "#fef3c7"),
    "ESCALATE": ("#b42318", "#fee4e2"),
    "NO_REPLY": ("#475467", "#eaecf0"),
}


def load_payload():
    if not TRIAGE_PATH.exists():
        st.error("No triage report found. Run `python run.py` first.")
        st.stop()
    return json.loads(TRIAGE_PATH.read_text(encoding="utf-8"))


def save_payload(payload):
    TRIAGE_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_approvals():
    if not APPROVALS_PATH.exists():
        return {}
    return json.loads(APPROVALS_PATH.read_text(encoding="utf-8"))


def save_approval(message_id, draft):
    approvals = load_approvals()
    approvals[message_id] = {
        "approved": True,
        "approved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "approved_draft": draft,
        "sent": False,
    }
    APPROVALS_PATH.parent.mkdir(parents=True, exist_ok=True)
    APPROVALS_PATH.write_text(json.dumps(approvals, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def outcome_badge(outcome):
    foreground, background = OUTCOME_COLORS[outcome]
    return (
        f'<span class="outcome-badge" style="color:{foreground};background:{background}">'
        f"{html.escape(OUTCOME_LABELS[outcome])}</span>"
    )


st.set_page_config(page_title="Inbox review | Kelvin Home Appliances", page_icon="K", layout="wide")
st.markdown(
    """<style>
    :root { --ink:#172b4d; --muted:#64748b; --line:#e5eaf1; --teal:#0f766e; }
    .stApp { background: #f5f7fa; color: var(--ink); }
    [data-testid="stHeader"] { background: rgba(245,247,250,.9); }
    [data-testid="stSidebar"] { background: #fff; border-right: 1px solid var(--line); }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #475569; }
    .hero { padding: 1.2rem 1.45rem; border: 1px solid #dce6ee; border-radius: 18px;
      background: linear-gradient(120deg,#fff 0%,#f1fbfa 100%); margin-bottom: 1rem; }
    .eyebrow { color:#0f766e; font-size:.72rem; font-weight:800; letter-spacing:.12em;
      text-transform:uppercase; margin-bottom:.35rem; }
    .hero h1 { font-size:1.8rem; line-height:1.15; margin:0; color:#172b4d; letter-spacing:-.03em; }
    .hero p { color:#64748b; margin:.45rem 0 0; font-size:.94rem; }
    .outcome-badge { display:inline-block; border-radius:999px; padding:.28rem .65rem;
      font-size:.72rem; font-weight:750; letter-spacing:.01em; }
    .message-title { font-size:1.03rem; font-weight:700; color:#172b4d; margin:0; }
    .message-meta { color:#667085; font-size:.82rem; margin-top:.2rem; }
    .reason-box { background:#f8fafc; border-left:3px solid #94a3b8; padding:.65rem .8rem;
      border-radius:0 8px 8px 0; color:#334155; font-size:.9rem; }
    .safety-note { color:#667085; font-size:.78rem; padding:.7rem .8rem; border-radius:9px;
      background:#f8fafc; border:1px solid #e6eaf0; }
    div[data-testid="stMetric"] { background:#fff; padding:.85rem 1rem; border:1px solid #e4eaf0;
      border-radius:14px; box-shadow:0 2px 5px rgba(15,23,42,.025); }
    div[data-testid="stMetricLabel"] { color:#667085; font-size:.77rem; }
    div[data-testid="stMetricValue"] { color:#172b4d; font-size:1.75rem; font-weight:750; }
    div[data-testid="stVerticalBlockBorderWrapper"] { border-color:#e3e9f0; border-radius:14px; }
    .stButton button { border-radius:9px; font-weight:650; min-height:2.55rem; }
    [data-testid="stBaseButton-secondary"] { color:#172b4d !important; background:#fff !important;
      border:1px solid #b8c4d2 !important; }
    [data-testid="stBaseButton-secondary"]:hover { color:#0f766e !important; background:#f0fdfa !important;
      border-color:#0f766e !important; }
    [data-testid="stBaseButton-primary"] { color:#fff !important; background:#c9364b !important;
      border:1px solid #c9364b !important; }
    [data-testid="stBaseButton-primary"]:hover { color:#fff !important; background:#a9273b !important;
      border-color:#a9273b !important; }
    .stTextArea textarea { border-radius:10px; background:#fff !important; color:#172b4d !important;
      -webkit-text-fill-color:#172b4d !important; caret-color:#0f766e; border:1px solid #b8c4d2 !important; }
    .stTextArea textarea::placeholder { color:#667085 !important; opacity:1; }
    footer { visibility:hidden; }
    </style>""",
    unsafe_allow_html=True,
)

payload = load_payload()
results = payload["results"]
approvals = load_approvals()
exported = payload.get("exported_at")
counts = {outcome: sum(row["outcome"] == outcome for row in results) for outcome in OUTCOMES}
approved_count = sum(bool(approvals.get(row["message_id"], {}).get("approved")) for row in results)

with st.sidebar:
    st.markdown("### Kelvin Home Appliances")
    st.caption("CUSTOMER OPERATIONS / INBOX")
    st.divider()
    st.markdown("#### Queue")
    selected = st.radio(
        "Outcome",
        ["All messages", *OUTCOMES],
        format_func=lambda value: "All messages" if value == "All messages" else OUTCOME_LABELS[value],
        label_visibility="collapsed",
    )
    search = st.text_input("Search messages", placeholder="Subject, ticket, or message text")
    review_state = st.selectbox("Approval status", ["Any status", "Not approved", "Approved"])
    st.divider()
    st.markdown(
        '<div class="safety-note"><strong>Sending is off.</strong><br>Edits and approvals are saved on this computer. '
        "No customer messages are sent.</div>",
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="hero"><div class="eyebrow">Triage workspace</div>'
    '<h1>Inbox review</h1>'
    '<p>Check the reason, verify the facts, and approve drafts for the team.</p></div>',
    unsafe_allow_html=True,
)

metric_cols = st.columns(4)
for col, outcome in zip(metric_cols, OUTCOMES):
    col.metric(OUTCOME_LABELS[outcome], counts[outcome])

st.write("")
query = search.strip().casefold()
visible = []
for row in results:
    approved = bool(approvals.get(row["message_id"], {}).get("approved"))
    if selected != "All messages" and row["outcome"] != selected:
        continue
    if review_state == "Approved" and not approved:
        continue
    if review_state == "Not approved" and approved:
        continue
    searchable = " ".join(str(row.get(key) or "") for key in (
        "message_id", "subject", "body", "ticket_number", "category", "reason"
    )).casefold()
    if query and query not in searchable:
        continue
    visible.append(row)

summary_cols = st.columns([0.72, 0.28])
summary_cols[0].markdown(f"### Message queue <span style='color:#7b8798;font-size:.9rem;font-weight:500'>({len(visible)} shown)</span>", unsafe_allow_html=True)
summary_cols[1].markdown(
    f"<div style='text-align:right;color:#667085;padding-top:.55rem;font-size:.85rem'>"
    f"{approved_count} of {len(results)} drafts approved</div>",
    unsafe_allow_html=True,
)

if not visible:
    st.info("No messages match these filters. Try a different outcome or search term.")

for row in visible:
    message_id = row["message_id"]
    approval = approvals.get(message_id, {})
    with st.container(border=True):
        head = st.columns([0.17, 0.62, 0.21], vertical_alignment="center")
        head[0].markdown(outcome_badge(row["outcome"]), unsafe_allow_html=True)
        head[1].markdown(
            f'<div class="message-title">{html.escape(row["subject"])}</div>'
            f'<div class="message-meta">{html.escape(message_id)} &nbsp;·&nbsp; '
            f'{html.escape(row.get("ticket_number") or "No ticket")} &nbsp;·&nbsp; '
            f'Contact {row["contact_number"] or "—"}</div>',
            unsafe_allow_html=True,
        )
        if approval.get("approved"):
            head[2].success("Approved locally", icon="✓")
        elif row.get("draft") is not None:
            head[2].caption("Awaiting approval")
        else:
            head[2].caption("No customer draft")

        st.markdown(f'<div class="reason-box"><strong>Decision:</strong> {html.escape(row["reason"])}</div>', unsafe_allow_html=True)
        if row.get("reviewer_note"):
            st.info(f"Reviewer check: {row['reviewer_note']}")
        if row.get("escalation_summary"):
            st.warning(f"Escalation summary: {row['escalation_summary']}")

        with st.expander("Open message and draft", expanded=False):
            left, right = st.columns([0.92, 1.08], gap="large")
            with left:
                st.markdown("**Original message · masked**")
                st.caption(row["received"])
                st.write(row["body"] or "(empty message)")
                if row.get("order_numbers"):
                    st.caption("Order reference: " + ", ".join(row["order_numbers"]))
            with right:
                if row.get("draft") is not None:
                    st.markdown("**Reply draft**")
                    editor_key = f"draft-{message_id}"
                    initial = approval.get("approved_draft", row["draft"])
                    edited = st.text_area(
                        "Edit before approval",
                        value=initial,
                        key=editor_key,
                        height=150,
                        label_visibility="collapsed",
                    )
                    save_col, approve_col = st.columns([1, 1.15])
                    if save_col.button("Save draft", key=f"save-{message_id}", use_container_width=True):
                        row["draft"] = edited
                        save_payload(payload)
                        st.success("Draft saved on this computer.")
                    if approve_col.button("Approve draft", key=f"approve-{message_id}", type="primary", use_container_width=True):
                        row["draft"] = edited
                        row["approved"] = True
                        save_payload(payload)
                        save_approval(message_id, edited)
                        st.success("Approval recorded locally. Nothing was sent.")
                    if approval.get("approved"):
                        st.caption(f"Approved {approval.get('approved_at', '')} · Not sent")
                else:
                    st.markdown("**Reply draft**")
                    st.caption("No customer reply is prepared for this outcome.")
