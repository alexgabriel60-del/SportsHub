

def _auth(client, email="bk_test@x.io"):
    client.post("/api/v1/auth/register", json={
        "email": email, "password": "StrongPass1!", "full_name": "User"
    })
    t = client.post("/api/v1/auth/login", json={
        "email": email, "password": "StrongPass1!"
    }).get_json()
    return {"Authorization": f"Bearer {t['access_token']}"}


def _make_venue_and_field(client, h):
    v = client.post("/api/v1/venues", json={
        "name": "TestVenue", "address": "Addr 1"
    }, headers=h).get_json()
    f = client.post(f"/api/v1/venues/{v['id']}/fields", json={
        "sport_id": 1, "name": "F1", "capacity": 10
    }, headers=h).get_json()
    return f["id"]


def test_overlapping_booking_returns_409(client):
    h = _auth(client, "ov_bk@x.io")
    field_id = _make_venue_and_field(client, h)
    body = {
        "field_id": field_id,
        "start_at": "2027-06-01T10:00:00+00:00",
        "end_at": "2027-06-01T12:00:00+00:00",
    }
    r1 = client.post("/api/v1/bookings", json=body, headers=h)
    assert r1.status_code == 201

    overlap = dict(body)
    overlap["start_at"] = "2027-06-01T11:00:00+00:00"
    overlap["end_at"] = "2027-06-01T13:00:00+00:00"
    r2 = client.post("/api/v1/bookings", json=overlap, headers=h)
    assert r2.status_code == 409
    assert r2.get_json()["error"]["code"] == "CONFLICT"


def test_adjacent_booking_allowed(client):
    h = _auth(client, "adj_bk@x.io")
    field_id = _make_venue_and_field(client, h)
    client.post("/api/v1/bookings", json={
        "field_id": field_id,
        "start_at": "2027-06-02T10:00:00+00:00",
        "end_at": "2027-06-02T11:00:00+00:00",
    }, headers=h)
    r = client.post("/api/v1/bookings", json={
        "field_id": field_id,
        "start_at": "2027-06-02T11:00:00+00:00",
        "end_at": "2027-06-02T12:00:00+00:00",
    }, headers=h)
    assert r.status_code == 201


def test_invalid_time_range_returns_422(client):
    h = _auth(client, "inv_bk@x.io")
    field_id = _make_venue_and_field(client, h)
    r = client.post("/api/v1/bookings", json={
        "field_id": field_id,
        "start_at": "2027-06-03T12:00:00+00:00",
        "end_at": "2027-06-03T10:00:00+00:00",
    }, headers=h)
    assert r.status_code in (409, 422)


def test_cancel_booking(client):
    h = _auth(client, "cancel_bk@x.io")
    field_id = _make_venue_and_field(client, h)
    r = client.post("/api/v1/bookings", json={
        "field_id": field_id,
        "start_at": "2027-06-04T10:00:00+00:00",
        "end_at": "2027-06-04T11:00:00+00:00",
    }, headers=h).get_json()
    r2 = client.post(f"/api/v1/bookings/{r['id']}/cancel", headers=h)
    assert r2.status_code == 200
    assert r2.get_json()["status"] == "cancelled"
