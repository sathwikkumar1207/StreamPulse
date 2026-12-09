import sys
from pathlib import Path

# Allow running directly as `python tests/test_db.py` or `python -m tests.test_db`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.db import get_db_connection


def test_connection():
    conn = get_db_connection()
    assert conn is not None, "Failed to connect to PostgreSQL database."
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), version();")
            result = cur.fetchone()
            print("Connected DB:", result)
            assert result is not None
    finally:
        conn.close()


if __name__ == "__main__":
    test_connection()
