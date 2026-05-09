def test_register_then_login(client):
    r = client.post("/api/v1/auth/register", json={
        "email": "flow_int@x.io", "password": "StrongPass1!", "full_name": "Flow"
    })
    assert r.status_code == 201

    r2 = client.post("/api/v1/auth/login", json={
        "email": "flow_int@x.io", "password": "StrongPass1!"
    })
    assert r2.status_code == 200
    body = r2.get_json()
    assert "access_token" in body and "refresh_token" in body


def test_me_requires_auth(client):
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401


def test_me_with_token(client):
    client.post("/api/v1/auth/register", json={
        "email": "me_int@x.io", "password": "StrongPass1!", "full_name": "Me"
    })
    tokens = client.post("/api/v1/auth/login", json={
        "email": "me_int@x.io", "password": "StrongPass1!"
    }).get_json()
    r = client.get("/api/v1/auth/me", headers={
        "Authorization": f"Bearer {tokens['access_token']}"
    })
    assert r.status_code == 200
    assert r.get_json()["email"] == "me_int@x.io"


def test_wrong_password_returns_401(client):
    client.post("/api/v1/auth/register", json={
        "email": "wp_int@x.io", "password": "StrongPass1!", "full_name": "WP"
    })
    r = client.post("/api/v1/auth/login", json={
        "email": "wp_int@x.io", "password": "WRONG"
    })
    assert r.status_code == 401


def test_refresh_rotates_token(client):
    client.post("/api/v1/auth/register", json={
        "email": "rot_int@x.io", "password": "StrongPass1!", "full_name": "Rot"
    })
    tokens = client.post("/api/v1/auth/login", json={
        "email": "rot_int@x.io", "password": "StrongPass1!"
    }).get_json()

    r = client.post("/api/v1/auth/refresh", headers={
        "Authorization": f"Bearer {tokens['refresh_token']}"
    })
    assert r.status_code == 200
    new_tokens = r.get_json()
    assert new_tokens["access_token"] != tokens["access_token"]

    r2 = client.post("/api/v1/auth/refresh", headers={
        "Authorization": f"Bearer {tokens['refresh_token']}"
    })
    assert r2.status_code == 401
