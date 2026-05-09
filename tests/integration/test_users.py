def _auth(client, email="user_test@x.io"):
    client.post("/api/v1/auth/register", json={
        "email": email, "password": "StrongPass1!", "full_name": "User"
    })
    t = client.post("/api/v1/auth/login", json={
        "email": email, "password": "StrongPass1!"
    }).get_json()
    return {"Authorization": f"Bearer {t['access_token']}"}


def test_list_users_paginated(client):
    h = _auth(client)
    r = client.get("/api/v1/users?page=1&per_page=10", headers=h)
    assert r.status_code == 200
    body = r.get_json()
    assert {"items", "page", "per_page", "total", "pages"} <= set(body)


def test_update_own_profile(client):
    h = _auth(client, "own_test@x.io")
    me = client.get("/api/v1/auth/me", headers=h).get_json()
    r = client.patch(f"/api/v1/users/{me['id']}", json={"full_name": "Renamed"}, headers=h)
    assert r.status_code == 200
    assert r.get_json()["full_name"] == "Renamed"


def test_cannot_update_other_user(client):
    h_a = _auth(client, "ua_test@x.io")
    h_b = _auth(client, "ub_test@x.io")
    me_b = client.get("/api/v1/auth/me", headers=h_b).get_json()
    r = client.patch(f"/api/v1/users/{me_b['id']}", json={"full_name": "Hax"}, headers=h_a)
    assert r.status_code == 403


def test_get_user_not_found(client):
    h = _auth(client, "guf_test@x.io")
    r = client.get("/api/v1/users/00000000-0000-0000-0000-000000000000", headers=h)
    assert r.status_code == 404
