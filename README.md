# Distributed Request Aggregator

A Python-based distributed microservices system demonstrating the Fan-out/Fan-in aggregation pattern, concurrent request processing, performance benchmarking, and partial failure handling.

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
docker compose up --build -d
```

Docker Compose builds and starts all four containers.

### Verify running containers

Open another terminal and execute:

```bash
docker compose ps
```

All four services should be running.

### Service Health Checks

The Student, Course, and Grade Services have health checks configured in Docker Compose.

The health checks periodically send HTTP requests to each service's root endpoint to verify that it is responding.

The Aggregator uses Docker Compose dependency conditions (`service_healthy`) to wait until the Student, Course, and Grade Services are healthy before starting.

To inspect the health status of all containers:

```bash
docker compose ps
```

Expected status:

- Student Service: Up (healthy)
- Course Service: Up (healthy)
- Grade Service: Up (healthy)
- Aggregator: Up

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
| Aggregator | GET /benchmark/sequential/{student_id} | Measures sequential execution time |
| Aggregator | GET /benchmark/concurrent/{student_id} | Measures concurrent execution time |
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

The test suite currently contains six tests covering:

- Successful aggregation.
- Partial failure handling.
- HTTP 404 responses.
- Sequential benchmark endpoint.
- Concurrent benchmark endpoint.
- Service timeout handling.

Expected result:

```text
6 passed
```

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

Wait until the Grade Service is healthy, then send the dashboard request again.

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

## 10. Performance Benchmarking

The project includes two benchmark endpoints to compare sequential and concurrent request execution.

### Execution Modes

**Sequential execution**

The Aggregator sends requests to the Student, Course, and Grade Services one after another. Each request must finish before the next begins.

```http
GET http://localhost:8000/benchmark/sequential/1
```

**Concurrent execution**

The Aggregator sends requests to all three services concurrently using `asyncio.gather`.

```http
GET http://localhost:8000/benchmark/concurrent/1
```

Both endpoints return the execution time in milliseconds along with the aggregated dashboard data.

### Simulated Network Latency

To make the performance difference easier to observe, each backend service supports configurable artificial latency.

Create a `.env` file in the project root:

```env
SIMULATED_LATENCY_SECONDS=0.2
```

Docker Compose passes this value to all three backend services.

The default value is `0` when the variable is not configured. The `.env` file is excluded from Git.

After creating or modifying `.env`, recreate the containers:

```bash
docker compose down

docker compose up --build -d
```

### Benchmark Methodology

The experiment was conducted with:

- Three independent backend services.
- Simulated latency of 200 ms per service.
- Ten sequential benchmark requests.
- Ten concurrent benchmark requests.
- Execution time measured by the Aggregator using Python's `time.perf_counter()`.
- The experiment was repeated using a fresh clone of the GitHub repository to verify reproducibility.

### Experimental Results

#### Individual Measurements

| Run | Sequential (ms) | Concurrent (ms) |
|---:|---:|---:|
| 1 | 641.33 | 228.91 |
| 2 | 651.81 | 226.26 |
| 3 | 644.04 | 228.05 |
| 4 | 646.44 | 229.80 |
| 5 | 648.50 | 221.83 |
| 6 | 645.58 | 230.01 |
| 7 | 646.87 | 226.98 |
| 8 | 645.54 | 227.83 |
| 9 | 650.07 | 229.08 |
| 10 | 643.25 | 228.36 |
| **Average** | **646.34** | **227.71** |
| **Median** | **646.01** | **228.21** |

#### Performance Improvement

- Average time saved: 418.63 ms.
- Execution time reduction: 64.77%.
- Speedup: approximately 2.84×.

### Conclusion

The experiment demonstrates the performance benefit of the Fan-out/Fan-in pattern.

Sequential execution accumulates the response times of the three backend services, whereas concurrent execution overlaps their processing and waiting times.

The concurrent implementation achieved approximately 2.84× faster execution than the sequential implementation under the experimental conditions.

The fresh-clone experiment produced results consistent with the original measurements, supporting the reproducibility of the experiment.

These measurements use controlled simulated latency and should not be interpreted as production network performance results.