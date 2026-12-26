import uuid


def register_company(client):
    unique = uuid.uuid4().hex[:8]
    response = client.post(
        "/api/v1/auth/register",
        json={
            "company_name": f"Management Test {unique}",
            "full_name": "Test Admin",
            "email": f"admin-{unique}@example.com",
            "password": "TestPassword123!",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def headers(account):
    return {"Authorization": f"Bearer {account['access_token']}"}


def create_candidate(client, account):
    unique = uuid.uuid4().hex[:8]
    response = client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Test Candidate",
            "email": f"candidate-{unique}@example.com",
            "headline": "Python Developer",
        },
        headers=headers(account),
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_job(client, account):
    response = client.post(
        "/api/v1/jobs/",
        json={
            "title": "Backend Developer",
            "description": "Python ve FastAPI deneyimli geliştirici.",
            "status": "published",
        },
        headers=headers(account),
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_dashboard_statistics(client):
    account = register_company(client)
    candidate = create_candidate(client, account)
    job = create_job(client, account)

    application = client.post(
        "/api/v1/applications/",
        json={
            "candidate_id": candidate["id"],
            "job_id": job["id"],
        },
        headers=headers(account),
    )
    assert application.status_code == 201, application.text

    response = client.get(
        "/api/v1/dashboard/stats",
        headers=headers(account),
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total_jobs"] == 1
    assert data["active_jobs"] == 1
    assert data["total_candidates"] == 1
    assert data["total_applications"] == 1
    assert data["pending_applications"] == 1
    assert data["hired_candidates"] == 0


def test_dashboard_company_isolation(client):
    first = register_company(client)
    second = register_company(client)

    create_job(client, first)
    create_candidate(client, first)

    response = client.get(
        "/api/v1/dashboard/stats",
        headers=headers(second),
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total_jobs"] == 0
    assert data["total_candidates"] == 0
    assert data["total_applications"] == 0


def test_application_reports(client):
    account = register_company(client)
    candidate = create_candidate(client, account)
    job = create_job(client, account)

    application = client.post(
        "/api/v1/applications/",
        json={
            "candidate_id": candidate["id"],
            "job_id": job["id"],
        },
        headers=headers(account),
    )
    assert application.status_code == 201

    update = client.patch(
        f"/api/v1/applications/{application.json()['id']}/status",
        json={"status": "hired", "note": "İşe alındı."},
        headers=headers(account),
    )
    assert update.status_code == 200

    response = client.get(
        "/api/v1/reports/applications",
        headers=headers(account),
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total_applications"] == 1
    assert data["hired"] == 1
    assert data["hiring_rate"] == 100


def test_job_reports(client):
    account = register_company(client)
    create_job(client, account)

    response = client.get(
        "/api/v1/reports/jobs",
        headers=headers(account),
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total_jobs"] == 1
    assert {"status": "published", "count": 1} in data["status_distribution"]


def test_admin_can_create_and_update_team_member(client):
    account = register_company(client)

    created = client.post(
        "/api/v1/team/",
        json={
            "full_name": "Recruiter User",
            "email": f"recruiter-{uuid.uuid4().hex[:8]}@example.com",
            "password": "RecruiterPass123!",
            "role": "recruiter",
        },
        headers=headers(account),
    )

    assert created.status_code == 201, created.text
    member = created.json()

    assert member["role"] == "recruiter"
    assert member["is_active"] is True
    assert "password" not in member
    assert "password_hash" not in member

    updated = client.patch(
        f"/api/v1/team/{member['id']}",
        json={"role": "hiring_manager", "is_active": False},
        headers=headers(account),
    )

    assert updated.status_code == 200, updated.text
    assert updated.json()["role"] == "hiring_manager"
    assert updated.json()["is_active"] is False


def test_team_member_cannot_create_another_member(client):
    account = register_company(client)

    created = client.post(
        "/api/v1/team/",
        json={
            "full_name": "Recruiter User",
            "email": f"recruiter-{uuid.uuid4().hex[:8]}@example.com",
            "password": "RecruiterPass123!",
            "role": "recruiter",
        },
        headers=headers(account),
    )
    assert created.status_code == 201

    member_email = created.json()["email"]

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": member_email,
            "password": "RecruiterPass123!",
        },
    )
    assert login.status_code == 200

    recruiter_headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

    response = client.post(
        "/api/v1/team/",
        json={
            "full_name": "Another Recruiter",
            "email": f"another-{uuid.uuid4().hex[:8]}@example.com",
            "password": "AnotherPass123!",
        },
        headers=recruiter_headers,
    )

    assert response.status_code == 403


def test_team_data_isolation(client):
    first = register_company(client)
    second = register_company(client)

    created = client.post(
        "/api/v1/team/",
        json={
            "full_name": "Private Team Member",
            "email": f"private-{uuid.uuid4().hex[:8]}@example.com",
            "password": "PrivatePass123!",
        },
        headers=headers(first),
    )
    assert created.status_code == 201

    listing = client.get(
        "/api/v1/team/",
        headers=headers(second),
    )

    assert listing.status_code == 200
    assert all(
        item["id"] != created.json()["id"]
        for item in listing.json()
    )


def test_team_changes_create_audit_logs(client):
    account = register_company(client)

    created = client.post(
        "/api/v1/team/",
        json={
            "full_name": "Audited Member",
            "email": f"audit-{uuid.uuid4().hex[:8]}@example.com",
            "password": "AuditPass123!",
        },
        headers=headers(account),
    )
    assert created.status_code == 201

    response = client.get(
        "/api/v1/audit-logs/",
        params={"entity_type": "team_member"},
        headers=headers(account),
    )

    assert response.status_code == 200
    logs = response.json()

    assert len(logs) == 1
    assert logs[0]["action"] == "create"
    assert logs[0]["entity_type"] == "team_member"
    assert logs[0]["entity_id"] == str(created.json()["id"])


def test_audit_logs_are_isolated_between_companies(client):
    first = register_company(client)
    second = register_company(client)

    created = client.post(
        "/api/v1/team/",
        json={
            "full_name": "First Company Member",
            "email": f"first-{uuid.uuid4().hex[:8]}@example.com",
            "password": "FirstPass123!",
        },
        headers=headers(first),
    )
    assert created.status_code == 201

    response = client.get(
        "/api/v1/audit-logs/",
        headers=headers(second),
    )

    assert response.status_code == 200
    assert response.json() == []


def test_admin_cannot_remove_own_admin_role(client):
    account = register_company(client)
    admin_id = account["user"]["id"]

    response = client.patch(
        f"/api/v1/team/{admin_id}",
        json={"role": "recruiter"},
        headers=headers(account),
    )

    assert response.status_code == 400
