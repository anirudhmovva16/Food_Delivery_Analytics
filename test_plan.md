# Duplicate and late-event test plan

| Test | Input condition | Expected result |
|---|---|---|
| Duplicate event | Same `event_id` appears twice | Second record ignored; one state change |
| Late placement | Delivery arrives before placement | Placement timestamp is filled later; delivery duration is correct |
| Older status event | Older placement arrives after newer cancellation | Status remains cancelled |
| Normal delivery | Placement then delivery | Delivery duration included in city average |
| Cancellation | Placement then cancellation | Counted as cancelled; not included in average delivery time |

## Automated tests

Run:

```bash
py -m unittest discover -s tests -v
```

The test suite validates duplicate suppression, late placement handling and event-time status precedence.

## Sample stream evidence

`data/events.jsonl` intentionally contains:
- a repeated `evt-004` delivery event for `ORD-1001`;
- `ORD-2001` delivery event `evt-011` before its earlier placement event `evt-010`.

Expected consumer summary on a clean run:
- Records read: 11
- Events applied: 10
- Duplicates ignored: 1

Expected KPI values:
- Hyderabad: 3 total orders, 2 delivered, 1 cancelled, 35.0 average delivery minutes.
- Bengaluru: 1 total order, 1 delivered, 0 cancelled, 40.0 average delivery minutes.
