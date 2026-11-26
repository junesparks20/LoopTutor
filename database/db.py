import os
import sqlite3
from pathlib import Path


# Resolve paths relative to this file
DATABASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(
    os.environ.get(
        "LOOPTUTOR_DB_PATH",
        str(DATABASE_DIR / "looptutor.db")
    )
)
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_connection():
    """Create a SQLite connection with foreign-key enforcement."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    """Create database tables using schema.sql."""

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Database schema not found: {SCHEMA_PATH}"
        )

    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    connection = get_connection()

    try:
        connection.executescript(schema)
        connection.commit()
    finally:
        connection.close()

    return DB_PATH


def verify_database():
    """Display the tables and indexes created in SQLite."""

    connection = get_connection()

    try:
        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

        indexes = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'index'
              AND sql IS NOT NULL
            ORDER BY name
        """).fetchall()

        print("\nDATABASE:", DB_PATH)

        print("\nTABLES CREATED:")
        for table in tables:
            print("-", table["name"])

        print("\nINDEXES CREATED:")
        for index in indexes:
            print("-", index["name"])

        print("\nDATABASE VERIFICATION COMPLETE")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Database created successfully!")
    verify_database()
