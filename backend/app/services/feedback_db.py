"""
Persistent SQLite database service for User Reviews and Feedback in LegalSaathi AI.
Stores citizen feedback, ratings, categories, and review comments in backend/data/feedback.db.
"""

import os
import sqlite3
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from app.utils.logger import logger

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "feedback.db")


class FeedbackDatabase:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Returns a configured SQLite connection with dict row access."""
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Initializes the feedback database schema and indexes."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS feedback_reviews (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
                    category TEXT NOT NULL,
                    comment TEXT NOT NULL,
                    user_name TEXT DEFAULT 'Anonymous Citizen',
                    user_email TEXT,
                    language TEXT DEFAULT 'en',
                    provider_used TEXT DEFAULT 'auto',
                    created_at TEXT NOT NULL
                )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_feedback_created_at ON feedback_reviews(created_at DESC)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_feedback_category ON feedback_reviews(category)")
            conn.commit()

            # Seed initial reviews if table is brand new
            cursor.execute("SELECT COUNT(*) FROM feedback_reviews")
            if cursor.fetchone()[0] == 0:
                initial_seed = [
                    (5, "Legal Accuracy", "Identified that my property dispute before July 1, 2024 is governed by the older IPC/CrPC code with clear section citations.", "Advocate Rajesh K.", "rajesh@example.com", "en", "gemini", "2026-11-14 10:15:00"),
                    (5, "Language & Translation", "ಕನ್ನಡದಲ್ಲಿ ಕನ್ಸ್ಯೂಮರ್ ಪ್ರೊಟೆಕ್ಷನ್ ಆಕ್ಟ್ ಬಗ್ಗೆ ಸರಳವಾಗಿ ವಿವರಿಸಿದೆ. ಸಾಮಾನ್ಯ ನಾಗರಿಕರಿಗೆ ತುಂಬಾ ಉಪಯುಕ್ತವಾಗಿದೆ.", "Suresh Gowda", None, "kn", "gemini", "2026-11-14 16:30:00"),
                    (5, "Response Speed", "Google Gemini Flash is blazing fast! Outputs detailed citations with official India Code URLs in under 2 seconds.", "Priya Sharma", "priya.s@example.com", "hi", "gemini", "2026-11-15 11:20:00"),
                    (4, "Privacy & PII", "Loved the local PII redaction for Aadhaar and phone numbers during document analysis. Excellent privacy protection.", "Nikhil A.", None, "en", "ollama", "2026-11-15 19:45:00")
                ]
                cursor.executemany("""
                    INSERT INTO feedback_reviews (rating, category, comment, user_name, user_email, language, provider_used, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, initial_seed)
                conn.commit()
                logger.info("Seeded initial citizen reviews into feedback database.")

            logger.info("Feedback database initialized at %s", self.db_path)

    def add_feedback(
        self,
        rating: int,
        category: str,
        comment: str,
        user_name: Optional[str] = None,
        user_email: Optional[str] = None,
        language: str = "en",
        provider_used: str = "auto"
    ) -> Dict[str, Any]:
        """Inserts a new citizen review into the database."""
        clean_name = (user_name or "").strip() or "Anonymous Citizen"
        clean_email = (user_email or "").strip() or None
        clean_comment = comment.strip()
        created_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO feedback_reviews (
                    rating, category, comment, user_name, user_email, language, provider_used, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (rating, category, clean_comment, clean_name, clean_email, language, provider_used, created_at))
            conn.commit()
            record_id = cursor.lastrowid

        logger.info("Saved review #%s (%s stars, %s) from %s", record_id, rating, category, clean_name)
        return {
            "id": record_id,
            "rating": rating,
            "category": category,
            "comment": clean_comment,
            "user_name": clean_name,
            "user_email": clean_email,
            "language": language,
            "provider_used": provider_used,
            "created_at": created_at
        }

    def list_feedback(
        self,
        limit: int = 20,
        offset: int = 0,
        category: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], int, float]:
        """
        Retrieves paginated reviews, total count, and average rating across all reviews.
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 1. Total count and average rating
            if category and category != "All":
                cursor.execute("SELECT COUNT(*), AVG(rating) FROM feedback_reviews WHERE category = ?", (category,))
            else:
                cursor.execute("SELECT COUNT(*), AVG(rating) FROM feedback_reviews")

            row = cursor.fetchone()
            total_count = row[0] if row else 0
            avg_rating = round(row[1], 1) if (row and row[1] is not None) else 0.0

            # 2. Paginated rows
            if category and category != "All":
                cursor.execute("""
                    SELECT id, rating, category, comment, user_name, user_email, language, provider_used, created_at
                    FROM feedback_reviews
                    WHERE category = ?
                    ORDER BY id DESC
                    LIMIT ? OFFSET ?
                """, (category, limit, offset))
            else:
                cursor.execute("""
                    SELECT id, rating, category, comment, user_name, user_email, language, provider_used, created_at
                    FROM feedback_reviews
                    ORDER BY id DESC
                    LIMIT ? OFFSET ?
                """, (limit, offset))

            records = [dict(r) for r in cursor.fetchall()]

        return records, total_count, avg_rating

    def get_stats(self) -> Dict[str, Any]:
        """Computes summary statistics: average score and breakdown by star count."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*), AVG(rating) FROM feedback_reviews")
            row = cursor.fetchone()
            total = row[0] if row else 0
            average = round(row[1], 1) if (row and row[1] is not None) else 0.0

            cursor.execute("""
                SELECT rating, COUNT(*) FROM feedback_reviews GROUP BY rating
            """)
            rating_counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
            for r, count in cursor.fetchall():
                rating_counts[r] = count

        return {
            "total_reviews": total,
            "average_rating": average,
            "rating_distribution": rating_counts
        }

    def delete_feedback(self, feedback_id: int) -> bool:
        """Deletes a review by its ID."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM feedback_reviews WHERE id = ?", (feedback_id,))
            conn.commit()
            return cursor.rowcount > 0


feedback_db = FeedbackDatabase()
