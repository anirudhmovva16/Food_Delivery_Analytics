# Architecture and workflow

## Logical architecture

```mermaid
flowchart LR
    A[Order service] --> Q[Queue / stream<br/>SQS, Kinesis or Kafka]
    B[Rider service] --> Q
    C[Restaurant service] --> Q
    Q --> D[Consumer / event processor]
    D --> E{Event ID already processed?}
    E -- Yes --> F[Ignore duplicate]
    E -- No --> G[Validate and apply event-time rules]
    G --> H[(DynamoDB OrderState)]
    G --> I[(DynamoDB ProcessedEvents)]
    H --> J[City KPI aggregation]
    J --> K[(DynamoDB CityKPI)]
    J --> L[Dashboard / API]
    D --> M[Logs, metrics and alarms]
```

## Local demonstration workflow

```text
[Generate sample events]
          |
          v
[Write JSON Lines stream]
          |
          v
[Consumer reads each event]
          |
          v
[Validate required fields]
          |
          v
[Check event_id for duplicate]
       /       \
    Yes         No
     |           |
[Ignore]   [Update order state]
                 |
                 v
       [Use event timestamps]
                 |
                 v
       [Calculate city KPIs]
                 |
                 v
      [Print and save JSON report]
```

## Event flow

The order, rider and restaurant services publish events. A stream consumer validates and processes each event. An idempotency record prevents the same event from being applied more than once. Order state is updated using event timestamps so arrival order does not decide which field value wins. The aggregation layer computes city-level order counts, average completed delivery duration and cancellations.

The local project simulates the queue/stream and state store with a JSONL file and SQLite. In AWS, use SQS or Kinesis Data Streams and the DynamoDB tables described in `dynamodb_design.md`.
