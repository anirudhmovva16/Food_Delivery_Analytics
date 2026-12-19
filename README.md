# Food Delivery Real-Time Order Analytics

A runnable local implementation of a streaming food-delivery analytics pipeline. It simulates a continuous event stream using JSONL, consumes events, stores order state in SQLite, deduplicates events, tolerates out-of-order/late events, and prints city-level KPIs.

## 1. Requirements

- Python 3.10+
- No third-party packages are required for the local demonstration.
- AWS deployment is documented separately. `boto3` is optional for creating DynamoDB tables.

## 2. Project structure

```text
food_delivery_realtime_order_analytics/
├── data/
│   └── .gitkeep
├── docs/
│   ├── architecture.md
│   ├── dynamodb_design.md
│   ├── monitoring.md
│   └── test_plan.md
├── output/
│   └── .gitkeep
├── src/
│   ├── __init__.py
│   ├── consumer.py
│   ├── event_producer.py
│   ├── kpis.py
│   └── storage.py
├── tests/
│   └── test_pipeline.py
├── create_dynamodb_tables.py
├── requirements.txt
└── run_pipeline.py
```

## 3. Run in VS Code / Windows

Open this folder in VS Code. Open Terminal in the project folder and run:

```bash
py --version
py run_pipeline.py --reset
```

The pipeline:
1. Generates sample order, rider and restaurant events in `data/events.jsonl`.
2. Reads each event as a stream consumer would.
3. Stores processed event IDs and the latest order state in `data/orders.db`.
4. Ignores duplicate event IDs.
5. Applies late events according to event timestamps, not file-arrival order.
6. Prints the city-level KPI report and writes it to `output/city_kpis.json`.

Run the tests:

```bash
py -m unittest discover -s tests -v
```

Run again without resetting to demonstrate persisted deduplication:

```bash
py run_pipeline.py
```

Use `--reset` to start with a clean local database and regenerate the sample stream.

## 4. Expected KPI output

The included deterministic sample stream contains:
- Hyderabad: 3 orders, 2 delivered, 1 cancelled.
- Bengaluru: 1 delivered order. Its placement event intentionally arrives after its delivery event.

Expected averages:
- Hyderabad: 35 minutes (30 and 40 minutes).
- Bengaluru: 40 minutes.

The duplicate delivery event is counted only once. The late placement event is still used to calculate the correct delivery duration.

## 5. Local simulation versus AWS

The local runnable pipeline uses SQLite as a lightweight stand-in for DynamoDB so that the complete use case can be executed without cloud credentials. The intended AWS design is documented in `docs/dynamodb_design.md`; `create_dynamodb_tables.py` creates the proposed DynamoDB tables when `boto3` and AWS credentials are configured. The local consumer does not silently claim to write to AWS.

## 6. Main deliverables

| Requirement | Project location |
|---|---|
| Event producer / sample stream | `src/event_producer.py` |
| Ingestion / consumer code | `src/consumer.py` |
| Local state and deduplication store | `src/storage.py` |
| DynamoDB table and key design | `docs/dynamodb_design.md` |
| Real-time KPI output | `src/kpis.py`, `output/city_kpis.json` |
| Duplicate / late-event test | `tests/test_pipeline.py` |
| Architecture diagram | `docs/architecture.md` |
| Monitoring evidence / checklist | `docs/monitoring.md` |

## 7. Important metric definitions

- **Orders per city:** distinct order IDs observed for the city.
- **Average delivery time:** average of `delivered_at - placed_at` for orders that have both timestamps and a delivered status.
- **Cancelled orders:** distinct orders whose latest status event is `cancelled`.
- All event timestamps are ISO-8601 UTC timestamps.
- Events are deduplicated by globally unique `event_id`.
- For each order field, the event with the newest event timestamp wins. Therefore, an older late event cannot overwrite a newer field value, while a previously missing placement timestamp can still be filled by a late-arriving placement event.

## 8. Production considerations

For production, replace the JSONL file with SQS, Kinesis Data Streams or Kafka; use DynamoDB conditional writes / transactions for idempotency; configure a dead-letter queue, retries, retention, IAM least privilege, encryption, alarms and dashboards. Define a business-approved lateness window and correction policy before publishing financial or SLA metrics.
