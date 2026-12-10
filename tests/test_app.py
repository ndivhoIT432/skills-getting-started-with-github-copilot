import pytest
from fastapi.testclient import TestClient

from src import app


@pytest.fixture
def client():
    with TestClient(app.app) as test_client:
        yield test_client


@pytest.fixture
def activity(monkeypatch):
    test_activity = {
        "description": "A test activity",
        "schedule": "Mondays, 3:30 PM",
        "max_participants": 10,
        "participants": [],
    }
    monkeypatch.setitem(app.activities, "Test Activity", test_activity)
    return test_activity


def test_signup_appears_in_activities_list(client, activity):
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Signed up student@example.com for Test Activity"
    }

    activities_response = client.get("/activities")
    assert activities_response.status_code == 200
    assert activities_response.json()["Test Activity"]["participants"] == [
        "student@example.com"
    ]


def test_duplicate_signup_is_rejected(client, activity):
    client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "student@example.com"},
    )

    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 400
    assert activity["participants"] == ["student@example.com"]


def test_signup_for_unknown_activity_returns_not_found(client):
    response = client.post(
        "/activities/Unknown%20Activity/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant_from_activities_list(client, activity):
    activity["participants"].append("student@example.com")

    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered student@example.com from Test Activity"
    }

    activities_response = client.get("/activities")
    assert activities_response.json()["Test Activity"]["participants"] == []


def test_unregister_for_missing_participant_returns_not_found(client, activity):
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": "missing@example.com"},
    )

    assert response.status_code == 404
    assert activity["participants"] == []
