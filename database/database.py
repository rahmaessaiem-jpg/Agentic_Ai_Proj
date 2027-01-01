#initializing the database and executing the SQL scripts
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).parent / "agentic_rag.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"
SEED_PATH = Path(__file__).parent / "seed.sql"


def initialize_database():
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            schema = file.read()

        with open(SEED_PATH, "r", encoding="utf-8") as file:
            seed = file.read()

        connection.executescript(schema)

        # Avoid inserting the same sample records every time.
        existing = connection.execute(
            "SELECT COUNT(*) FROM participants"
        ).fetchone()[0]

        if existing == 0:
            connection.executescript(seed)

        connection.commit()
        print(f"Database initialized: {DATABASE_PATH}")

    finally:
        connection.close()


def get_database_connection(read_only=False):
    if read_only:
        connection = sqlite3.connect(
            f"file:{DATABASE_PATH.resolve().as_posix()}?mode=ro",
            uri=True
        )
    else:
        connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("PRAGMA foreign_keys = ON")
    return connection


if __name__ == "__main__":
    initialize_database()