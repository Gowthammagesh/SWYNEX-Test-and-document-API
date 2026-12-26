# Validation Report — Task 04

Automated test command: `python -m unittest discover -s tests -v`

- **T01 — Normal input / collection read:** Expected `200 OK; 24 practice records returned`; observed `200 OK; count=24` — **PASS**. Evidence: test_get_collection passed; see test-results.txt.
- **T02 — Not found:** Expected `404 Not Found for unknown record_id`; observed `404 Not Found; ITEM_NOT_FOUND` — **PASS**. Evidence: test_not_found passed; see test-results.txt.
- **T03 — Invalid input:** Expected `400 Bad Request for negative quantity`; observed `400 Bad Request; VALIDATION_ERROR` — **PASS**. Evidence: test_invalid_input passed; see test-results.txt.
- **T04 — Unauthorized request:** Expected `401 Unauthorized when bearer token is missing`; observed `401 Unauthorized; UNAUTHORIZED` — **PASS**. Evidence: test_unauthorized passed; see test-results.txt.
- **T05 — Authenticated but forbidden write:** Expected `403 Forbidden for agent write request`; observed `403 Forbidden; FORBIDDEN` — **PASS**. Evidence: test_forbidden_read_only_role passed; see test-results.txt.
- **T06 — CRUD lifecycle:** Expected `POST 201, PATCH 200, DELETE 200`; observed `POST 201; PATCH 200; DELETE 200` — **PASS**. Evidence: test_create_update_delete passed; see test-results.txt.

All six tests passed in the local WSGI application test harness. This evidence does not claim that a public/deployed API was tested.
