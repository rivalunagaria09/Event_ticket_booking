from app.models import Booking
from tests.conftest import event_payload


def test_admin_can_create_event(client, admin_headers):
    res = client.post("/api/events", json=event_payload(), headers=admin_headers)
    assert res.status_code == 201
    body = res.json()
    assert body["id"] and body["event_code"] == "NEW-1" and body["available_seats"] == 40
    assert body["date_time"].endswith("Z")


def test_normal_user_cannot_create_update_delete_or_add_seats(client, user_headers, make_event):
    event = make_event()
    assert client.post("/api/events", json=event_payload(), headers=user_headers).status_code == 403
    assert client.put(f"/api/events/{event.id}", json={"name": "x"}, headers=user_headers).status_code == 403
    assert client.delete(f"/api/events/{event.id}", headers=user_headers).status_code == 403
    assert client.post(f"/api/events/{event.id}/add-seats", json={"seats": 5}, headers=user_headers).status_code == 403


def test_duplicate_event_code_is_rejected_on_create(client, admin_headers):
    client.post("/api/events", json=event_payload(), headers=admin_headers)
    res = client.post("/api/events", json=event_payload(name="Other"), headers=admin_headers)
    assert res.status_code == 409 and "NEW-1" in res.json()["detail"]


def test_update_to_another_events_code_is_rejected_but_own_code_is_fine(client, admin_headers, make_event):
    first, second = make_event(event_code="A-1"), make_event(event_code="B-1")
    clash = client.put(f"/api/events/{second.id}", json={"event_code": "A-1"}, headers=admin_headers)
    assert clash.status_code == 409
    same = client.put(f"/api/events/{first.id}", json={"event_code": "A-1", "name": "Renamed"}, headers=admin_headers)
    assert same.status_code == 200 and same.json()["name"] == "Renamed"


def test_update_changes_only_sent_fields(client, admin_headers, make_event):
    event = make_event(venue="Old Venue", price=100.0)
    res = client.put(f"/api/events/{event.id}", json={"ticket_price": 150.0}, headers=admin_headers)
    assert res.json()["ticket_price"] == 150.0 and res.json()["venue"] == "Old Venue"


def test_update_or_delete_unknown_event_is_404(client, admin_headers):
    assert client.put("/api/events/999", json={"name": "x"}, headers=admin_headers).status_code == 404
    assert client.delete("/api/events/999", headers=admin_headers).status_code == 404


def test_invalid_event_data_is_rejected(client, admin_headers):
    assert client.post("/api/events", json=event_payload(ticket_price=-5), headers=admin_headers).status_code == 422
    assert client.post("/api/events", json=event_payload(available_seats=-1), headers=admin_headers).status_code == 422
    assert client.post("/api/events", json=event_payload(name="  "), headers=admin_headers).status_code == 422


def test_delete_event(client, admin_headers, make_event):
    event = make_event()
    assert client.delete(f"/api/events/{event.id}", headers=admin_headers).status_code == 204
    assert client.get("/api/events", headers=admin_headers).json() == []


def test_cannot_delete_event_with_confirmed_bookings(client, admin_headers, user_headers, make_event):
    event = make_event()
    client.post(f"/api/events/{event.id}/book", json={"tickets": 1}, headers=user_headers)
    res = client.delete(f"/api/events/{event.id}", headers=admin_headers)
    assert res.status_code == 409


def test_can_delete_event_whose_bookings_are_all_cancelled(client, admin_headers, user_headers, make_event, db_session):
    event = make_event()
    booking = client.post(f"/api/events/{event.id}/book", json={"tickets": 1}, headers=user_headers).json()
    client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert client.delete(f"/api/events/{event.id}", headers=admin_headers).status_code == 204
    assert db_session.query(Booking).count() == 0


def test_list_shows_only_upcoming_events_soonest_first(client, user_headers, make_event):
    make_event(days=10, name="Later")
    make_event(days=-2, name="Past")
    make_event(days=2, name="Sooner")
    names = [e["name"] for e in client.get("/api/events", headers=user_headers).json()]
    assert names == ["Sooner", "Later"]


def test_admin_can_add_seats(client, admin_headers, make_event):
    event = make_event(seats=10)
    res = client.post(f"/api/events/{event.id}/add-seats", json={"seats": 50}, headers=admin_headers)
    assert res.status_code == 200 and res.json()["available_seats"] == 60


def test_add_seats_rejects_bad_numbers_and_unknown_event(client, admin_headers, make_event):
    event = make_event(seats=10)
    for bad in (0, -3, 2.5, "5"):
        res = client.post(f"/api/events/{event.id}/add-seats", json={"seats": bad}, headers=admin_headers)
        assert res.status_code == 422
    assert client.post("/api/events/999/add-seats", json={"seats": 5}, headers=admin_headers).status_code == 404
