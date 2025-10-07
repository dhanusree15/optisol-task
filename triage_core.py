import os
import json
import re
import sqlite3
import imaplib
import email
from email.header import decode_header
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

# ✅ Load environment variables
load_dotenv()

# --- CONFIGURATION ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
DB_PATH = os.getenv("DB_PATH", "complaints.db")

IMAP_HOST = os.getenv("IMAP_HOST")
IMAP_USER = os.getenv("IMAP_USER")
IMAP_PASS = os.getenv("IMAP_PASS")

# ✅ Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

# --------------------------------------------------------
# DATABASE SETUP
# --------------------------------------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS complaints (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        text TEXT,
                        category TEXT,
                        severity TEXT,
                        summary TEXT,
                        timestamp TEXT
                      )''')
    conn.commit()
    conn.close()

# --------------------------------------------------------
# CATEGORIZATION USING OPENAI
# --------------------------------------------------------
def categorize_with_openai(complaint_text):
    prompt = f"""
    You are a customer support triage assistant. Analyze the following complaint and return a JSON object with:
    - category: (billing, refund, delivery, technical, product_defect, customer_service, other)
    - severity: (urgent, high, medium, low)
    - short_summary: (1-line summary of the issue)
    
    Complaint:
    \"\"\"{complaint_text}\"\"\"
    """

    try:
        response = client.responses.create(
            model=OPENAI_MODEL,  # ✅ Correct model variable
            input=prompt
        )

        content = response.output_text.strip()
        match = re.search(r"\{[\s\S]*\}", content)
        if match:
            return json.loads(match.group(0))
        else:
            return {
                "category": "other",
                "severity": "medium",
                "short_summary": "Could not parse OpenAI response."
            }
    except Exception as e:
        return {
            "category": "other",
            "severity": "medium",
            "short_summary": f"Error: {e}"
        }

# --------------------------------------------------------
# PROCESS COMPLAINT & SAVE TO DATABASE
# --------------------------------------------------------
def process_complaint(complaint_text):
    result = categorize_with_openai(complaint_text)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO complaints (text, category, severity, summary, timestamp) VALUES (?, ?, ?, ?, ?)",
        (
            complaint_text,
            result["category"],
            result["severity"],
            result["short_summary"],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    conn.commit()
    conn.close()
    return result

# --------------------------------------------------------
# FETCH ALL COMPLAINTS
# --------------------------------------------------------
def fetch_complaints():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM complaints ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

# --------------------------------------------------------
# OPTIONAL: EMAIL INGESTION
# --------------------------------------------------------
def ingest_unread_emails():
    if not all([IMAP_HOST, IMAP_USER, IMAP_PASS]):
        print("IMAP not configured. Skipping ingestion.")
        return []

    mail = imaplib.IMAP4_SSL(IMAP_HOST)
    mail.login(IMAP_USER, IMAP_PASS)
    mail.select("inbox")

    result, data = mail.search(None, "UNSEEN")
    emails = data[0].split()
    complaints = []

    for eid in emails:
        res, msg_data = mail.fetch(eid, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])
        subject, encoding = decode_header(msg["Subject"])[0]
        if isinstance(subject, bytes):
            subject = subject.decode(encoding or "utf-8")

        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body = part.get_payload(decode=True).decode()
                    break
        else:
            body = msg.get_payload(decode=True).decode()

        full_text = f"{subject}\n{body}"
        complaints.append(full_text)
        process_complaint(full_text)

    mail.logout()
    return complaints
