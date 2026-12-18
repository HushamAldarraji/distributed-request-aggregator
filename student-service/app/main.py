
from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="Student Service",
    description="Provides student information",
    version="1.0.0"
)

# Temporary sample data
students = {
    1: {
        "id": 1,
        "name": "Husham",
        "program": "Software Technology",
        "university": "HFT Stuttgart"
    },
    2: {
        "id": 2,
        "name": "Ahmed",
        "program": "Computer Science",
        "university": "HFT Stuttgart"
    }
}


@app.get("/")
def home():
    return {"message": "Student Service is running"}


@app.get("/students")
def get_students():
    return list(students.values())


@app.get("/students/{student_id}")
def get_student(student_id: int):
    student = students.get(student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student
