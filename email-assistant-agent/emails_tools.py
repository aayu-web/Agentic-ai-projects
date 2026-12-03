
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "data" / "emails.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def list_all_emails():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM emails ORDER BY id")
    emails = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return emails


def list_unread_emails():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM emails WHERE is_read = 0 ORDER BY id"
    )
    emails = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return emails


def search_emails(query):
    conn = get_connection()
    cursor = conn.cursor()

    search = f"%{query}%"

    cursor.execute("""
        SELECT * FROM emails
        WHERE sender LIKE ?
        OR recipient LIKE ?
        OR subject LIKE ?
        OR body LIKE ?
        ORDER BY id
    """, (search, search, search, search))

    emails = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return emails


def filter_emails(recipient=None, sender=None, subject=None, is_read=None):
    conn = get_connection()
    cursor = conn.cursor()

    conditions = []
    values = []

    if recipient is not None:
        conditions.append("recipient = ?")
        values.append(recipient)

    if sender is not None:
        conditions.append("sender = ?")
        values.append(sender)

    if subject is not None:
        conditions.append("subject LIKE ?")
        values.append(f"%{subject}%")

    if is_read is not None:
        conditions.append("is_read = ?")
        values.append(int(is_read))

    sql = "SELECT * FROM emails"

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " ORDER BY id"

    cursor.execute(sql, values)
    emails = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return emails


def get_email(email_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM emails WHERE id = ?",
        (email_id,)
    )

    email = cursor.fetchone()

    conn.close()

    return dict(email) if email else None


def mark_email_as_read(email_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE emails SET is_read = 1 WHERE id = ?",
        (email_id,)
    )

    updated = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return updated


def mark_email_as_unread(email_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE emails SET is_read = 0 WHERE id = ?",
        (email_id,)
    )

    updated = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return updated


def send_email(sender, recipient, subject, body):
    conn = get_connection()
    cursor = conn.cursor()

    timestamp = datetime.now().isoformat()

    cursor.execute("""
        INSERT INTO emails
        (sender, recipient, subject, body, timestamp, is_read)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (sender, recipient, subject, body, timestamp, 1))

    email_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return {
        "success": True,
        "message": "Email sent successfully",
        "email_id": email_id
    }


def delete_email(email_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM emails WHERE id = ?",
        (email_id,)
    )

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted
