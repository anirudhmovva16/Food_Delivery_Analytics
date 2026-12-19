"""Run the complete local food-delivery analytics pipeline."""
import argparse
import json
from pathlib import Path
from src.event_producer import write_stream
from src.storage import StateStore
from src.consumer import consume_stream
from src.kpis import build_city_kpis

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description="Food delivery real-time order analytics demo")
    parser.add_argument("--reset", action="store_true", help="Reset local state and regenerate sample events")
    args = parser.parse_args()

    stream_path = ROOT / "data" / "events.jsonl"
    db_path = ROOT / "data" / "orders.db"
    output_path = ROOT / "output" / "city_kpis.json"

    if args.reset or not stream_path.exists():
        generated = write_stream(stream_path)
        print(f"Producer: generated {generated} event records.")
    else:
        print("Producer: using existing data/events.jsonl.")

    store = StateStore(db_path)
    try:
        if args.reset:
            store.reset()
        summary = consume_stream(stream_path, store)
        kpis = build_city_kpis(store.order_rows())
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(kpis, indent=2), encoding="utf-8")

        print("\nConsumer summary")
        print(json.dumps(summary, indent=2))
        print("\nReal-time city KPI snapshot")
        print(json.dumps(kpis, indent=2))
        print(f"\nSaved KPI output: {output_path.relative_to(ROOT)}")
        print(f"Unique event IDs stored: {store.count_events()}")
    finally:
        store.close()

if __name__ == "__main__":
    main()
