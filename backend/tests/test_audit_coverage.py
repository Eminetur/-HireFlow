import uuid
from datetime import datetime, timedelta, timezone

from tests.test_management_features import (
    register_company,
    headers,
    create_candidate,
    create_job,
)


def get_logs(client, account, entity_type=None):
    params = {}
    if entity_type:
        params["entity_type"] = entity_type

    response = client.get(
        "/api/v1/audit-logs/",
        params=params,
        headers=headers(account),
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_job_audit_create_update_delete(client):
    account = register_company(client)

    created = client.post(
        "/api/v1/jobs/",
        json={
            "title": "Audit Backend Developer",
            "description": "Audit test için oluşturulmuş iş ilanı.",
            "status": "published",
        },
        headers=headers(account),
    )
    assert created.status_code == 201, created.text
    job_id = created.json()["id"]

    updated = client.patch(
        f"/api/v1/jobs/{job_id}",
        json={"title": "Updated Backend Developer"},
        headers=headers(account),
    )
    assert updated.status_code == 200, updated.text

    deleted = client.delete(
        f"/api/v1/jobs/{job_id}",
        headers=headers(account),
    )
    assert deleted.status_code == 204

    logs = get_logs(client, account, "job")
    assert {log["action"] for log in logs} == {"create", "update", "delete"}
    assert all(log["entity_id"] == str(job_id) for log in logs)


def test_candidate_audit_create_update_delete_and_resume(client):
    account = register_company(client)
    candidate = create_candidate(client, account)
    candidate_id = candidate["id"]

    updated = client.patch(
        f"/api/v1/candidates/{candidate_id}",
        json={"headline": "Senior Python Developer"},
        headers=headers(account),
    )
    assert updated.status_code == 200, updated.text

    resume = client.post(
        f"/api/v1/candidates/{candidate_id}/resume",
        files={"file": ("resume.pdf", b"%PDF-1.7 audit test", "application/pdf")},
        headers=headers(account),
    )
    assert resume.status_code == 200, resume.text

    deleted = client.delete(
        f"/api/v1/candidates/{candidate_id}",
        headers=headers(account),
    )
    assert deleted.status_code == 204

    logs = get_logs(client, account, "candidate")
    actions = {log["action"] for log in logs}

    assert {"create", "update", "upload_resume", "delete"} <= actions
    assert all(log["entity_id"] == str(candidate_id) for log in logs)


def test_application_interview_and_evaluation_audit(client):
    account = register_company(client)
    candidate = create_candidate(client, account)
    job = create_job(client, account)

    application_response = client.post(
        "/api/v1/applications/",
        json={
            "candidate_id": candidate["id"],
            "job_id": job["id"],
        },
        headers=headers(account),
    )
    assert application_response.status_code == 201, application_response.text
    application_id = application_response.json()["id"]

    status_response = client.patch(
        f"/api/v1/applications/{application_id}/status",
        json={"status": "screening", "note": "İlk inceleme tamamlandı."},
        headers=headers(account),
    )
    assert status_response.status_code == 200, status_response.text

    interview_response = client.post(
        "/api/v1/interviews/",
        json={
            "application_id": application_id,
            "scheduled_at": (
                datetime.now(timezone.utc) + timedelta(days=1)
            ).isoformat(),
            "duration_minutes": 60,
            "interview_type": "technical",
            "location": "Online",
        },
        headers=headers(account),
    )
    assert interview_response.status_code == 201, interview_response.text
    interview_id = interview_response.json()["id"]

    interview_update = client.patch(
        f"/api/v1/interviews/{interview_id}",
        json={"status": "completed", "feedback": "Başarılı görüşme."},
        headers=headers(account),
    )
    assert interview_update.status_code == 200, interview_update.text

    interview_delete = client.delete(
        f"/api/v1/interviews/{interview_id}",
        headers=headers(account),
    )
    assert interview_delete.status_code == 204

    evaluation_response = client.post(
        "/api/v1/evaluations/",
        json={
            "application_id": application_id,
            "technical_score": 90,
            "communication_score": 85,
            "experience_score": 80,
            "culture_score": 95,
            "comments": "Güçlü aday.",
        },
        headers=headers(account),
    )
    assert evaluation_response.status_code == 201, evaluation_response.text

    application_logs = get_logs(client, account, "application")
    assert {log["action"] for log in application_logs} == {
        "create",
        "status_change",
    }

    interview_logs = get_logs(client, account, "interview")
    assert {log["action"] for log in interview_logs} == {
        "create",
        "update",
        "delete",
    }
    assert all(
        log["entity_id"] == str(interview_id)
        for log in interview_logs
    )

    evaluation_logs = get_logs(client, account, "evaluation")
    assert len(evaluation_logs) == 1
    assert evaluation_logs[0]["action"] == "create"
    assert evaluation_logs[0]["entity_id"] == str(
        evaluation_response.json()["id"]
    )


def test_recruitment_audit_logs_are_company_isolated(client):
    first = register_company(client)
    second = register_company(client)

    create_candidate(client, first)
    create_job(client, first)

    first_logs = get_logs(client, first)
    second_logs = get_logs(client, second)

    assert len(first_logs) >= 2
    assert second_logs == []

def test_recruiter_cannot_access_audit_logs(client):
    admin = register_company(client)

    created = client.post(
        "/api/v1/team/",
        json={
            "full_name": "Recruiter Test",
            "email": f"recruiter-{uuid.uuid4().hex[:8]}@example.com",
            "password": "RecruiterTest123!",
            "role": "recruiter",
        },
        headers=headers(admin),
    )

    assert created.status_code == 201, created.text

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": created.json()["email"],
            "password": "RecruiterTest123!",
        },
    )

    assert login.status_code == 200, login.text

    recruiter_headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

    response = client.get(
        "/api/v1/audit-logs/",
        headers=recruiter_headers,
    )

    assert response.status_code == 403