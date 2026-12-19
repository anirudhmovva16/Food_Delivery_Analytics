# Monitoring and operational evidence

## Local monitoring evidence

The local pipeline prints:
- number of records read;
- number of events applied;
- number of duplicate events ignored;
- number of unique event IDs stored;
- city KPI snapshot;
- output JSON file location.

Run `py run_pipeline.py --reset` and retain the terminal output as execution evidence. Run `py -m unittest discover -s tests -v` and retain the test summary as test evidence. The generated KPI snapshot is stored in `output/city_kpis.json`.

## Production CloudWatch dashboard recommendations

Create metrics and alarms for:

| Metric | Why it matters | Suggested alarm |
|---|---|---|
| Stream incoming records | Ingestion volume | Unexpected drop to zero |
| Consumer records processed | Consumer health | No progress while records are arriving |
| Iterator age / queue age | Processing lag | Above agreed latency SLO |
| Duplicate events | Producer retries / replay visibility | Sudden unusual increase |
| Invalid events | Schema or producer defects | Any sustained increase |
| Dead-letter queue depth | Failed processing | Greater than zero |
| DynamoDB throttled requests | Capacity / hot key issues | Any sustained throttling |
| KPI freshness timestamp | Dashboard freshness | Older than agreed freshness SLO |

## Operational controls

- Structured logs should include `event_id`, `order_id`, `event_type`, processing result and correlation ID.
- Do not log personal customer details or payment information.
- Configure retries with backoff and a dead-letter queue.
- Track late-event count and maximum event-time lateness.
- Publish the KPI update timestamp so consumers can see data freshness.
- Set retention, encryption, IAM least-privilege policies and alarms.
- Define an explicit event-time correction window and replay procedure.
