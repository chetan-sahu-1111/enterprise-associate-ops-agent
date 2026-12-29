from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.mock_apis import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_employee_profile_is_seeded():
    response = client.get("/api/hris/employee/IND1001")
    assert response.status_code == 200
    body = response.json()
    assert body["country"] == "IN"
    assert body["grade"] == "C1"


def test_leave_balance_is_seeded():
    response = client.get("/api/hris/leave-balance/IND1001")
    assert response.status_code == 200
    body = response.json()
    assert body["emp_id"] == "IND1001"
    assert {item["leave_type"] for item in body["balances"]} == {
        "annual",
        "sick",
        "personal",
    }


def test_unknown_employee_returns_404():
    response = client.get("/api/hris/leave-balance/DOESNOTEXIST")
    assert response.status_code == 404


def test_escalation_creates_ticket():
    response = client.post(
        "/api/tickets/escalate",
        json={
            "emp_id": "IND1001",
            "category": "HR",
            "priority": "high",
            "summary": "Please review this synthetic policy question",
            "transcript": "Synthetic test transcript",
        },
    )
    assert response.status_code == 201
    assert response.json()["status"] == "OPEN"


def test_leave_request_is_recorded_without_deducting_balance():
    before = client.get("/api/hris/leave-balance/IND1001").json()
    annual_before = next(
        item["available_days"]
        for item in before["balances"]
        if item["leave_type"] == "annual"
    )

    start = date.today() + timedelta(days=14)
    while start.weekday() >= 5:
        start += timedelta(days=1)
    end = start + timedelta(days=1)
    while end.weekday() >= 5:
        end += timedelta(days=1)

    response = client.post(
        "/api/hris/apply-leave",
        json={
            "emp_id": "IND1001",
            "leave_type": "annual",
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "reason": "Synthetic CI integration test",
        },
    )
    assert response.status_code == 201
    assert response.json()["status"] == "SUBMITTED"

    after = client.get("/api/hris/leave-balance/IND1001").json()
    annual_after = next(
        item["available_days"]
        for item in after["balances"]
        if item["leave_type"] == "annual"
    )
    assert annual_after == annual_before
