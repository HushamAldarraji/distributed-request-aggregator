
import asyncio
import os
import time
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

async def fetch_all_services(client, student_id):

    student, courses, grades = await asyncio.gather(
        fetch_service(
            client,
            "Student Service",
            f"{STUDENT_SERVICE_URL}/students/{student_id}"
        ),
        fetch_service(
            client,
            "Course Service",
            f"{COURSE_SERVICE_URL}/courses"
        ),
        fetch_service(
            client,
            "Grade Service",
            f"{GRADE_SERVICE_URL}/grades/{student_id}"
        )
    )

    return {
        "student": student,
        "courses": courses,
        "grades": grades
    }


@app.get("/benchmark/sequential/{student_id}")
async def benchmark_sequential(student_id: int):

    start_time = time.perf_counter()

    timeout = httpx.Timeout(3.0)

    async with httpx.AsyncClient(timeout=timeout) as client:

        student = await fetch_service(
            client,
            "Student Service",
            f"{STUDENT_SERVICE_URL}/students/{student_id}"
        )

        courses = await fetch_service(
            client,
            "Course Service",
            f"{COURSE_SERVICE_URL}/courses"
        )

        grades = await fetch_service(
            client,
            "Grade Service",
            f"{GRADE_SERVICE_URL}/grades/{student_id}"
        )

    elapsed_time = (time.perf_counter() - start_time) * 1000

    return {
        "execution_mode": "sequential",
        "execution_time_ms": round(elapsed_time, 2),
        "dashboard": {
            "student": student,
            "courses": courses,
            "grades": grades
        }
    }


@app.get("/benchmark/concurrent/{student_id}")
async def benchmark_concurrent(student_id: int):

    start_time = time.perf_counter()

    timeout = httpx.Timeout(3.0)

    async with httpx.AsyncClient(timeout=timeout) as client:

        dashboard = await fetch_all_services(client, student_id)

    elapsed_time = (time.perf_counter() - start_time) * 1000

    return {
        "execution_mode": "concurrent",
        "execution_time_ms": round(elapsed_time, 2),
        "dashboard": dashboard
    }
