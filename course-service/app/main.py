import asyncio
import os
from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="Course Service",
    description="Provides university course information",
    version="1.0.0"
)
@app.middleware("http")
async def simulate_latency(request, call_next):
    delay = float(os.getenv("SIMULATED_LATENCY_SECONDS", "0"))

    if delay > 0 and request.url.path != "/":
        await asyncio.sleep(delay)

    response = await call_next(request)
    return response
courses = {
    101: {
        "id": 101,
        "name": "Modern Distributed Systems",
        "credits": 5,
        "semester": "Winter 2026"
    },
    102: {
        "id": 102,
        "name": "Software Engineering 2",
        "credits": 5,
        "semester": "Winter 2026"
    },
    103: {
        "id": 103,
        "name": "Business Process Technology",
        "credits": 5,
        "semester": "Winter 2026"
    }
}


@app.get("/")
def home():
    return {"message": "Course Service is running"}


@app.get("/courses")
def get_courses():
    return list(courses.values())


@app.get("/courses/{course_id}")
def get_course(course_id: int):
    course = courses.get(course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    return course
