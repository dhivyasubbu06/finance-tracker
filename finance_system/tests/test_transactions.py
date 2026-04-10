"""Tests for transaction CRUD and role-based access."""


def _create_txn(client, token, **overrides):
    payload = {
        "amount": 100.50,
        "type": "income",
        "category": "salary",
        "description": "Test",
    }
    payload.update(overrides)
    return client.post(
        "/api/v1/transactions/",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )


def test_create_transaction_admin(client, admin_token):
    resp = _create_txn(client, admin_token)
    assert resp.status_code == 201
    assert resp.json()["amount"] == 100.50


def test_create_transaction_viewer_forbidden(client, viewer_token):
    resp = _create_txn(client, viewer_token)
    assert resp.status_code == 403


def test_list_transactions(client, admin_token):
    _create_txn(client, admin_token)
    _create_txn(client, admin_token, amount=200, type="expense", category="food")
    resp = client.get(
        "/api/v1/transactions/",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_filter_by_type(client, admin_token):
    _create_txn(client, admin_token, type="income")
    _create_txn(client, admin_token, type="expense", category="food")
    resp = client.get(
        "/api/v1/transactions/?type=income",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert len(resp.json()) == 1


def test_update_transaction(client, admin_token):
    txn_id = _create_txn(client, admin_token).json()["id"]
    resp = client.put(
        f"/api/v1/transactions/{txn_id}",
        json={"amount": 999.99},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["amount"] == 999.99


def test_delete_transaction(client, admin_token):
    txn_id = _create_txn(client, admin_token).json()["id"]
    resp = client.delete(
        f"/api/v1/transactions/{txn_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 204


def test_invalid_amount(client, admin_token):
    resp = _create_txn(client, admin_token, amount=-50)
    assert resp.status_code == 422
