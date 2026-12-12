import pytest

from app.models import Booking, Event


def book(client, headers, event_id, tickets):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


def seats_left(db_session, event_id):
    db_session.expire_all()
    return db_session.get(Event, event_id).available_seats


def test_booking_reduces_seats_and_stores_full_record(client, user_headers, make_event, db_session):
    event = make_event(seats=10, price=150.0)
    res = book(client, user_headers, event.id, 3)
    assert res.status_code == 201
    body = res.json()
    assert body["tickets"] == 3 and body["total_price"] == 450.0
    assert body["status"] == "confirmed" and body["booked_at"] and body["event_name"] == event.name
    assert seats_left(db_session, event.id) == 7
    stored = db_session.query(Booking).one()
    assert stored.event_id == event.id and stored.tickets == 3


def test_total_price_uses_price_at_time_of_booking(client, user_headers, admin_headers, make_event):
    event = make_event(price=100.0)
    booking = book(client, user_headers, event.id, 2).json()
    client.put(f"/api/events/{event.id}", json={"ticket_price": 999.0}, headers=admin_headers)
    mine = client.get("/api/bookings/me", headers=user_headers).json()
    assert booking["total_price"] == 200.0 and mine[0]["total_price"] == 200.0


@pytest.mark.parametrize("bad", [0, -1, 1.5, "2", True, None])
def test_invalid_ticket_counts_are_rejected_and_seats_unchanged(client, user_headers, make_event, db_session, bad):
    event = make_event(seats=10)
    res = client.post(f"/api/events/{event.id}/book", json={"tickets": bad}, headers=user_headers)
    assert res.status_code == 422
    assert seats_left(db_session, event.id) == 10
    assert db_session.query(Booking).count() == 0


def test_cannot_book_more_than_available_seats(client, user_headers, make_event, db_session):
    event = make_event(seats=3)
    res = book(client, user_headers, event.id, 4)
    assert res.status_code == 400 and "3" in res.json()["detail"]
    assert seats_left(db_session, event.id) == 3
    assert db_session.query(Booking).count() == 0


def test_booking_all_seats_sells_out_the_event(client, user_headers, make_event, db_session):
    event = make_event(seats=2)
    assert book(client, user_headers, event.id, 2).status_code == 201
    res = book(client, user_headers, event.id, 1)
    assert res.status_code == 400 and "sold out" in res.json()["detail"]
    assert seats_left(db_session, event.id) == 0


def test_past_event_cannot_be_booked(client, user_headers, make_event, db_session):
    event = make_event(days=-1, seats=10)
    res = book(client, user_headers, event.id, 1)
    assert res.status_code == 400 and "already started" in res.json()["detail"]
    assert seats_left(db_session, event.id) == 10


def test_booking_unknown_event_is_404_and_needs_login(client, user_headers, make_event):
    event = make_event()
    assert book(client, user_headers, 999, 1).status_code == 404
    assert client.post(f"/api/events/{event.id}/book", json={"tickets": 1}).status_code == 401
