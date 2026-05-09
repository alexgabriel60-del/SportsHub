def _auth(client, email):
    client.post("/api/v1/auth/register", json={
        "email": email, "password": "StrongPass1!", "full_name": email
    })
    t = client.post("/api/v1/auth/login", json={
        "email": email, "password": "StrongPass1!"
    }).get_json()
    return {"Authorization": f"Bearer {t['access_token']}"}


def test_create_match_creator_is_participant(client):
    h = _auth(client, "match_cr@x.io")
    r = client.post("/api/v1/matches", json={
        "sport_id": 1,
        "scheduled_at": "2027-07-01T18:00:00+00:00",
        "max_players": 10,
    }, headers=h)
    assert r.status_code == 201
    match = r.get_json()
    me = client.get("/api/v1/auth/me", headers=h).get_json()
    assert any(p["user_id"] == me["id"] for p in match["participants"])


def test_double_join_returns_409(client):
    h = _auth(client, "match_dj@x.io")
    m = client.post("/api/v1/matches", json={
        "sport_id": 1,
        "scheduled_at": "2027-07-02T18:00:00+00:00",
        "max_players": 10,
    }, headers=h).get_json()
    r = client.post(f"/api/v1/matches/{m['id']}/join", headers=h)
    assert r.status_code == 409


def test_matchmaking_returns_list(client):
    h = _auth(client, "match_mm@x.io")
    r = client.get("/api/v1/matches/matchmaking?from=2027-01-01T00:00:00", headers=h)
    assert r.status_code == 200
    assert "items" in r.get_json()
