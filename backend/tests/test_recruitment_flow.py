import uuid


def register_company(client):
    unique = uuid.uuid4().hex[:8]
    response = client.post(
        "/api/v1/auth/register",
        json={
            "company_name": f"HireFlow Test {unique}",
            "full_name": "Test Recruiter",
            "email": f"recruiter-{unique}@example.com",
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
            "full_name": "Mehmet Demir",
            "email": f"mehmet-{unique}@example.com",
            "phone": "+905551112233",
            "location": "İstanbul",
            "headline": "Python Backend Developer",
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
            "description": "Python ve FastAPI deneyimli backend geliştirici aranıyor.",
            "employment_type": "full_time",
            "experience_level": "mid",
            "status": "published",
            "location": "İstanbul",
            "salary_min": 40000,
            "salary_max": 70000,
        },
        headers=headers(account),
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_application(client, account):
    candidate = create_candidate(client, account)
    job = create_job(client, account)

    response = client.post(
        "/api/v1/applications/",
        json={
            "candidate_id": candidate["id"],
            "job_id": job["id"],
            "source": "LinkedIn",
            "cover_letter": "Backend geliştirme alanında deneyimliyim.",
        },
        headers=headers(account),
    )

    assert response.status_code == 201, response.text
    return response.json(), candidate, job


def test_create_and_list_job(client):
    account = register_company(client)
    job = create_job(client, account)

    assert job["title"] == "Backend Developer"
    assert job["status"] == "published"

    response = client.get(
        "/api/v1/jobs/",
        headers=headers(account),
    )

    assert response.status_code == 200
    assert any(item["id"] == job["id"] for item in response.json())


def test_application_creation_and_status_history(client):
    account = register_company(client)
    application, _, _ = create_application(client, account)

    assert application["status"] == "new"

    update = client.patch(
        f"/api/v1/applications/{application['id']}/status",
        json={
            "status": "screening",
            "note": "Özgeçmiş ilk değerlendirmeden geçti.",
        },
        headers=headers(account),
    )

    assert update.status_code == 200, update.text
    assert update.json()["status"] == "screening"

    history = client.get(
        f"/api/v1/applications/{application['id']}/history",
        headers=headers(account),
    )

    assert history.status_code == 200
    records = history.json()

    assert len(records) == 2
    assert records[0]["new_status"] == "new"
    assert records[1]["old_status"] == "new"
    assert records[1]["new_status"] == "screening"


def test_duplicate_application_rejected(client):
    account = register_company(client)
    application, candidate, job = create_application(client, account)

    response = client.post(
        "/api/v1/applications/",
        json={
            "candidate_id": candidate["id"],
            "job_id": job["id"],
        },
        headers=headers(account),
    )

    assert response.status_code == 409


def test_application_requires_published_job(client):
    account = register_company(client)
    candidate = create_candidate(client, account)

    job_response = client.post(
        "/api/v1/jobs/",
        json={
            "title": "Draft Position",
            "description": "Henüz yayınlanmamış test ilanı.",
            "status": "draft",
        },
        headers=headers(account),
    )

    assert job_response.status_code == 201, job_response.text

    response = client.post(
        "/api/v1/applications/",
        json={
            "candidate_id": candidate["id"],
            "job_id": job_response.json()["id"],
        },
        headers=headers(account),
    )

    assert response.status_code == 400


def test_interview_creation_and_update(client):
    account = register_company(client)
    application, _, _ = create_application(client, account)

    response = client.post(
        "/api/v1/interviews/",
        json={
            "application_id": application["id"],
            "scheduled_at": "2027-01-15T10:00:00+03:00",
            "duration_minutes": 60,
            "interview_type": "technical",
            "location": "Online",
            "meeting_url": "https://example.com/meeting",
        },
        headers=headers(account),
    )

    assert response.status_code == 201, response.text
    interview = response.json()

    assert interview["status"] == "scheduled"
    assert interview["application_id"] == application["id"]

    update = client.patch(
        f"/api/v1/interviews/{interview['id']}",
        json={
            "status": "completed",
            "feedback": "Teknik görüşme tamamlandı.",
        },
        headers=headers(account),
    )

    assert update.status_code == 200, update.text
    assert update.json()["status"] == "completed"
    assert update.json()["feedback"] == "Teknik görüşme tamamlandı."


def test_evaluation_creation_and_average_score(client):
    account = register_company(client)
    application, _, _ = create_application(client, account)

    response = client.post(
        "/api/v1/evaluations/",
        json={
            "application_id": application["id"],
            "technical_score": 90,
            "communication_score": 80,
            "experience_score": 85,
            "culture_score": 95,
            "comments": "Güçlü teknik profil.",
        },
        headers=headers(account),
    )

    assert response.status_code == 201, response.text
    evaluation = response.json()

    assert evaluation["overall_score"] == 88

    listing = client.get(
        "/api/v1/evaluations/",
        params={"application_id": application["id"]},
        headers=headers(account),
    )

    assert listing.status_code == 200
    assert len(listing.json()) == 1


def test_application_isolation_between_companies(client):
    first = register_company(client)
    second = register_company(client)

    application, _, _ = create_application(client, first)

    response = client.get(
        f"/api/v1/applications/{application['id']}",
        headers=headers(second),
    )

    assert response.status_code == 404

    history = client.get(
        f"/api/v1/applications/{application['id']}/history",
        headers=headers(second),
    )

    assert history.status_code == 404
