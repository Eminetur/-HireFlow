from datetime import datetime, timedelta, timezone

from tests.test_management_features import (
    register_company,
    headers,
    create_candidate,
    create_job,
)


def create_recruiter(client, admin):
    response = client.post(
        "/api/v1/team/",
        json={
            "full_name": "Notification Recruiter",
            "email": "notification-recruiter@example.com",
            "password": "RecruiterTest123!",
            "role": "recruiter",
        },
        headers=headers(admin),
    )

    assert response.status_code == 201, response.text

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": response.json()["email"],
            "password": "RecruiterTest123!",
        },
    )

    assert login.status_code == 200, login.text

    return {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }


def get_notifications(client, auth_headers):
    response = client.get(
        "/api/v1/notifications/",
        headers=auth_headers,
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_automatic_recruitment_notifications(client):
    admin = register_company(client)
    admin_headers = headers(admin)
    recruiter_headers = create_recruiter(client, admin)

    candidate = create_candidate(client, admin)
    job = create_job(client, admin)

    application = client.post(
        "/api/v1/applications/",
        json={
            "candidate_id": candidate["id"],
            "job_id": job["id"],
        },
        headers=admin_headers,
    )

    assert application.status_code == 201, application.text
    application_id = application.json()["id"]

    notifications = get_notifications(client, recruiter_headers)
    assert len(notifications) == 1
    assert notifications[0]["notification_type"] == "application"

    admin_notifications = get_notifications(client, admin_headers)
    assert admin_notifications == []

    status_response = client.patch(
        f"/api/v1/applications/{application_id}/status",
        json={
            "status": "screening",
            "note": "İlk inceleme",
        },
        headers=admin_headers,
    )

    assert status_response.status_code == 200, status_response.text

    notifications = get_notifications(client, recruiter_headers)
    assert len(notifications) == 2
    assert any(
        item["notification_type"] == "application_status"
        for item in notifications
    )

    interview = client.post(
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
        headers=admin_headers,
    )

    assert interview.status_code == 201, interview.text
    interview_id = interview.json()["id"]

    notifications = get_notifications(client, recruiter_headers)
    assert len(notifications) == 3
    assert any(
        item["notification_type"] == "interview"
        for item in notifications
    )

    updated_interview = client.patch(
        f"/api/v1/interviews/{interview_id}",
        json={"status": "completed"},
        headers=admin_headers,
    )

    assert updated_interview.status_code == 200, updated_interview.text

    notifications = get_notifications(client, recruiter_headers)
    assert len(notifications) == 4
    assert any(
        item["notification_type"] == "interview_update"
        for item in notifications
    )

    unread = client.get(
        "/api/v1/notifications/unread-count",
        headers=recruiter_headers,
    )

    assert unread.status_code == 200
    assert unread.json()["count"] == 4

    notification_id = notifications[0]["id"]

    marked = client.patch(
        f"/api/v1/notifications/{notification_id}/read",
        headers=recruiter_headers,
    )

    assert marked.status_code == 200, marked.text
    assert marked.json()["is_read"] is True

    unread = client.get(
        "/api/v1/notifications/unread-count",
        headers=recruiter_headers,
    )
    assert unread.json()["count"] == 3

    read_all = client.patch(
        "/api/v1/notifications/read-all",
        headers=recruiter_headers,
    )

    assert read_all.status_code == 200
    assert read_all.json()["updated"] == 3

    unread = client.get(
        "/api/v1/notifications/unread-count",
        headers=recruiter_headers,
    )
    assert unread.json()["count"] == 0

    deleted = client.delete(
        f"/api/v1/notifications/{notification_id}",
        headers=recruiter_headers,
    )
    assert deleted.status_code == 204


def test_notifications_are_isolated_between_users_and_companies(client):
    first_admin = register_company(client)
    second_admin = register_company(client)

    first_headers = headers(first_admin)
    second_headers = headers(second_admin)

    candidate = create_candidate(client, first_admin)
    job = create_job(client, first_admin)

    response = client.post(
        "/api/v1/applications/",
        json={
            "candidate_id": candidate["id"],
            "job_id": job["id"],
        },
        headers=first_headers,
    )

    assert response.status_code == 201, response.text

    first_notifications = get_notifications(client, first_headers)
    second_notifications = get_notifications(client, second_headers)

    assert first_notifications == []
    assert second_notifications == []

def test_notification_access_is_scoped_to_user_and_company(client):
    first_admin = register_company(client)
    first_admin_headers = headers(first_admin)
    recruiter_headers = create_recruiter(client, first_admin)

    second_admin = register_company(client)
    second_admin_headers = headers(second_admin)

    candidate = create_candidate(client, first_admin)
    job = create_job(client, first_admin)

    application = client.post(
        "/api/v1/applications/",
        json={
            "candidate_id": candidate["id"],
            "job_id": job["id"],
        },
        headers=first_admin_headers,
    )

    assert application.status_code == 201, application.text

    recruiter_notifications = get_notifications(
        client,
        recruiter_headers,
    )

    assert len(recruiter_notifications) == 1

    notification_id = recruiter_notifications[0]["id"]

    other_company_notifications = get_notifications(
        client,
        second_admin_headers,
    )

    assert other_company_notifications == []

    unauthorized_read = client.patch(
        f"/api/v1/notifications/{notification_id}/read",
        headers=second_admin_headers,
    )

    assert unauthorized_read.status_code == 404

    unauthorized_delete = client.delete(
        f"/api/v1/notifications/{notification_id}",
        headers=second_admin_headers,
    )

    assert unauthorized_delete.status_code == 404

    own_notification = client.patch(
        f"/api/v1/notifications/{notification_id}/read",
        headers=recruiter_headers,
    )

    assert own_notification.status_code == 200
    assert own_notification.json()["is_read"] is True