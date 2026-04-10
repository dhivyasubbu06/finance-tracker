"""Tests for analytics endpoints."""


def _seed(client, token):
    for payload in [
        {"amount": 5000, "type": "income", "category": "salary"},
        {"amount": 200, "type": "expense", "category": "food"},
        {"amount": 100, "type": "expense", "category": "transport"},
    ]:
        client.post("/api/v1/transactions/", json=payload, headers={"Authorization": f"Bearer {token}"})


def test_summary(client, admin_token):
    _seed(client, admin_token)
    resp = client.get("/api/v1/analytics/summary", headers={"Authorization": f"Bearer {admin_token}"})
    data = resp.json()
    assert data["total_income"] == 5000
    assert data["total_expenses"] == 300
    assert data["balance"] == 4700


def test_category_breakdown_viewer_forbidden(client, viewer_token):
    resp = client.get("/api/v1/analytics/category-breakdown", headers={"Authorization": f"Bearer {viewer_token}"})
    assert resp.status_code == 403
