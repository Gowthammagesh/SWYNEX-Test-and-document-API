# SWYNEX Backend Internship — Task 04: Test and Document API

## Project
A locally runnable, simulated Inventory API with CRUD operations, bearer-token access checks, API documentation, automated tests, and validation evidence.

## Requirements
- Python 3.9 or later
- No third-party packages required

## Run the API
```bash
python app.py
```
Then use `http://127.0.0.1:8000/api/v1/items` with an `Authorization: Bearer ...` header. Demo tokens are documented in `docs/API_DOCUMENTATION.md`.

## Run automated tests
```bash
python -m unittest discover -s tests -v
```
The tests exercise the WSGI application directly using Python's standard-library test utilities. They are reproducible local application tests, not tests against a deployed public service.

## Original-to-output workflow
1. Keep the supplied Task Brief, Learning Guide, Data Dictionary, Practice Data, Mock Input, Validation Template and Submission Checklist unchanged under `input/`.
2. Read the data dictionary and practice CSV; preserve the five supplied fields and the 24 source records.
3. Reconstruct a baseline because the preceding task output was not included with this upload, as allowed by the Learning Guide.
4. Load records into a separate in-memory store and generate `record_id` values because SKU values repeat.
5. Implement CRUD routes and authentication/authorization checks.
6. Run the automated test suite and record expected and observed outcomes in `evidence/`.
7. Review API documentation and limitations.

## Evidence
- `evidence/validation-results.csv`: completed copy of the supplied validation template, expanded to include all six scenarios.
- `evidence/test-results.txt`: captured unittest output.
- `evidence/validation-report.md`: concise test outcome report.

## Safety and scope
All records are fictional practice data. Demo tokens are non-secret test fixtures. Do not reuse them in a real application. No production service or real account is accessed.
