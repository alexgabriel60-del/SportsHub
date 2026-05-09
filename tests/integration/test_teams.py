def _auth(client, email):
    client.post("/api/v1/auth/register", json={
        "email": email, "password": "StrongPass1!", "full_name": email
    })
    t = client.post("/api/v1/auth/login", json={
        "email": email, "password": "StrongPass1!"
    }).get_json()
    return {"Authorization": f"Bearer {t['access_token']}"}


def test_create_team_captain_is_member(client):
    h = _auth(client, "cap_test@x.io")
    r = client.post("/api/v1/teams", json={
        "name": "Test Lions", "sport_id": 1
    }, headers=h)
    assert r.status_code == 201
    team = r.get_json()
    detail = client.get(f"/api/v1/teams/{team['id']}", headers=h).get_json()
    assert any(str(m["user_id"]) == team["captain_id"] for m in detail["members"])


def test_non_captain_cannot_update(client):
    h_cap = _auth(client, "cap_team2@x.io")
    h_other = _auth(client, "other_team@x.io")
    r = client.post("/api/v1/teams", json={
        "name": "Test Eagles", "sport_id": 1
    }, headers=h_cap).get_json()
    update = client.patch(f"/api/v1/teams/{r['id']}", json={"name": "Hacked"}, headers=h_other)
    assert update.status_code == 403


def test_double_join_request_returns_409(client):
    h_cap = _auth(client, "cap_team3@x.io")
    h_req = _auth(client, "req_team@x.io")
    t = client.post("/api/v1/teams", json={
        "name": "Test Hawks", "sport_id": 1
    }, headers=h_cap).get_json()
    r1 = client.post(f"/api/v1/teams/{t['id']}/join-requests", json={}, headers=h_req)
    assert r1.status_code == 201
    r2 = client.post(f"/api/v1/teams/{t['id']}/join-requests", json={}, headers=h_req)
    assert r2.status_code == 409


def test_approve_join_request(client):
    h_cap = _auth(client, "cap_team4@x.io")
    h_req = _auth(client, "req_team4@x.io")
    t = client.post("/api/v1/teams", json={
        "name": "Test Wolves", "sport_id": 1
    }, headers=h_cap).get_json()
    req = client.post(f"/api/v1/teams/{t['id']}/join-requests", json={}, headers=h_req).get_json()
    approve = client.post(
        f"/api/v1/teams/{t['id']}/join-requests/{req['id']}/approve", headers=h_cap
    )
    assert approve.status_code == 200
    detail = client.get(f"/api/v1/teams/{t['id']}", headers=h_cap).get_json()
    member_ids = [m["user_id"] for m in detail["members"]]
    me = client.get("/api/v1/auth/me", headers=h_req).get_json()
    assert me["id"] in member_ids
