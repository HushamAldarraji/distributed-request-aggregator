import asyncio
import os
from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="Grade Service",
    description="Provides student academic results",
    version="1.0.0"
)
@app.middleware("http")
async def simulate_latency(request, call_next):
    delay = float(os.getenv("SIMULATED_LATENCY_SECONDS", "0"))

    if delay > 0 and request.url.path != "/":
        await asyncio.sleep(delay)

    response = await call_next(request)
    return response
grades = {
    1: [
        {
            "course_id": 101,
            "course_name": "Modern Distributed Systems",
            "grade": 1.7
        },
        {
            "course_id": 102,
            "course_name": "Software Engineering 2",
            "grade": 2.0
        }
    ],
    2: [
        {
            "course_id": 101,
            "course_name": "Modern Distributed Systems",
            "grade": 1.3
        }
    ]
}


@app.get("/")
def home():
    return {"message": "Grade Service is running"}


@app.get("/grades/{student_id}")
def get_grades(student_id: int):
    student_grades = grades.get(student_id)

    if student_grades is None:
        raise HTTPException(
            status_code=404,
            detail="Grades not found for this student"
        )

    return {
        "student_id": student_id,
        "grades": student_grades
    }
