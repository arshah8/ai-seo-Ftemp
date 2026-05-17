"""
SQLite-backed rate limiting and API budget tracking.
"""

import os
import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Dict, Optional


class RateLimitExceeded(Exception):
    """Raised when a rate limit is exceeded."""

    def __init__(self, message: str, limit_type: str = "unknown"):
        super().__init__(message)
        self.limit_type = limit_type


class RateLimiter:
    """Track per-email, system, and ScrapingFish daily limits."""

    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self._init_tables()

        self.max_per_email = int(os.getenv("MAX_ARTICLES_PER_EMAIL_PER_DAY", "15"))
        self.max_system = int(os.getenv("MAX_ARTICLES_PER_SYSTEM_PER_DAY", "100"))
        self.max_scraping = int(os.getenv("SCRAPINGFISH_DAILY_LIMIT", "100"))
        self.max_batch = int(os.getenv("MAX_BATCH_SIZE", "10"))

    def _init_tables(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS article_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                topic TEXT,
                created_at TEXT NOT NULL,
                usage_date TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS scraping_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                usage_date TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_article_email_date ON article_usage(email, usage_date);
            CREATE INDEX IF NOT EXISTS idx_article_date ON article_usage(usage_date);
            CREATE INDEX IF NOT EXISTS idx_scraping_date ON scraping_usage(usage_date);
            """
        )
        self.conn.commit()

    def _today(self) -> str:
        return date.today().isoformat()

    def check_email_limit(self, email: str) -> bool:
        row = self.conn.execute(
            "SELECT COUNT(*) as c FROM article_usage WHERE email = ? AND usage_date = ?",
            (email.lower(), self._today()),
        ).fetchone()
        return row["c"] < self.max_per_email

    def check_system_limit(self) -> bool:
        row = self.conn.execute(
            "SELECT COUNT(*) as c FROM article_usage WHERE usage_date = ?",
            (self._today(),),
        ).fetchone()
        return row["c"] < self.max_system

    def check_scraping_budget(self) -> bool:
        row = self.conn.execute(
            "SELECT COUNT(*) as c FROM scraping_usage WHERE usage_date = ?",
            (self._today(),),
        ).fetchone()
        return row["c"] < self.max_scraping

    def assert_allowed(self, email: str, batch_size: int = 1) -> None:
        if batch_size > self.max_batch:
            raise RateLimitExceeded(
                f"Batch size {batch_size} exceeds max {self.max_batch}",
                "batch_size",
            )
        if not self.check_email_limit(email):
            raise RateLimitExceeded(
                f"Daily article limit ({self.max_per_email}) reached for {email}",
                "email",
            )
        remaining = self.max_per_email - self._email_count(email)
        if batch_size > remaining:
            raise RateLimitExceeded(
                f"Requested {batch_size} articles but only {remaining} remaining today",
                "email",
            )
        if not self.check_system_limit():
            raise RateLimitExceeded(
                f"System daily limit ({self.max_system}) reached",
                "system",
            )

    def _email_count(self, email: str) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) as c FROM article_usage WHERE email = ? AND usage_date = ?",
            (email.lower(), self._today()),
        ).fetchone()
        return row["c"]

    def record_article(self, email: str, topic: str) -> None:
        now = datetime.utcnow().isoformat()
        self.conn.execute(
            "INSERT INTO article_usage (email, topic, created_at, usage_date) VALUES (?, ?, ?, ?)",
            (email.lower(), topic[:200], now, self._today()),
        )
        self.conn.commit()

    def record_scraping_call(self) -> None:
        now = datetime.utcnow().isoformat()
        self.conn.execute(
            "INSERT INTO scraping_usage (created_at, usage_date) VALUES (?, ?)",
            (now, self._today()),
        )
        self.conn.commit()

    def get_usage_stats(self) -> dict:
        today = self._today()
        articles = self.conn.execute(
            "SELECT COUNT(*) as c FROM article_usage WHERE usage_date = ?", (today,)
        ).fetchone()["c"]
        scraping = self.conn.execute(
            "SELECT COUNT(*) as c FROM scraping_usage WHERE usage_date = ?", (today,)
        ).fetchone()["c"]
        return {
            "date": today,
            "articles_today": articles,
            "articles_limit": self.max_system,
            "scraping_calls_today": scraping,
            "scraping_limit": self.max_scraping,
        }

    def close(self) -> None:
        self.conn.close()
