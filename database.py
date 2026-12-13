
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "factory.db"


def initialize_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sensor_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id TEXT NOT NULL,
                temperature REAL NOT NULL,
                vibration REAL NOT NULL,
                current REAL NOT NULL,
                rpm INTEGER NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)

    print("Database initialized successfully!")
    print(f"Database location: {DB_PATH}")


if __name__ == "__main__":
    initialize_database()
