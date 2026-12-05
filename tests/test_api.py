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


def test_orders_pagination_preserves_legacy_response_and_returns_ordered_pages():
    before = client.get("/orders", headers=AUTH).json()
    created = [
        client.post("/orders", json={"customer_id": 1, "amount": amount}, headers=AUTH).json()
        for amount in (101, 102, 103)
    ]

    legacy_response = client.get("/orders", headers=AUTH)
    assert legacy_response.json() == before + created
    assert isinstance(legacy_response.json(), list)
    assert client.get("/orders?page_size=2", headers=AUTH).json() == (before + created)[:2]
    assert client.get("/orders?page=2&page_size=2", headers=AUTH).json() == (before + created)[2:4]


def test_orders_pagination_defaults_missing_parameter():
    existing = client.get("/orders", headers=AUTH).json()
    created = [
        client.post("/orders", json={"customer_id": 1, "amount": amount}, headers=AUTH).json()
        for amount in range(1, 22)
    ]
    all_orders = existing + created

    assert client.get("/orders?page=2", headers=AUTH).json() == all_orders[20:40]
    assert client.get("/orders?page_size=1", headers=AUTH).json() == all_orders[:1]


def test_orders_pagination_rejects_invalid_parameters():
    assert client.get("/orders?page=0", headers=AUTH).status_code == 422
    assert client.get("/orders?page_size=0", headers=AUTH).status_code == 422
    assert client.get("/orders?page_size=101", headers=AUTH).status_code == 422
