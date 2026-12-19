"""Build city-level KPIs from the current order state."""
from datetime import datetime
from collections import defaultdict

def parse_utc(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

def build_city_kpis(order_rows):
    grouped = defaultdict(lambda: {
        "total_orders": 0, "delivered_orders": 0,
        "cancelled_orders": 0, "delivery_minutes": []
    })
    for order in order_rows:
        city = order["city"]
        metrics = grouped[city]
        metrics["total_orders"] += 1
        if order["status"] == "cancelled":
            metrics["cancelled_orders"] += 1
        if order["status"] == "delivered" and order["placed_at"] and order["delivered_at"]:
            minutes = (parse_utc(order["delivered_at"]) - parse_utc(order["placed_at"])).total_seconds() / 60
            if minutes >= 0:
                metrics["delivered_orders"] += 1
                metrics["delivery_minutes"].append(minutes)

    result = {}
    for city, metrics in sorted(grouped.items()):
        durations = metrics.pop("delivery_minutes")
        metrics["average_delivery_minutes"] = round(sum(durations) / len(durations), 2) if durations else None
        result[city] = metrics
    return result
