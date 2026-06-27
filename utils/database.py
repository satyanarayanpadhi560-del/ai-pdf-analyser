import sqlite3
import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            full_text TEXT NOT NULL,
            summary TEXT NOT NULL,
            keywords TEXT NOT NULL,
            word_count INTEGER,
            char_count INTEGER,
            page_count INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def save_analysis(filename, full_text, summary, keywords, stats):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO analysis_history
        (filename, full_text, summary, keywords, word_count, char_count, page_count)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        filename,
        full_text,
        summary,
        json.dumps(keywords),
        stats.get("word_count", 0),
        stats.get("char_count", 0),
        stats.get("page_count", 0)
    ))
    conn.commit()
    analysis_id = cur.lastrowid
    conn.close()
    return analysis_id


def get_history():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, filename, word_count, char_count, page_count, created_at
        FROM analysis_history ORDER BY created_at DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_analysis_by_id(analysis_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM analysis_history WHERE id = ?", (analysis_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    record = dict(row)
    record["keywords"] = record["keywords"]
    return record
