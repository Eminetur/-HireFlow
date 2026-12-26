import uuid


def register_company(client, company_name=None):
    unique = uuid.uuid4().hex[:8]

    payload = {
        "company_name": company_name or f"Test Company {unique}",
        "full_name": "Test Admin",
        "email": f"admin-{unique}@example.com",
        "password": "TestPassword123!",
    }

    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201, response.text

    data = response.json()
    token = data["access_token"]

    return {
        "token": token,
        "user": data["user"],
        "email": payload["email"],
        "password": payload["password"],
    }


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def create_candidate(client, token, email=None):
    unique = uuid.uuid4().hex[:8]

    payload = {
        "full_name": "Ayşe Yılmaz",
        "email": email or f"candidate-{unique}@example.com",
        "phone": "+905551112233",
        "location": "İstanbul",
        "headline": "Backend Developer",
    }

    response = client.post(
        "/api/v1/candidates/",
        json=payload,
        headers=auth_headers(token),
    )

    return response, payload


def test_register_login_and_current_user(client):
    account = register_company(client)

    response = client.get(
        "/api/v1/auth/me",
        headers=auth_headers(account["token"]),
    )

    assert response.status_code == 200
    assert response.json()["email"] == account["email"]
    assert response.json()["role"] == "admin"

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": account["email"],
            "password": account["password"],
        },
    )

    assert login.status_code == 200
    assert login.json()["access_token"]


def test_duplicate_registration_rejected(client):
    account = register_company(client)

    response = client.post(
        "/api/v1/auth/register",
        json={
            "company_name": "Another Company",
            "full_name": "Another Admin",
            "email": account["email"],
            "password": "AnotherPassword123!",
        },
    )

    assert response.status_code == 409


def test_invalid_login_rejected(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "missing@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_protected_endpoint_requires_authentication(client):
    response = client.get("/api/v1/candidates/")
    assert response.status_code == 401


def test_candidate_create_list_and_update(client):
    account = register_company(client)

    response, payload = create_candidate(client, account["token"])

    assert response.status_code == 201, response.text
    candidate = response.json()
    candidate_id = candidate["id"]

    assert candidate["full_name"] == payload["full_name"]
    assert candidate["company_id"] == account["user"]["company_id"]

    listing = client.get(
        "/api/v1/candidates/",
        headers=auth_headers(account["token"]),
    )

    assert listing.status_code == 200
    assert any(item["id"] == candidate_id for item in listing.json())

    update = client.patch(
        f"/api/v1/candidates/{candidate_id}",
        json={"headline": "Senior Python Developer"},
        headers=auth_headers(account["token"]),
    )

    assert update.status_code == 200
    assert update.json()["headline"] == "Senior Python Developer"


def test_duplicate_candidate_email_rejected(client):
    account = register_company(client)
    email = f"duplicate-{uuid.uuid4().hex[:8]}@example.com"

    first, _ = create_candidate(client, account["token"], email)
    second, _ = create_candidate(client, account["token"], email)

    assert first.status_code == 201
    assert second.status_code == 409


def test_company_data_isolation(client):
    first_company = register_company(client)
    second_company = register_company(client)

    created, _ = create_candidate(client, first_company["token"])
    assert created.status_code == 201

    candidate_id = created.json()["id"]

    listing = client.get(
        "/api/v1/candidates/",
        headers=auth_headers(second_company["token"]),
    )

    assert listing.status_code == 200
    assert all(item["id"] != candidate_id for item in listing.json())

    detail = client.get(
        f"/api/v1/candidates/{candidate_id}",
        headers=auth_headers(second_company["token"]),
    )

    assert detail.status_code == 404
