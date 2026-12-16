
import sqlite3
from datetime import datetime

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "responses.db")


def init_db():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS employee_responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            sap_id TEXT NOT NULL,
            bottleneck TEXT NOT NULL,
            core_issue TEXT NOT NULL,
            occurrence TEXT NOT NULL,
            workaround TEXT NOT NULL,
            bypass_method TEXT,
            time_saved_hours REAL,
            game_changer_rating TEXT,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_response(data):
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO employee_responses (
            name,
            sap_id,
            bottleneck,
            core_issue,
            occurrence,
            workaround,
            bypass_method,
            time_saved_hours,
            game_changer_rating,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["name"],
        data["sapId"],
        data["bottel_neck"],
        data["core_issue"],
        data["occurrence"],
        data["workaround"],
        data.get("bypass_method"),
        data.get("time_saved_hours"),
        data.get("game_changer_rating"),
        datetime.now().isoformat(timespec="seconds")
    ))

    conn.commit()
    conn.close()

def get_all_responses():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    rows = conn.execute("""
        SELECT *
        FROM employee_responses
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]

if __name__ == "__main__":
    init_db()