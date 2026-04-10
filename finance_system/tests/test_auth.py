"""Tests for authentication endpoints."""


def test_register_and_login(client):
    resp = client.post("/api/v1/auth/register", json={
        "username": "newuser",
        "email": "new@test.com",
        "password": "pass1234",
    })
    assert resp.status_code == 201
    assert resp.json()["username"] == "newuser"

    resp = client.post("/api/v1/auth/login", json={
        "username": "newuser",
        "password": "pass1234",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_duplicate_register(client):
    payload = {"username": "dup", "email": "dup@test.com", "password": "pass1234"}
    client.post("/api/v1/auth/register", json=payload)
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409


def test_invalid_login(client):
    resp = client.post("/api/v1/auth/login", json={
        "username": "nobody",
        "password": "wrong",
    })
    assert resp.status_code == 401


def test_me_unauthenticated(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401
