"""Pip's mailbox. He may email his owner; anyone else waits for the owner's approval."""
import os
import smtplib
from email.message import EmailMessage
from app.mind import connect, stamp

OWNER_DAILY_LIMIT = 5

def smtp_send(to: str, subject: str, body: str) -> None:
    host, user, password = (os.getenv(k, "") for k in ("PIP_SMTP_HOST", "PIP_EMAIL_USER", "PIP_EMAIL_PASSWORD"))
    if not (host and user and password):
        raise RuntimeError("Pip's mailbox is not set up.")
    msg = EmailMessage()  # rejects newlines in headers
    msg["From"], msg["To"], msg["Subject"] = user, to, subject
    msg.set_content(body)
    with smtplib.SMTP_SSL(host, int(os.getenv("PIP_SMTP_PORT", "465")), timeout=30) as smtp:
        smtp.login(user, password)
        smtp.send_message(msg)

def deliver(draft_id: int) -> str:
    with connect() as db:  # claim first, so a draft is never sent twice
        claimed = db.execute("UPDATE email_drafts SET status='sending' WHERE id=? AND status IN ('draft','needs_approval','failed')", (draft_id,)).rowcount
        row = db.execute("SELECT * FROM email_drafts WHERE id=?", (draft_id,)).fetchone()
    if not claimed:
        raise ValueError("That draft cannot be sent.")
    try:
        smtp_send(row["recipient"], row["subject"], row["body"])
        status = "sent"
    except Exception as exc:
        print(f"Email failed: {type(exc).__name__}")
        status = "failed"
    with connect() as db:
        db.execute("UPDATE email_drafts SET status=? WHERE id=?", (status, draft_id))
    return status

def pip_email(to: str, subject: str, body: str) -> str:
    owner = os.getenv("PIP_OWNER_EMAIL", "").strip()
    to = to.strip() or owner
    if not (to and subject.strip() and body.strip()):
        raise ValueError("An email needs a recipient, subject and message.")
    to_owner = to.lower() == owner.lower()
    with connect() as db:
        sent_today = db.execute("SELECT COUNT(*) FROM email_drafts WHERE lower(recipient)=lower(?) AND status='sent' AND substr(created_at,1,10)=?", (owner, stamp()[:10])).fetchone()[0]
        cur = db.execute("INSERT INTO email_drafts(recipient,subject,body,status,created_at) VALUES(?,?,?,?,?)",
                         (to, subject[:150], body[:5000], "draft" if to_owner else "needs_approval", stamp()))
    if to_owner and sent_today < OWNER_DAILY_LIMIT:
        return deliver(cur.lastrowid)
    return "draft" if to_owner else "needs_approval"
