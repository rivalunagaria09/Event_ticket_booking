from datetime import timedelta

from app import clock
from app.models import Event


def book(client, headers, event_id, tickets=2):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers).json()


def seats_left(db_session, event_id):
    db_session.expire_all()
    return db_session.get(Event, event_id).available_seats


def test_cancel_marks_cancelled_and_returns_seats(client, user_headers, make_event, db_session):
    event = make_event(seats=10)
    booking = book(client, user_headers, event.id, 3)
    assert seats_left(db_session, event.id) == 7
    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert res.status_code == 200 and res.json()["status"] == "cancelled" and res.json()["can_cancel"] is False
    assert seats_left(db_session, event.id) == 10


def test_only_the_owner_can_cancel(client, user_headers, make_user, make_event, db_session):
    event = make_event(seats=10)
    booking = book(client, user_headers, event.id, 2)
    other = make_user("other@test.com")
    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=other)
    assert res.status_code == 403
    assert seats_left(db_session, event.id) == 8
    assert client.get("/api/bookings/me", headers=user_headers).json()[0]["status"] == "confirmed"


def test_booking_cannot_be_cancelled_twice(client, user_headers, make_event, db_session):
    event = make_event(seats=10)
    booking = book(client, user_headers, event.id, 2)
    client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    again = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert again.status_code == 409
    assert seats_left(db_session, event.id) == 10  # seats returned only once


def test_cannot_cancel_after_event_started(client, user_headers, make_event, db_session):
    event = make_event(seats=10)
    booking = book(client, user_headers, event.id, 2)
    event.date_time = clock.utc_now() - timedelta(hours=1)  # the event has now started
    db_session.commit()
    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert res.status_code == 400 and "already started" in res.json()["detail"]
    assert seats_left(db_session, event.id) == 8


def test_cancel_unknown_booking_is_404_and_needs_login(client, user_headers):
    assert client.post("/api/bookings/999/cancel", headers=user_headers).status_code == 404
    assert client.post("/api/bookings/1/cancel").status_code == 401


def test_my_bookings_lists_only_my_bookings_newest_first_with_can_cancel(client, user_headers, make_user, make_event, db_session):
    first, second = make_event(name="First"), make_event(name="Second")
    book(client, user_headers, first.id, 1)
    book(client, user_headers, second.id, 1)
    book(client, make_user("other@test.com"), first.id, 1)
    mine = client.get("/api/bookings/me", headers=user_headers).json()
    assert [b["event_name"] for b in mine] == ["Second", "First"]
    assert all(b["can_cancel"] for b in mine)
    first.date_time = clock.utc_now() - timedelta(hours=1)
    db_session.commit()
    mine = client.get("/api/bookings/me", headers=user_headers).json()
    assert {b["event_name"]: b["can_cancel"] for b in mine} == {"Second": True, "First": False}
