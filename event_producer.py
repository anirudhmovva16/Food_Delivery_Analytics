"""Create a deterministic sample stream of food-delivery events."""
import json
from pathlib import Path

def sample_events():
    # Deliberately mixed arrival order: duplicate delivery + late placement.
    return [
        {"event_id":"evt-001","order_id":"ORD-1001","city":"Hyderabad","event_type":"order_placed","event_time":"2026-12-19T10:00:00Z","restaurant_id":"REST-01"},
        {"event_id":"evt-002","order_id":"ORD-1001","city":"Hyderabad","event_type":"rider_assigned","event_time":"2026-12-19T10:04:00Z","rider_id":"R-11"},
        {"event_id":"evt-003","order_id":"ORD-1001","city":"Hyderabad","event_type":"order_picked_up","event_time":"2026-12-19T10:12:00Z"},
        {"event_id":"evt-004","order_id":"ORD-1001","city":"Hyderabad","event_type":"order_delivered","event_time":"2026-12-19T10:30:00Z"},
        {"event_id":"evt-004","order_id":"ORD-1001","city":"Hyderabad","event_type":"order_delivered","event_time":"2026-12-19T10:30:00Z"},
        {"event_id":"evt-005","order_id":"ORD-1002","city":"Hyderabad","event_type":"order_placed","event_time":"2026-12-19T10:05:00Z","restaurant_id":"REST-02"},
        {"event_id":"evt-006","order_id":"ORD-1002","city":"Hyderabad","event_type":"order_cancelled","event_time":"2026-12-19T10:20:00Z","cancel_reason":"customer_request"},
        {"event_id":"evt-008","order_id":"ORD-1003","city":"Hyderabad","event_type":"order_placed","event_time":"2026-12-19T10:10:00Z","restaurant_id":"REST-03"},
        {"event_id":"evt-009","order_id":"ORD-1003","city":"Hyderabad","event_type":"order_delivered","event_time":"2026-12-19T10:50:00Z"},
        # Delivery arrives before the placement event: the placement is late.
        {"event_id":"evt-011","order_id":"ORD-2001","city":"Bengaluru","event_type":"order_delivered","event_time":"2026-12-19T10:40:00Z"},
        {"event_id":"evt-010","order_id":"ORD-2001","city":"Bengaluru","event_type":"order_placed","event_time":"2026-12-19T10:00:00Z","restaurant_id":"REST-08"},
    ]

def write_stream(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for event in sample_events():
            f.write(json.dumps(event) + "\n")
    return len(sample_events())

if __name__ == "__main__":
    count = write_stream(Path(__file__).resolve().parents[1] / "data" / "events.jsonl")
    print(f"Generated {count} event records (includes one duplicate and one late event).")
