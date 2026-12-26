"""Small simulated Inventory API using only Python's standard library.

Run: python app.py
Demo tokens are intentionally public test fixtures, NOT real credentials.
"""
import json
import re
from pathlib import Path
from wsgiref.simple_server import make_server
import csv

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "input" / "practice-data.csv"
RECORDS = {}
NEXT_ID = 1
TOKENS = {
    "demo-owner-token": "owner",
    "demo-agent-token": "agent",
    "demo-requester-token": "requester",
}
FIELDS = {"sku", "name", "quantity", "reorder_level", "role"}
TEXT_FIELDS = {"sku", "name", "role"}
ALLOWED_ROLES = {"owner", "requester", "agent"}

def load_data():
    global RECORDS, NEXT_ID
    RECORDS = {}
    with DATA_FILE.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["quantity"] = int(row["quantity"])
            row["reorder_level"] = int(row["reorder_level"])
            rid = f"INV-{NEXT_ID:03d}"
            RECORDS[rid] = {"record_id": rid, **row}
            NEXT_ID += 1

def json_response(start_response, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    start_response(status, [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),
    ])
    return [body]

def validate_fields(data, partial=False):
    if not isinstance(data, dict) or not data:
        return "Request body must be a non-empty JSON object."
    unknown = set(data) - FIELDS
    if unknown:
        return "Unknown field(s): " + ", ".join(sorted(unknown))
    if not partial:
        missing = FIELDS - set(data)
        if missing:
            return "Missing field(s): " + ", ".join(sorted(missing))
    for key in TEXT_FIELDS & set(data):
        if not isinstance(data[key], str) or not data[key].strip():
            return f"{key} must be a non-empty string."
    for key in ("quantity", "reorder_level"):
        if key in data:
            value = data[key]
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                return f"{key} must be a non-negative integer."
    if "role" in data and data["role"] not in ALLOWED_ROLES:
        return "role must be owner, requester, or agent."
    return None

def application(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET").upper()
    path = environ.get("PATH_INFO", "")
    auth = environ.get("HTTP_AUTHORIZATION", "")
    match = re.fullmatch(r"/api/v1/items/([^/]+)", path)

    # Every route requires a demo bearer token. Write actions are owner-only.
    token = auth.removeprefix("Bearer ").strip() if auth.startswith("Bearer ") else ""
    caller_role = TOKENS.get(token)
    if caller_role is None:
        return json_response(start_response, "401 Unauthorized",
                             {"error": "UNAUTHORIZED", "message": "Valid demo bearer token required."})
    if method in {"POST", "PATCH", "DELETE"} and caller_role != "owner":
        return json_response(start_response, "403 Forbidden",
                             {"error": "FORBIDDEN", "message": "Owner role required for write operations."})

    if path == "/api/v1/items" and method == "GET":
        return json_response(start_response, "200 OK",
                             {"count": len(RECORDS), "items": list(RECORDS.values())})

    if path == "/api/v1/items" and method == "POST":
        try:
            length = int(environ.get("CONTENT_LENGTH") or 0)
            payload = json.loads(environ["wsgi.input"].read(length) or b"{}")
        except (ValueError, KeyError, json.JSONDecodeError):
            return json_response(start_response, "400 Bad Request",
                                 {"error": "INVALID_JSON", "message": "Request body must contain valid JSON."})
        error = validate_fields(payload)
        if error:
            return json_response(start_response, "400 Bad Request",
                                 {"error": "VALIDATION_ERROR", "message": error})
        global NEXT_ID
        rid = f"INV-{NEXT_ID:03d}"
        NEXT_ID += 1
        record = {"record_id": rid, **payload}
        RECORDS[rid] = record
        return json_response(start_response, "201 Created", record)

    if match:
        rid = match.group(1)
        if rid not in RECORDS:
            return json_response(start_response, "404 Not Found",
                                 {"error": "ITEM_NOT_FOUND", "message": f"No item found for {rid}."})
        if method == "GET":
            return json_response(start_response, "200 OK", RECORDS[rid])
        if method == "PATCH":
            try:
                length = int(environ.get("CONTENT_LENGTH") or 0)
                payload = json.loads(environ["wsgi.input"].read(length) or b"{}")
            except (ValueError, KeyError, json.JSONDecodeError):
                return json_response(start_response, "400 Bad Request",
                                     {"error": "INVALID_JSON", "message": "Request body must contain valid JSON."})
            error = validate_fields(payload, partial=True)
            if error:
                return json_response(start_response, "400 Bad Request",
                                     {"error": "VALIDATION_ERROR", "message": error})
            RECORDS[rid].update(payload)
            return json_response(start_response, "200 OK", RECORDS[rid])
        if method == "DELETE":
            deleted = RECORDS.pop(rid)
            return json_response(start_response, "200 OK",
                                 {"message": "Item deleted.", "item": deleted})

    return json_response(start_response, "404 Not Found",
                         {"error": "ROUTE_NOT_FOUND", "message": "Endpoint not found."})

def run():
    load_data()
    print("Simulated Inventory API: http://127.0.0.1:8000")
    print("Demo tokens: demo-owner-token (read/write), demo-agent-token (read-only)")
    with make_server("127.0.0.1", 8000, application) as server:
        server.serve_forever()

if __name__ == "__main__":
    run()
