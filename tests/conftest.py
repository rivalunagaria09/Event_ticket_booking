"""Shared test setup: every test gets its own fresh SQLite file database."""
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app import clock
from app.database import Base, get_db, make_engine
from app.main import app
from app.models import ROLE_ADMIN, Event, User

PASSWORD = "Passw0rd!"


@pytest.fixture()
def db_session(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        factory = sessionmaker(bind=db_session.get_bind(), autoflush=False, expire_on_commit=False)
        s = factory()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def _login_headers(client, email):
    res = client.post("/api/auth/login", json={"email": email, "password": PASSWORD})
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture()
def make_user(client, db_session):
    """make_user("a@x.com", admin=True) -> auth headers for that user."""
    def _make(email="user@test.com", admin=False):
        client.post("/api/auth/register", json={"email": email, "full_name": "Test Person", "password": PASSWORD})
        if admin:
            user = db_session.query(User).filter_by(email=email).one()
            user.role = ROLE_ADMIN
            db_session.commit()
        return _login_headers(client, email)
    return _make


@pytest.fixture()
def user_headers(make_user):
    return make_user("user@test.com")


@pytest.fixture()
def admin_headers(make_user):
    return make_user("admin@test.com", admin=True)


@pytest.fixture()
def make_event(db_session):
    """Insert an event straight into the DB (lets us create past events too)."""
    counter = {"n": 0}

    def _make(days=7, seats=10, price=100.0, **overrides):
        counter["n"] += 1
        fields = dict(event_code=f"EVT-{counter['n']}", name=f"Event {counter['n']}", venue="Main Hall",
                      category="concert", date_time=clock.utc_now() + timedelta(days=days),
                      ticket_price=price, available_seats=seats)
        fields.update(overrides)
        event = Event(**fields)
        db_session.add(event)
        db_session.commit()
        return event
    return _make


def event_payload(**overrides):
    body = {"event_code": "NEW-1", "name": "New Event", "venue": "Hall A", "category": "theatre",
            "date_time": (clock.utc_now() + timedelta(days=3)).isoformat() + "Z",
            "ticket_price": 250.0, "available_seats": 40}
    body.update(overrides)
    return body
