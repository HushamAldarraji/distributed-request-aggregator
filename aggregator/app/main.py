
import asyncio
import os

import httpx
from fastapi import FastAPI

app = FastAPI(
    title="Distributed Request Aggregator",
    description="Aggregates data from independent microservices",
    version="1.0.0"
)

# Service URLs
STUDENT_SERVICE_URL = os.getenv(
    "STUDENT_SERVICE_URL",
    "http://127.0.0.1:8001"
)

COURSE_SERVICE_URL = os.getenv(
    "COURSE_SERVICE_URL",
    "http://127.0.0.1:8002"
)

GRADE_SERVICE_URL = os.getenv(
    "GRADE_SERVICE_URL",
    "http://127.0.0.1:8003"
)


async def fetch_service(client, service_name, url):

    try:
        response = await client.get(url)
        response.raise_for_status()

        return {
            "status": "success",
            "data": response.json()
        }

    except httpx.HTTPStatusError as error:
        return {
            "status": "error",
            "data": None,
            "message": f"HTTP {error.response.status_code}"
        }

    except httpx.RequestError:
        return {
            "status": "error",
            "data": None,
            "message": f"{service_name} is unavailable"
        }


@app.get("/")
def home():
    return {
        "message": "Distributed Request Aggregator is running"
    }


@app.get("/dashboard/{student_id}")
async def get_dashboard(student_id: int):

    timeout = httpx.Timeout(3.0)

    async with httpx.AsyncClient(timeout=timeout) as client:

        student_task = fetch_service(
            client,
            "Student Service",
            f"{STUDENT_SERVICE_URL}/students/{student_id}"
        )

        course_task = fetch_service(
            client,
            "Course Service",
            f"{COURSE_SERVICE_URL}/courses"
        )

        grade_task = fetch_service(
            client,
            "Grade Service",
            f"{GRADE_SERVICE_URL}/grades/{student_id}"
        )

        student, courses, grades = await asyncio.gather(
            student_task,
            course_task,
            grade_task
        )

    return {
        "student_id": student_id,
        "dashboard": {
            "student": student,
            "courses": courses,
            "grades": grades
        }
    }
