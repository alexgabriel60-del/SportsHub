def test_cannot_review_user_without_shared_match(client, two_users):
    h_a, _a_id, _h_b, b_id = two_users
    r = client.post("/api/v1/reviews/users", json={
        "target_user_id": b_id,
        "match_id": "00000000-0000-0000-0000-000000000000",
        "rating": 5,
        "comment": "great",
    }, headers=h_a)
    assert r.status_code == 403


def test_can_review_user_after_completed_match(client, completed_match_for_two):
    h_a, b_id, match_id = completed_match_for_two
    r = client.post("/api/v1/reviews/users", json={
        "target_user_id": b_id,
        "match_id": match_id,
        "rating": 5,
        "comment": "great",
    }, headers=h_a)
    assert r.status_code == 201


def test_cannot_review_self(client, completed_match_for_two):
    h_a, _b_id, match_id = completed_match_for_two
    me = client.get("/api/v1/auth/me", headers=h_a).get_json()
    r = client.post("/api/v1/reviews/users", json={
        "target_user_id": me["id"],
        "match_id": match_id,
        "rating": 3,
    }, headers=h_a)
    assert r.status_code == 422


def test_cannot_review_twice(client, completed_match_for_two):
    h_a, b_id, match_id = completed_match_for_two
    body = {"target_user_id": b_id, "match_id": match_id, "rating": 4}
    client.post("/api/v1/reviews/users", json=body, headers=h_a)
    r2 = client.post("/api/v1/reviews/users", json=body, headers=h_a)
    assert r2.status_code == 409
