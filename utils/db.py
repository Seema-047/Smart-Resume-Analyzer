import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'resume_analyses.db')


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        '''
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            role TEXT NOT NULL,
            score INTEGER NOT NULL,
            ats_score INTEGER NOT NULL,
            feedback TEXT NOT NULL,
            extracted_text TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        '''
    )
    conn.commit()
    conn.close()


def save_analysis(filename, role, score, ats_score, feedback, extracted_text):
    init_db()
    conn = get_connection()
    conn.execute(
        '''
        INSERT INTO analyses (filename, role, score, ats_score, feedback, extracted_text, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''',
        (filename, role, score, ats_score, feedback, extracted_text, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()


def get_recent_analyses(limit=10):
    init_db()
    conn = get_connection()
    rows = conn.execute(
        'SELECT id, filename, role, score, ats_score, feedback, created_at FROM analyses ORDER BY id DESC LIMIT ?',
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]
