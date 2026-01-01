# Minimal Temporal Job Service

## 1. Project Context & Goal

The goal is to build a **Minimal Temporal Job Service** using **FastAPI** and the **Temporal Python SDK**. The service allows users to start a background job via an API and monitor its progress in real-time using Temporal's durable execution features.

## 2. Technical Stack

* **Runtime:** Python 3.9+
* **Web Framework:** FastAPI
* **Background Orchestration:** Temporal (Python SDK: `temporalio`)
* **Infrastructure:** Temporal Server running via Docker Compose

## 3. High-Level Architecture

The system consists of:

* **FastAPI Server:** Exposes endpoints to start and query jobs.
* **Temporal Worker:** Separate process that listens for and executes Workflows and Activities.
* **Temporal Server:** Orchestrates the state (via Docker).

## 4. Specific Requirements to Implement

### A. API Endpoints

#### POST /jobs

* Accepts a JSON body with `input` (e.g., a list of numbers) and `options` (e.g., `{"fail_first_attempt": true}`).
* Triggers a Temporal Workflow and returns the `job_id` immediately.

#### GET /jobs/{job_id}

* Retrieves the current status (`RUNNING`, `COMPLETED`, etc.) and progress details using a Temporal Workflow Query.
* Response includes the current attempt count to demonstrate retry logic.

### B. Temporal Logic (Workflow & Activities)

#### Activity

* Implements a "mock" computation (e.g., summing input numbers).
* **Controlled Failure:** If `fail_first_attempt` is true, the activity raises an exception on its first attempt and succeeds on the second.
* **Retry Policy:** Configure a retry policy with `max_attempts = 3`.

#### Workflow

* Must be deterministic: no `datetime.now()`, random numbers, or external I/O inside the workflow code.
* Exposes a **Query Handler** to allow API to peek at progress (`stage` and `attempt`) while running.

### C. Code Organization

* `api.py`: FastAPI routes and setup.
* `workflows.py`: Temporal Workflow definitions.
* `activities.py`: Temporal Activity definitions.
* `worker.py`: Script to run the Temporal Worker.
* `models.py`: Pydantic models for request/response schemas.

## 5. Deliverables & README

### Steps to start Temporal server using Docker Compose

```bash
docker-compose up -d
```

### Run the Worker and API

```bash
# Run the worker
python worker.py

# Run the FastAPI API
uvicorn api:app --reload
```

### Verification Steps

**Sample POST Request:**

```bash
curl -X POST http://localhost:8000/jobs \
-H "Content-Type: application/json" \
-d '{"input": {"numbers": [10, 20, 30]}, "options": {"fail_first_attempt": true}}'
```

**Sample GET Request:**

```bash
curl http://localhost:8000/jobs/job-123
```

### Sample Response

```json
{
  "job_id": "job-123",
  "status": "RUNNING",
  "progress": {"stage": "compute", "attempt": 1},
  "result": null,
  "error": null
}
```

### Design Decisions

* **Query Handler:** Implemented in the workflow to report progress (`stage` and `attempt`) without breaking determinism.
* **Retry Policy:** Configured via Temporal SDK with `max_attempts=3` to handle controlled failures.

### AI Usage Disclosure

This code/documentation was generated/assisted by Claude.




