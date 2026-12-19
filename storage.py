"""SQLite-backed local state store; DynamoDB schema is documented separately."""
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS processed_events (
    event_id TEXT PRIMARY KEY,
    processed_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    city TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'unknown',
    placed_at TEXT,
    delivered_at TEXT,
    cancelled_at TEXT,
    latest_status_at TEXT
);
"""

class StateStore:
    def __init__(self, db_path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self):
        self.conn.close()

    def reset(self):
        self.conn.executescript("DROP TABLE IF EXISTS processed_events; DROP TABLE IF EXISTS orders;")
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def process_event(self, event):
        """Atomically deduplicate and apply one event. Returns (applied, reason)."""
        required = ("event_id", "order_id", "city", "event_type", "event_time")
        missing = [key for key in required if not event.get(key)]
        if missing:
            raise ValueError(f"Event missing required fields: {', '.join(missing)}")

        cur = self.conn.cursor()
        try:
            cur.execute("BEGIN")
            cur.execute("INSERT INTO processed_events(event_id) VALUES (?)", (event["event_id"],))
        except sqlite3.IntegrityError:
            self.conn.rollback()
            return False, "duplicate"

        cur.execute("""
            INSERT INTO orders(order_id, city, status)
            VALUES (?, ?, 'unknown')
            ON CONFLICT(order_id) DO NOTHING
        """, (event["order_id"], event["city"]))

        row = cur.execute("SELECT * FROM orders WHERE order_id=?", (event["order_id"],)).fetchone()
        if row["city"] != event["city"]:
            self.conn.rollback()
            raise ValueError(f"City mismatch for order {event['order_id']}")

        event_type, event_time = event["event_type"], event["event_time"]
        updates = {}
        if event_type == "order_placed":
            if not row["placed_at"] or event_time > row["placed_at"]:
                updates["placed_at"] = event_time
        elif event_type == "order_delivered":
            if not row["delivered_at"] or event_time > row["delivered_at"]:
                updates["delivered_at"] = event_time
        elif event_type == "order_cancelled":
            if not row["cancelled_at"] or event_time > row["cancelled_at"]:
                updates["cancelled_at"] = event_time

        if event_type in ("order_placed", "order_delivered", "order_cancelled"):
            if not row["latest_status_at"] or event_time >= row["latest_status_at"]:
                updates["latest_status_at"] = event_time
                updates["status"] = {
                    "order_placed": "placed",
                    "order_delivered": "delivered",
                    "order_cancelled": "cancelled",
                }[event_type]

        if updates:
            assignments = ", ".join(f"{column}=?" for column in updates)
            cur.execute(
                f"UPDATE orders SET {assignments} WHERE order_id=?",
                (*updates.values(), event["order_id"])
            )
        self.conn.commit()
        return True, "applied"

    def order_rows(self):
        return self.conn.execute("SELECT * FROM orders ORDER BY city, order_id").fetchall()

    def count_events(self):
        return self.conn.execute("SELECT COUNT(*) FROM processed_events").fetchone()[0]
