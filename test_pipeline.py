import tempfile
import unittest
from pathlib import Path
from src.storage import StateStore
from src.kpis import build_city_kpis

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = StateStore(Path(self.temp_dir.name) / "test.db")

    def tearDown(self):
        self.store.close()
        self.temp_dir.cleanup()

    def event(self, event_id, order_id, event_type, event_time):
        return {
            "event_id": event_id, "order_id": order_id, "city": "Hyderabad",
            "event_type": event_type, "event_time": event_time
        }

    def test_duplicate_event_is_ignored(self):
        event = self.event("e1", "o1", "order_placed", "2026-12-19T10:00:00Z")
        self.assertEqual(self.store.process_event(event), (True, "applied"))
        self.assertEqual(self.store.process_event(event), (False, "duplicate"))
        self.assertEqual(len(self.store.order_rows()), 1)
        self.assertEqual(self.store.count_events(), 1)

    def test_late_placement_completes_delivery_duration(self):
        delivered = self.event("e2", "o2", "order_delivered", "2026-12-19T10:30:00Z")
        placed_late = self.event("e1", "o2", "order_placed", "2026-12-19T10:00:00Z")
        self.store.process_event(delivered)
        self.store.process_event(placed_late)
        kpis = build_city_kpis(self.store.order_rows())
        self.assertEqual(kpis["Hyderabad"]["average_delivery_minutes"], 30.0)
        self.assertEqual(kpis["Hyderabad"]["delivered_orders"], 1)

    def test_older_status_event_does_not_overwrite_newer_status(self):
        self.store.process_event(self.event("e2", "o3", "order_cancelled", "2026-12-19T10:30:00Z"))
        self.store.process_event(self.event("e1", "o3", "order_placed", "2026-12-19T10:00:00Z"))
        self.assertEqual(self.store.order_rows()[0]["status"], "cancelled")

if __name__ == "__main__":
    unittest.main()
