import imaplib
import email
from email.header import decode_header

IMAP_SERVER = "imap.example.com"      # change to your provider
EMAIL_USER = "your_email@example.com"
EMAIL_PASS = "your_app_password"      # use an app-specific password


def clean_subject(raw_subject: str) -> str:
    if not raw_subject:
        return "(no subject)"
    parts = decode_header(raw_subject)
    subject = ""
    for text, enc in parts:
        if isinstance(text, bytes):
            subject += text.decode(enc or "utf-8", errors="ignore")
        else:
            subject += text
    return subject


def check_unread():
    """Connect to the IMAP server and print unread message subjects."""
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_USER, EMAIL_PASS)

    # select mailbox (INBOX)
    status, _ = mail.select("INBOX")
    if status != "OK":
        print("Failed to open INBOX")
        return

    # search for unread messages
    status, data = mail.search(None, "UNSEEN")
    if status != "OK":
        print("Failed to search mailbox")
        return

    message_ids = data[0].split()
    print(f"Unread messages: {len(message_ids)}")

    for msg_id in message_ids:
        status, msg_data = mail.fetch(msg_id, "(RFC822)")
        if status != "OK":
            continue

        msg = email.message_from_bytes(msg_data[0][1])
        subject = clean_subject(msg.get("Subject"))
        from_ = msg.get("From", "(no sender)")
        print(f"From: {from_}")
        print(f"Subject: {subject}")
        print("-" * 40)

    mail.logout()


if __name__ == "__main__":
    check_unread()
