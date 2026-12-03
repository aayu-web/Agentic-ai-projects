
import sqlite3
from datetime import datetime
import os

DB_PATH = "data/emails.db"


def get_connection():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            recipient TEXT NOT NULL,
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            is_read INTEGER DEFAULT 0
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM emails")
    count = cursor.fetchone()[0]

    if count == 0:

        sample_emails = [
            (
                "boss@email.com",
                "you@email.com",
                "Project Update",
                "Please send me the latest project update.",
                datetime.now().isoformat(),
                0
            ),
            (
                "hr@company.com",
                "you@email.com",
                "Interview Schedule",
                "Your technical interview is scheduled for Monday.",
                datetime.now().isoformat(),
                0
            ),
            (
                "alice@work.com",
                "you@email.com",
                "Happy Hour",
                "We are planning drinks this Friday!",
                datetime.now().isoformat(),
                0
            ),
            (
                "team@company.com",
                "you@email.com",
                "Meeting Reminder",
                "Reminder about tomorrow's team meeting.",
                datetime.now().isoformat(),
                1
            ),
            (
                "boss@email.com",
                "you@email.com",
                "Weekly Report",
                "Please review the weekly performance report.",
                datetime.now().isoformat(),
                0
            )
        ]

        cursor.executemany("""
            INSERT INTO emails
            (sender, recipient, subject, body, timestamp, is_read)
            VALUES (?, ?, ?, ?, ?, ?)
        """, sample_emails)

    conn.commit()
    conn.close()

    print("Email database initialized successfully!")


if __name__ == "__main__":
    initialize_database()
