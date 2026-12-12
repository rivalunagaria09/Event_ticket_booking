from datetime import datetime, timedelta, timezone

import jwt

from app import config
from app.security import ALGORITHM, hash_password, verify_password
from tests.conftest import PASSWORD


def register(client, **overrides):
    body = {"email": "a@test.com", "full_name": "Alice", "password": PASSWORD}
    body.update(overrides)
    return client.post("/api/auth/register", json=body)


def test_register_creates_normal_user_without_leaking_password(client):
    res = register(client, email="Alice@Test.com")
    assert res.status_code == 201
    body = res.json()
    assert body["email"] == "alice@test.com" and body["role"] == "user"
    assert "password" not in body and "password_hash" not in body


def test_duplicate_email_is_rejected(client):
    register(client)
    res = register(client)
    assert res.status_code == 409
    assert "already exists" in res.json()["detail"]


def test_invalid_email_and_short_password_are_rejected(client):
    assert register(client, email="not-an-email").status_code == 422
    assert register(client, password="short").status_code == 422


def test_admin_email_from_settings_becomes_admin(client, monkeypatch):
    monkeypatch.setenv("ADMIN_EMAILS", "boss@test.com")
    assert register(client, email="boss@test.com").json()["role"] == "admin"


def test_login_returns_token_and_user(client):
    register(client)
    res = client.post("/api/auth/login", json={"email": "a@test.com", "password": PASSWORD})
    assert res.status_code == 200
    assert res.json()["token_type"] == "bearer" and res.json()["access_token"]
    assert res.json()["user"]["email"] == "a@test.com"


def test_wrong_password_and_unknown_email_give_same_error(client):
    register(client)
    wrong = client.post("/api/auth/login", json={"email": "a@test.com", "password": "nope-nope-1"})
    unknown = client.post("/api/auth/login", json={"email": "x@test.com", "password": PASSWORD})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_protected_route_needs_a_token(client):
    assert client.get("/api/events").status_code == 401
    assert client.get("/api/events", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_expired_token_is_rejected(client):
    register(client)
    expired = jwt.encode({"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
                         config.secret_key(), algorithm=ALGORITHM)
    res = client.get("/api/events", headers={"Authorization": f"Bearer {expired}"})
    assert res.status_code == 401


def test_password_hash_is_not_plain_text_and_verifies():
    hashed = hash_password("Secret123")
    assert hashed != "Secret123"
    assert verify_password("Secret123", hashed)
    assert not verify_password("Wrong123", hashed)
