
# Distributed Request Aggregator

A Python-based distributed microservices system demonstrating the Fan-out/Fan-in aggregation pattern and partial failure handling.

## 1. Architecture

The system consists of four independent services:

- **Aggregator Service:** Receives client requests and coordinates calls to the other services.
- **Student Service:** Provides student information.
- **Course Service:** Provides the course catalog.
- **Grade Service:** Provides academic grades.

### Architecture Diagram

```mermaid
flowchart TD
    Client["Client / Browser"]
    Aggregator["Aggregator Service<br/>FastAPI · Port 8000"]

    Student["Student Service<br/>Port 8001"]
    Course["Course Service<br/>Port 8002"]
    Grade["Grade Service<br/>Port 8003"]

    Client -->|"GET /dashboard/1"| Aggregator

    Aggregator -->|"Request 1"| Student
    Aggregator -->|"Request 2"| Course
    Aggregator -->|"Request 3"| Grade

    Student -->|"Student data"| Aggregator
    Course -->|"Course data"| Aggregator
    Grade -->|"Grade data"| Aggregator

    Aggregator -->|"Combined JSON response"| Client
```

### Aggregation Workflow

1. The client sends a request to the Aggregator.
2. The Aggregator initiates requests to all three services concurrently using `asyncio.gather`.
3. Each service processes its request independently.
4. The Aggregator collects the responses.
5. The results are combined into a single JSON response.
6. If a service fails, the Aggregator reports that service's error while preserving successful responses.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| FastAPI | REST API development |
| HTTPX | Asynchronous HTTP communication |
| asyncio | Concurrent service requests |
| Docker | Containerization |
| Docker Compose | Multi-container orchestration |
| Pytest | Automated testing |
| Respx | Mocking HTTP requests in tests |

## 3. Project Structure

```text
distributed-request-aggregator/
├── aggregator/
│   ├── __init__.py
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── student-service/
│   ├── app/
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── course-service/
│   ├── app/
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── grade-service/
│   ├── app/
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── tests/
│   └── test_aggregator.py
├── compose.yaml
├── pytest.ini
├── requirements-dev.txt
└── README.md
```

## 4. Requirements

- Docker Desktop installed and running.
- Git (optional, for cloning the repository).

## 5. Installation and Execution

### Clone the repository

```bash
git clone https://github.com/HushamAldarraji/distributed-request-aggregator.git

cd distributed-request-aggregator
```

### Build and start all services

```bash
docker compose up --build
```

Docker Compose builds and starts all four containers.

### Verify running containers

Open another terminal and execute:

```bash
docker compose ps
```

All four services should be running.

### Service Health Checks

Each container has a health check configured in Docker Compose.

The health checks periodically send HTTP requests to the root endpoint of each service to verify that it is responding.

The Aggregator uses Docker Compose dependency conditions (`service_healthy`) to wait until the Student, Course, and Grade Services are healthy before starting.

To inspect the health status of all containers:

```bash
docker compose ps
```

Expected status:

- Student Service: Up (healthy)
- Course Service: Up (healthy)
- Grade Service: Up (healthy)
- Aggregator: Up (healthy)


### Access the API

- Aggregator API: http://localhost:8000
- Interactive API documentation: http://localhost:8000/docs
- Student Service: http://localhost:8001
- Course Service: http://localhost:8002
- Grade Service: http://localhost:8003

### Example dashboard request

```http
GET http://localhost:8000/dashboard/1
```

The response contains student information, available courses, and academic grades.

## 6. API Endpoints

| Service | Endpoint | Description |
|---|---|---|
| Aggregator | GET /dashboard/{student_id} | Combined dashboard |
| Student | GET /students/{student_id} | Student information |
| Course | GET /courses | List available courses |
| Course | GET /courses/{course_id} | Course details |
| Grade | GET /grades/{student_id} | Student grades |

## 7. Running Automated Tests

Create and activate a Python virtual environment, then install the development dependencies:

```bash
python -m venv .venv

source .venv/bin/activate

pip install -r requirements-dev.txt
```

Run the test suite:

```bash
pytest -v
```

The tests cover:

- Successful aggregation.
- Partial failure handling.
- HTTP 404 responses.

## 8. Stopping the System

To stop and remove the containers and network:

```bash
docker compose down
```

## 9. Failure Handling and Recovery

The Aggregator implements partial failure handling to prevent one unavailable microservice from causing the entire dashboard request to fail.

Each service request is handled independently. The Aggregator uses a timeout and catches HTTP errors and connection errors.

### Experiment 1: Normal Operation

With all services running, send:

```http
GET http://localhost:8000/dashboard/1
```

**Expected result:**

All three services return successful responses:

- Student Service: success
- Course Service: success
- Grade Service: success

The Aggregator combines all three responses into one JSON dashboard.

### Experiment 2: Service Unavailability

Stop the Grade Service:

```bash
docker compose stop grade-service
```

Send the dashboard request again:

```http
GET http://localhost:8000/dashboard/1
```

**Observed result:**

- Student Service: success
- Course Service: success
- Grade Service: error

The Aggregator still returns a dashboard containing the available student and course information.

The failed Grade Service is represented by an error status instead of causing the entire request to fail.

### Experiment 3: Service Recovery

Restart the Grade Service:

```bash
docker compose start grade-service
```

Verify its status:

```bash
docker compose ps
```

Send the dashboard request again.

**Observed result:**

All three services return successful responses, demonstrating recovery after service unavailability.

### Experiment 4: HTTP 404 Handling

Request a dashboard for a non-existing student:

```http
GET http://localhost:8000/dashboard/999
```

**Observed result:**

- Student Service: HTTP 404
- Course Service: success
- Grade Service: HTTP 404

The Aggregator preserves the successful course response while reporting errors from the other services.

### Resilience Summary

The experiments demonstrate:

- Independent communication with distributed services.
- Concurrent request aggregation.
- Handling of unavailable services.
- Handling of HTTP error responses.
- Recovery after service restart.
- Preservation of successful results during partial failures.
