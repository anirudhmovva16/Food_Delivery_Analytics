# DynamoDB table and key design

The use case needs current order state, event-level idempotency and city-level KPI snapshots. A practical design separates these access patterns into three tables.

## 1. OrderState

| Attribute | Purpose |
|---|---|
| `order_id` (partition key) | Unique order identifier |
| `city` | City used for aggregation |
| `status` | Latest status based on event time |
| `placed_at` | Order placement timestamp |
| `delivered_at` | Delivery timestamp |
| `cancelled_at` | Cancellation timestamp |
| `latest_status_at` | Timestamp of latest status-changing event |

**Access pattern:** Get the latest state for one order using `order_id`.

## 2. ProcessedEvents

| Attribute | Purpose |
|---|---|
| `event_id` (partition key) | Globally unique event identifier |
| `order_id` | Related order |
| `processed_at` | Processing timestamp |
| `event_type` | Event category |

**Access pattern:** Check whether an event has already been processed. Use a conditional `PutItem` with `attribute_not_exists(event_id)` so duplicate events cannot be applied concurrently. Configure TTL only if the deduplication retention period is longer than the maximum replay / late-arrival window.

## 3. CityKPI

| Attribute | Purpose |
|---|---|
| `city` (partition key) | City name or stable city ID |
| `metric_window` (sort key) | Window identifier, such as `ALL#2026-12-19T10:00Z` |
| `total_orders` | Distinct order count |
| `delivered_orders` | Delivered orders with valid placement and delivery times |
| `average_delivery_minutes` | Average completed delivery duration |
| `cancelled_orders` | Cancelled order count |
| `updated_at` | Last aggregation update |

**Access pattern:** Query KPI snapshots for a city and time window.

## Event-processing consistency

1. Validate the event schema and timestamp.
2. Claim `event_id` using a conditional write in `ProcessedEvents`.
3. Update the order state only when the incoming field timestamp is newer than the stored timestamp.
4. Recompute or correct the affected city/window aggregate when a late event changes the order's usable state.
5. If processing fails after claiming the event, use a DynamoDB transaction where suitable, or an explicit processing status / retry design so an event is not permanently marked complete before its state update succeeds.

For stronger atomicity, use `TransactWriteItems` to conditionally insert the event-deduplication record and update the order state together. KPI aggregation can be performed asynchronously from a durable change stream or event log. Avoid relying on an unprotected read-modify-write counter under concurrent load.

## Suggested AWS stream mapping

- **SQS:** straightforward queue buffering and retry; configure a dead-letter queue.
- **Kinesis Data Streams:** partition by `order_id` to keep events for one order together where possible.
- **Kafka:** use `order_id` as the message key and a consumer group for horizontal scaling.

The local implementation's SQLite tables are a demonstration substitute; they are not DynamoDB tables.
