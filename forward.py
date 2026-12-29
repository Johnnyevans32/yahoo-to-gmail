"""Copy new Yahoo Mail messages into a Gmail inbox.

Reads the Yahoo inbox over IMAP and appends each recent message to Gmail
over IMAP, so sender, subject, date and attachments stay exactly as sent.
Duplicates are skipped by checking the Message-ID in Gmail first.
"""
import email
import imaplib
import os
import sys
import time
from datetime import datetime, timedelta, timezone

YAHOO_USER = os.environ["YAHOO_EMAIL"]
YAHOO_PASS = os.environ["YAHOO_APP_PASSWORD"]
GMAIL_USER = os.environ["GMAIL_EMAIL"]
GMAIL_PASS = os.environ["GMAIL_APP_PASSWORD"]
LOOKBACK_DAYS = int(os.environ.get("LOOKBACK_DAYS", "2"))
LABEL = os.environ.get("GMAIL_LABEL", "INBOX")


def connect(host, user, password):
    conn = imaplib.IMAP4_SSL(host, 993)
    conn.login(user, password)
    return conn


def in_gmail(gmail, message_id):
    if not message_id:
        return False
    safe = message_id.replace('"', "")
    status, data = gmail.search(None, "HEADER", "Message-ID", f'"{safe}"')
    return status == "OK" and bool(data and data[0].split())


def main():
    since = (datetime.now(timezone.utc) - timedelta(days=LOOKBACK_DAYS)).strftime("%d-%b-%Y")
    yahoo = connect("imap.mail.yahoo.com", YAHOO_USER, YAHOO_PASS)
    gmail = connect("imap.gmail.com", GMAIL_USER, GMAIL_PASS)
    yahoo.select("INBOX", readonly=True)
    gmail.select('"[Gmail]/All Mail"', readonly=True)

    status, data = yahoo.search(None, "SINCE", since)
    ids = data[0].split() if status == "OK" and data and data[0] else []
    copied = 0
    for num in ids:
        status, parts = yahoo.fetch(num, "(RFC822 INTERNALDATE)")
        if status != "OK" or not parts or not isinstance(parts[0], tuple):
            continue
        raw = parts[0][1]
        msg = email.message_from_bytes(raw)
        mid = (msg.get("Message-ID") or "").strip()
        if in_gmail(gmail, mid):
            continue
        internal = imaplib.Internaldate2tuple(parts[0][0])
        date = imaplib.Time2Internaldate(time.mktime(internal)) if internal else None
        status, _ = gmail.append(LABEL, None, date, raw)
        if status == "OK":
            copied += 1
            print(f"copied: {msg.get('Subject', '(no subject)')[:80]}")
        else:
            print(f"failed to copy message {num.decode()}", file=sys.stderr)
    print(f"checked {len(ids)} Yahoo messages since {since}, copied {copied}")
    yahoo.logout()
    gmail.logout()


if __name__ == "__main__":
    main()
