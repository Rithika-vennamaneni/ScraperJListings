"""
SQLite database - tracks all seen jobs to avoid duplicates across daily runs.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "jobs.db")


def init_db():
    """Create tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id          TEXT PRIMARY KEY,
            company     TEXT,
            title       TEXT,
            location    TEXT,
            url         TEXT,
            description TEXT,
            fit_score   INTEGER,
            fit_reason  TEXT,
            posted_at   TEXT,
            first_seen  TEXT DEFAULT (datetime('now')),
            applied     INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def get_seen_ids():
    """Return set of all job IDs already in the database."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id FROM jobs")
    rows = c.fetchall()
    conn.close()
    return {row[0] for row in rows}


def save_jobs(jobs: list[dict]):
    """Insert new jobs. Skips duplicates silently."""
    if not jobs:
        return
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for job in jobs:
        c.execute("""
            INSERT OR IGNORE INTO jobs
                (id, company, title, location, url, description, fit_score, fit_reason, posted_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            job.get("id"),
            job.get("company"),
            job.get("title"),
            job.get("location"),
            job.get("url"),
            job.get("description", "")[:2000],
            job.get("fit_score"),
            job.get("fit_reason"),
            job.get("posted_at"),
        ))
    conn.commit()
    conn.close()


def mark_applied(job_id: str):
    """Mark a job as applied so you can track it."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE jobs SET applied = 1 WHERE id = ?", (job_id,))
    conn.commit()
    conn.close()


def get_todays_new_jobs():
    """Fetch all jobs discovered today, sorted by fit_score desc."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        SELECT * FROM jobs
        WHERE date(first_seen) = date('now')
        ORDER BY fit_score DESC NULLS LAST, company
    """)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows
