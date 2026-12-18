import httpx
import pytest
import respx
from fastapi.testclient import TestClient
from httpx import Response

from aggregator.app.main import app


client = TestClient(app)


@respx.mock
def test_dashboard_success():
    respx.get(
        "http://127.0.0.1:8001/students/1"
    ).mock(
        return_value=Response(
            200,
            json={
                "id": 1,
                "name": "Husham",
                "program": "Software Technology",
                "university": "HFT Stuttgart"
            }
        )
    )

    respx.get(
        "http://127.0.0.1:8002/courses"
    ).mock(
        return_value=Response(
            200,
            json=[
                {"id": 101, "name": "Modern Distributed Systems"}
            ]
        )
    )

    respx.get(
        "http://127.0.0.1:8003/grades/1"
    ).mock(
        return_value=Response(
            200,
            json={
                "student_id": 1,
                "grades": [
                    {"course_id": 101, "grade": 1.7}
                ]
            }
        )
    )

    response = client.get("/dashboard/1")

    assert response.status_code == 200

    dashboard = response.json()["dashboard"]

    assert dashboard["student"]["status"] == "success"
    assert dashboard["courses"]["status"] == "success"
    assert dashboard["grades"]["status"] == "success"


@respx.mock
def test_dashboard_partial_failure():
    respx.get(
        "http://127.0.0.1:8001/students/1"
    ).mock(
        return_value=Response(200, json={"id": 1, "name": "Husham"})
    )

    respx.get(
        "http://127.0.0.1:8002/courses"
    ).mock(
        return_value=Response(200, json=[])
    )

    respx.get(
        "http://127.0.0.1:8003/grades/1"
    ).mock(
        side_effect=httpx.ConnectError("Service unavailable")
    )

    response = client.get("/dashboard/1")

    assert response.status_code == 200

    dashboard = response.json()["dashboard"]

    assert dashboard["student"]["status"] == "success"
    assert dashboard["courses"]["status"] == "success"
    assert dashboard["grades"]["status"] == "error"

@respx.mock
def test_dashboard_not_found():
    respx.get(
        "http://127.0.0.1:8001/students/999"
    ).mock(
        return_value=Response(404, json={"detail": "Student not found"})
    )

    respx.get(
        "http://127.0.0.1:8002/courses"
    ).mock(
        return_value=Response(200, json=[])
    )

    respx.get(
        "http://127.0.0.1:8003/grades/999"
    ).mock(
        return_value=Response(404, json={"detail": "Grades not found"})
    )

    response = client.get("/dashboard/999")

    assert response.status_code == 200

    dashboard = response.json()["dashboard"]

    assert dashboard["student"]["status"] == "error"
    assert dashboard["student"]["message"] == "HTTP 404"
    assert dashboard["courses"]["status"] == "success"
    assert dashboard["grades"]["status"] == "error"
    assert dashboard["grades"]["message"] == "HTTP 404"

@respx.mock
def test_benchmark_sequential():
    student_route = respx.get(
        "http://127.0.0.1:8001/students/1"
    ).mock(
        return_value=Response(200, json={"id": 1, "name": "Husham"})
    )

    course_route = respx.get(
        "http://127.0.0.1:8002/courses"
    ).mock(
        return_value=Response(200, json=[])
    )

    grade_route = respx.get(
        "http://127.0.0.1:8003/grades/1"
    ).mock(
        return_value=Response(
            200,
            json={"student_id": 1, "grades": []}
        )
    )

    response = client.get("/benchmark/sequential/1")

    assert response.status_code == 200

    result = response.json()

    assert result["execution_mode"] == "sequential"
    assert isinstance(result["execution_time_ms"], (int, float))
    assert result["execution_time_ms"] >= 0

    assert result["dashboard"]["student"]["status"] == "success"
    assert result["dashboard"]["courses"]["status"] == "success"
    assert result["dashboard"]["grades"]["status"] == "success"

    assert student_route.called
    assert course_route.called
    assert grade_route.called


@respx.mock
def test_benchmark_concurrent():
    student_route = respx.get(
        "http://127.0.0.1:8001/students/1"
    ).mock(
        return_value=Response(200, json={"id": 1, "name": "Husham"})
    )

    course_route = respx.get(
        "http://127.0.0.1:8002/courses"
    ).mock(
        return_value=Response(200, json=[])
    )

    grade_route = respx.get(
        "http://127.0.0.1:8003/grades/1"
    ).mock(
        return_value=Response(
            200,
            json={"student_id": 1, "grades": []}
        )
    )

    response = client.get("/benchmark/concurrent/1")

    assert response.status_code == 200

    result = response.json()

    assert result["execution_mode"] == "concurrent"
    assert isinstance(result["execution_time_ms"], (int, float))
    assert result["execution_time_ms"] >= 0

    assert result["dashboard"]["student"]["status"] == "success"
    assert result["dashboard"]["courses"]["status"] == "success"
    assert result["dashboard"]["grades"]["status"] == "success"

    assert student_route.called
    assert course_route.called
    assert grade_route.called

@respx.mock
def test_dashboard_service_timeout():
    respx.get(
        "http://127.0.0.1:8001/students/1"
    ).mock(
        side_effect=httpx.TimeoutException(
            "Request timed out"
        )
    )

    respx.get(
        "http://127.0.0.1:8002/courses"
    ).mock(
        return_value=Response(200, json=[])
    )

    respx.get(
        "http://127.0.0.1:8003/grades/1"
    ).mock(
        return_value=Response(
            200,
            json={"student_id": 1, "grades": []}
        )
    )

    response = client.get("/dashboard/1")

    assert response.status_code == 200

    dashboard = response.json()["dashboard"]

    assert dashboard["student"]["status"] == "error"
    assert dashboard["student"]["message"] == "Student Service is unavailable"

    assert dashboard["courses"]["status"] == "success"
    assert dashboard["grades"]["status"] == "success"
