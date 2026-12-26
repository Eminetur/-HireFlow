from app.core.security import hash_password, verify_password, create_access_token, decode_access_token

def test_password_hashing():
    password = "HireFlow-Test-Password-123!"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong-password", hashed)

def test_jwt_token():
    token = create_access_token("42")
    payload = decode_access_token(token)
    assert payload["sub"] == "42"
