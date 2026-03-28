"""API integration tests."""

from datetime import date, datetime, time, timezone


def sample_order_payload():
    return {
        "grocery_list_id": "gl_abc123",
        "customer": {
            "customer_id": "cust_456",
            "name": "Jane Doe",
            "allergies": ["peanuts"],
            "dietary_preferences": ["low-sodium"],
            "delivery_address": {
                "street": "123 Main St",
                "city": "Oakland",
                "state": "CA",
                "zip": "94612",
            },
            "contact_phone": "510-555-1234",
        },
        "meal_plan_id": "mp_789",
        "items": [
            {
                "item_id": "item_001",
                "name": "Salmon Fillet",
                "category": "protein",
                "quantity": 2,
                "unit": "lb",
                "notes": "wild-caught preferred",
                "substitution_ok": True,
            }
        ],
        "delivery_window": {
            "date": str(date(2025, 3, 28)),
            "time_start": str(time(14, 0)),
            "time_end": str(time(18, 0)),
        },
        "created_at": datetime(2025, 3, 26, 12, 0, tzinfo=timezone.utc).isoformat(),
    }


def test_order_lifecycle_and_exports(client):
    create_response = client.post("/api/orders", json=sample_order_payload())
    assert create_response.status_code == 200
    created = create_response.json()
    order_id = created["order_id"]
    assert created["order"]["status"] == "validated"

    list_response = client.get("/api/orders")
    assert list_response.status_code == 200
    assert list_response.json()["count"] == 1

    status_response = client.put(
        f"/api/orders/{order_id}/status",
        json={"status": "sourcing", "updated_by": "tester", "notes": "start sourcing"},
    )
    assert status_response.status_code == 200
    assert status_response.json()["order"]["status"] == "sourcing"

    exports_response = client.get("/api/exports/vendor-feeds")
    assert exports_response.status_code == 200
    assert len(exports_response.json()["vendor_feeds"]) >= 1


def test_rule_seed_and_mock_generation(client):
    seed_response = client.post("/api/rules/seed")
    assert seed_response.status_code == 200
    assert seed_response.json()["count"] >= 4

    example_response = client.get("/api/mock/example")
    assert example_response.status_code == 200
    assert example_response.json()["grocery_list_id"].startswith("gl_")

    mock_response = client.post("/api/mock/generate?count=3")
    assert mock_response.status_code == 200
    assert mock_response.json()["count"] == 3

    reset_response = client.post("/api/mock/reset")
    assert reset_response.status_code == 200
    assert reset_response.json()["status"] == "reset"

    list_response = client.get("/api/orders")
    assert list_response.json()["count"] == 0


def test_dashboard_and_demo_routes_are_served(client):
    dashboard_response = client.get("/dashboard/")
    assert dashboard_response.status_code == 200
    assert "HealthLink routing control room" in dashboard_response.text

    example_response = client.get("/api/mock/example")
    assert example_response.status_code == 200
