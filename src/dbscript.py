import sqlite3

DB_PATH = "cng445.db"

SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS Users (
        username TEXT PRIMARY KEY,
        password_hash TEXT NOT NULL,
        fullname TEXT NOT NULL,
        email TEXT NOT NULL,
        is_admin INTEGER NOT NULL DEFAULT 0
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS Societies (
        societyID INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS Events (
        eventID INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        time_date TEXT NOT NULL,
        description TEXT NOT NULL,
        is_paid INTEGER NOT NULL,
        fee REAL,
        created_by TEXT NOT NULL,
        FOREIGN KEY (created_by) REFERENCES Users(username)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS EventSociety (
        eventID INTEGER NOT NULL,
        societyID INTEGER NOT NULL,
        PRIMARY KEY (eventID, societyID),
        FOREIGN KEY (eventID) REFERENCES Events(eventID) ON DELETE CASCADE,
        FOREIGN KEY (societyID) REFERENCES Societies(societyID) ON DELETE CASCADE
    );
    """,
]


def init_db(path: str = DB_PATH):
    print("[!] Initializing database")
    conn = sqlite3.connect(path)
    try:
        for stmt in SCHEMA:
            conn.execute(stmt)
        conn.commit()
        print("Database initialized at", path)
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
