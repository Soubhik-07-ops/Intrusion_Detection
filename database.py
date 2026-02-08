import sqlite3
import os

class EventDB:
    def __init__(self, db_path="db/events.db"):
        base = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(base, db_path)

        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.create_table()

    def create_table(self):
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS events(
            id TEXT,
            camera TEXT,
            track_id TEXT,
            identity TEXT,
            zone TEXT,
            type TEXT,
            severity TEXT,
            timestamp TEXT
        )
        """)
        self.conn.commit()

    def insert(self, ev):
        self.conn.execute("""
        INSERT INTO events VALUES(?,?,?,?,?,?,?,?)
        """, (
            ev["event_id"],
            ev["camera_id"],
            ev["track_id"],
            ev["identity"],
            ev["zone"],
            ev["event_type"],
            ev["severity"],
            ev["timestamp"]
        ))
        self.conn.commit()
