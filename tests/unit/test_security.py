from app.core.security import hash_password, verify_password


def test_hash_then_verify():
    h = hash_password("hunter22-strong-password")
    assert verify_password("hunter22-strong-password", h)
    assert not verify_password("wrong", h)


def test_hash_is_argon2id():
    h = hash_password("any-password-1234")
    assert h.startswith("$argon2id$")
