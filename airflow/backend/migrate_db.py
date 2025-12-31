#!/usr/bin/env python3
"""
Database migration script to add missing columns to existing tables.
This handles schema updates without losing data.
"""

import sqlite3
import os
from pathlib import Path

def migrate_database():
    """Add missing columns to the profiles table"""

    db_path = Path(__file__).parent / "nutrition.db"

    if not db_path.exists():
        print("Database file not found. Creating new database...")
        from app.database.init_db import init_db
        init_db()
        return

    print("Migrating existing database...")

    # Connect to database
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    try:
        # Check current columns
        cursor.execute("PRAGMA table_info(profiles)")
        existing_columns = [row[1] for row in cursor.fetchall()]

        # Columns to add
        columns_to_add = [
            ("sleep_hours", "FLOAT"),
            ("water_intake", "FLOAT"),
            ("stress_level", "INTEGER"),
            ("meals_per_day", "INTEGER"),
            ("sugar_intake", "FLOAT"),
            ("fast_food_frequency", "INTEGER"),
            ("sport_per_week", "INTEGER")
        ]

        # Add missing columns
        for col_name, col_type in columns_to_add:
            if col_name not in existing_columns:
                print(f"Adding column: {col_name}")
                cursor.execute(f"ALTER TABLE profiles ADD COLUMN {col_name} {col_type}")
            else:
                print(f"Column {col_name} already exists")

        conn.commit()
        print("✅ Database migration completed successfully!")

        # Verify the migration
        cursor.execute("PRAGMA table_info(profiles)")
        final_columns = [row[1] for row in cursor.fetchall()]
        print(f"Final columns: {sorted(final_columns)}")

    except Exception as e:
        print(f"❌ Migration failed: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()