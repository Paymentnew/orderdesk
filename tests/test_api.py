import os
import tempfile

os.environ["ORDERDESK_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
AUTH = {"x-api-token": "test-token"}


def test_create_and_list_customers():
    client.post("/customers", json={"name": "Asha Rao", "email": "asha@example.com"}, headers=AUTH)
    body = client.get("/customers", headers=AUTH).json()
    assert body["items"][0]["name"] == "Asha Rao"


def test_customers_require_token():
    assert client.get("/customers").status_code == 401


def test_total_after_new_order():
    client.post("/orders", json={"customer_id": 1, "amount": 500}, headers=AUTH)
    assert client.get("/dashboard/totals").json()["total_sales"] == 500


def test_total_after_order_update():
    response = client.post("/orders", json={"customer_id": 1, "amount": 500}, headers=AUTH)
    order_id = response.json()["id"]
    total_before_update = client.get("/dashboard/totals").json()["total_sales"]

    client.put(f"/orders/{order_id}", json={"customer_id": 1, "amount": 750}, headers=AUTH)

    assert client.get("/dashboard/totals").json()["total_sales"] == total_before_update + 250
