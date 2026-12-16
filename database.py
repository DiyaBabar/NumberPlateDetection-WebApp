
import sqlite3
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "detection_history.db")


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS detection_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_name TEXT NOT NULL,
            recognized_text TEXT,
            status TEXT NOT NULL,
            detected_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_detection(image_name, recognized_text, status):
    connection = get_connection()

    connection.execute("""
        INSERT INTO detection_history
        (image_name, recognized_text, status, detected_at)
        VALUES (?, ?, ?, ?)
    """, (
        image_name,
        recognized_text,
        status,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    connection.commit()
    connection.close()


def get_all_detections():
    connection = get_connection()

    records = connection.execute("""
        SELECT * FROM detection_history
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return records


def delete_detection(record_id):
    connection = get_connection()

    connection.execute(
        "DELETE FROM detection_history WHERE id = ?",
        (record_id,)
    )

    connection.commit()
    connection.close()


# Create database table automatically
create_table()
