import urllib.request
import sqlite3
from pathlib import Path

CHINOOK_URL = "https://raw.githubusercontent.com/lerocha/chinook-database/master/ChinookDatabase/DataSources/Chinook_Sqlite.sqlite"
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "retail.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def download_chinook():
    print(f"Downloading Chinook real-world database to {DB_PATH}...")
    urllib.request.urlretrieve(CHINOOK_URL, DB_PATH)

    # Verify tables and row counts
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
    tables = [row[0] for row in cursor.fetchall()]

    print(f"\nLoaded {len(tables)} real-world tables:")
    for t in tables:
        cursor.execute(f"SELECT COUNT(*) FROM [{t}];")
        count = cursor.fetchone()[0]
        print(f"  - {t}: {count:,} rows")
    conn.close()


if __name__ == "__main__":
    download_chinook()