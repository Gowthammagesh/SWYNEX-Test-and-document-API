# Inventory API — Task 04: Test and Document API

**Base URL:** `http://127.0.0.1:8000`  
**Base path:** `/api/v1`  
**Runtime:** Python 3 standard library; in-memory simulated data  
**Data:** 24 fictional records from the supplied `practice-data.csv`

## Authentication

All endpoints require a bearer token in this simulation:
- `Authorization: Bearer demo-owner-token` — read and write access
- `Authorization: Bearer demo-agent-token` — read-only access
- `Authorization: Bearer demo-requester-token` — read-only access

These are public test fixtures, not real secrets. Do not use this token design in production. The `role` field in each inventory record is data and is not used to authenticate the caller.

## Endpoints

| Method | Path | Access | Success |
|---|---|---|---|
| GET | `/api/v1/items` | Any demo role | 200 |
| GET | `/api/v1/items/{record_id}` | Any demo role | 200 |
| POST | `/api/v1/items` | Owner | 201 |
| PATCH | `/api/v1/items/{record_id}` | Owner | 200 |
| DELETE | `/api/v1/items/{record_id}` | Owner | 200 |

## Data fields

`sku` (text; preserve as text), `name` (text), `quantity` (non-negative integer count), `reorder_level` (non-negative integer count), and `role` (one of owner/requester/agent in this simulation). `record_id` is a generated API identifier (`INV-001` etc.) because SKUs repeat in the supplied dataset. The original five fields are retained.

## Example requests

List records:
```http
GET /api/v1/items
Authorization: Bearer demo-agent-token
```

Create:
```http
POST /api/v1/items
Authorization: Bearer demo-owner-token
Content-Type: application/json

{"sku":"SKU-900","name":"Synthetic item","quantity":5,"reorder_level":2,"role":"owner"}
```

Update quantity:
```http
PATCH /api/v1/items/INV-001
Authorization: Bearer demo-owner-token
Content-Type: application/json

{"quantity":7}
```

Delete:
```http
DELETE /api/v1/items/INV-001
Authorization: Bearer demo-owner-token
```

## Status codes

- `200 OK`: successful read, update, or delete
- `201 Created`: successful create
- `400 Bad Request`: invalid JSON, missing/unknown fields, blank text, negative or non-integer quantities, empty PATCH
- `401 Unauthorized`: missing or invalid bearer token
- `403 Forbidden`: authenticated read-only role attempts a write operation
- `404 Not Found`: record or route does not exist

## Validation constraints

- Create requires all five supplied fields.
- Update accepts one or more supplied fields; empty objects are rejected.
- `sku`, `name`, `role` must be non-empty strings.
- `quantity` and `reorder_level` must be non-negative integers; booleans are rejected.
- Unknown fields are rejected.
- Allowed record-role values are the observed practice values `owner`, `requester`, and `agent`; this is a documented assumption, not a rule stated in the dictionary.

## Test coverage and results

Run `python -m unittest discover -s tests -v`. The tests cover collection read, not-found, invalid input, unauthorized access, forbidden write access, and create/update/delete flow. See `evidence/test-results.txt` and `evidence/validation-results.csv`.

## Assumptions and limitations

- The preceding task output was not supplied with this Task 04 upload. Per the learning guide, the baseline was reconstructed from the supplied 24-row practice CSV.
- Since SKUs repeat, each row receives a generated `record_id` for API resource addressing. This identifier is added in memory and does not alter the original source CSV.
- The API uses in-memory storage. Changes reset when the process restarts; no database persistence is implemented.
- Demo bearer tokens are hard-coded test fixtures and provide no production-grade identity, password handling, token expiry, or cryptographic verification.
- The API is local only; it does not access real accounts or production systems.
- No pagination, filtering, rate limiting, audit log, TLS, or concurrent-write handling is included.
