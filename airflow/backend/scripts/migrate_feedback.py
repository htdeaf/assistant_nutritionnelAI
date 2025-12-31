#!/usr/bin/env python3
"""
Migration script to update the feedback table from old columns to new feedback_type.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.db import engine, Base
from sqlalchemy import text

def migrate_feedback():
    """Migrate feedback table to new structure."""
    try:
        with engine.connect() as conn:
            # Check if feedback_type column exists
            result = conn.execute(text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'feedback' AND column_name = 'feedback_type'
            """))
            exists = result.fetchone()

            if not exists:
                print("Adding feedback_type column...")
                # Add new column
                conn.execute(text("ALTER TABLE feedback ADD COLUMN feedback_type VARCHAR(10)"))
                conn.commit()

                # Migrate existing data
                print("Migrating existing feedback data...")
                # For existing feedbacks, map is_liked to feedback_type
                conn.execute(text("""
                    UPDATE feedback
                    SET feedback_type = CASE
                        WHEN is_liked = true THEN 'like'
                        WHEN is_liked = false THEN 'dislike'
                        ELSE 'neutral'
                    END
                    WHERE feedback_type IS NULL OR feedback_type = ''
                """))
                conn.commit()

                print("Migration completed successfully!")
            else:
                print("feedback_type column already exists.")

    except Exception as e:
        print(f"Migration failed: {e}")
        raise

if __name__ == "__main__":
    migrate_feedback()