from datetime import timedelta

from app import clock


def search(client, headers, **params):
    res = client.get("/api/events/search", params=params, headers=headers)
    assert res.status_code == 200, res.text
    return [e["name"] for e in res.json()]


def test_search_by_name_is_case_insensitive_and_partial(client, user_headers, make_event):
    make_event(name="Rock Night")
    make_event(name="Jazz Evening")
    assert search(client, user_headers, q="rock") == ["Rock Night"]


def test_search_by_venue_and_category(client, user_headers, make_event):
    make_event(name="A", venue="City Arena", category="sports")
    make_event(name="B", venue="Grand Theatre", category="theatre")
    assert search(client, user_headers, venue="arena") == ["A"]
    assert search(client, user_headers, category="THEATRE") == ["B"]


def test_search_by_price_range(client, user_headers, make_event):
    make_event(name="Cheap", price=100)
    make_event(name="Mid", price=500)
    make_event(name="Pricey", price=2000)
    assert search(client, user_headers, min_price=200, max_price=1000) == ["Mid"]
    assert search(client, user_headers, min_price=500) == ["Mid", "Pricey"]


def test_search_by_date_range_is_inclusive_of_the_end_day(client, user_headers, make_event):
    target = (clock.utc_now() + timedelta(days=5)).replace(hour=23, minute=30)
    make_event(name="Late on day 5", date_time=target)
    make_event(name="Day 20", days=20)
    day = target.date().isoformat()
    assert search(client, user_headers, date_from=day, date_to=day) == ["Late on day 5"]


def test_filters_can_be_combined(client, user_headers, make_event):
    make_event(name="Match", category="concert", price=300, venue="City Arena")
    make_event(name="Wrong price", category="concert", price=900, venue="City Arena")
    assert search(client, user_headers, category="concert", max_price=500, venue="arena") == ["Match"]


def test_search_never_returns_past_events(client, user_headers, make_event):
    make_event(name="Old", days=-1)
    assert search(client, user_headers, q="Old") == []


def test_reversed_ranges_are_rejected_with_clear_error(client, user_headers):
    bad_price = client.get("/api/events/search", params={"min_price": 10, "max_price": 5}, headers=user_headers)
    bad_date = client.get("/api/events/search", params={"date_from": "2030-02-01", "date_to": "2030-01-01"}, headers=user_headers)
    assert bad_price.status_code == 400 and "min_price" in bad_price.json()["detail"]
    assert bad_date.status_code == 400 and "date_from" in bad_date.json()["detail"]
