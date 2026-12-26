import io
import json
import sys
import unittest
from pathlib import Path
from wsgiref.util import setup_testing_defaults

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app

def request(method, path, payload=None, token="demo-owner-token"):
    body = b"" if payload is None else json.dumps(payload).encode("utf-8")
    environ = {}
    setup_testing_defaults(environ)
    environ.update({
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "CONTENT_LENGTH": str(len(body)),
        "CONTENT_TYPE": "application/json",
        "wsgi.input": io.BytesIO(body),
    })
    if token is not None:
        environ["HTTP_AUTHORIZATION"] = "Bearer " + token
    captured = {}
    def start_response(status, headers):
        captured["status"] = status
        captured["headers"] = headers
    raw = b"".join(app.application(environ, start_response))
    try:
        result = json.loads(raw.decode("utf-8"))
    except Exception:
        result = {"raw": raw.decode("utf-8")}
    return int(captured["status"].split()[0]), result

class InventoryAPITests(unittest.TestCase):
    def setUp(self):
        app.load_data()

    def test_get_collection(self):
        status, data = request("GET", "/api/v1/items")
        self.assertEqual(status, 200)
        self.assertEqual(data["count"], 24)

    def test_not_found(self):
        status, data = request("GET", "/api/v1/items/INV-999")
        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "ITEM_NOT_FOUND")

    def test_invalid_input(self):
        payload = {"sku":"SKU-900","name":"Synthetic item","quantity":-2,
                   "reorder_level":3,"role":"owner"}
        status, data = request("POST", "/api/v1/items", payload)
        self.assertEqual(status, 400)
        self.assertEqual(data["error"], "VALIDATION_ERROR")

    def test_unauthorized(self):
        payload = {"sku":"SKU-901","name":"Synthetic item","quantity":2,
                   "reorder_level":1,"role":"owner"}
        status, data = request("POST", "/api/v1/items", payload, token=None)
        self.assertEqual(status, 401)
        self.assertEqual(data["error"], "UNAUTHORIZED")

    def test_forbidden_read_only_role(self):
        payload = {"sku":"SKU-902","name":"Synthetic item","quantity":2,
                   "reorder_level":1,"role":"owner"}
        status, data = request("POST", "/api/v1/items", payload, token="demo-agent-token")
        self.assertEqual(status, 403)
        self.assertEqual(data["error"], "FORBIDDEN")

    def test_create_update_delete(self):
        payload = {"sku":"SKU-903","name":"Synthetic item","quantity":2,
                   "reorder_level":1,"role":"owner"}
        status, created = request("POST", "/api/v1/items", payload)
        self.assertEqual(status, 201)
        rid = created["record_id"]
        status, updated = request("PATCH", f"/api/v1/items/{rid}", {"quantity":7})
        self.assertEqual(status, 200)
        self.assertEqual(updated["quantity"], 7)
        status, deleted = request("DELETE", f"/api/v1/items/{rid}")
        self.assertEqual(status, 200)
        self.assertEqual(deleted["message"], "Item deleted.")

if __name__ == "__main__":
    unittest.main(verbosity=2)
