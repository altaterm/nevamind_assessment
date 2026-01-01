# Minimal Temporal Job Service

A minimal job service built with **FastAPI** and **Temporal** that demonstrates durable execution, retry logic, and real-time progress monitoring.

## Features

- **Durable Execution**: Jobs survive process restarts and failures
- **Automatic Retries**: Configurable retry policies with exponential backoff
- **Real-time Progress**: Query job status and progress while running
- **REST API**: Simple HTTP endpoints for job management
- **Controlled Failures**: Demonstrate retry logic with simulated failures

## Architecture

The system consists of three main components:

1. **FastAPI Server** (`api.py`): Exposes REST endpoints to start and query jobs
2. **Temporal Worker** (`worker.py`): Executes workflows and activities
3. **Temporal Server**: Orchestrates state and ensures durability (runs via Docker)

## Prerequisites

- **Python 3.9+**
- **Docker** and **Docker Compose**
- **pip** (Python package manager)

## Installation

### 1. Clone or Download the Project

```bash
cd Nevamind_assessment ( or any name depends on your working directory )
```

### 2. Install Python Dependencies
(may install a virtual environment first in order to keep the already installed environment safe)

```bash
pip install -r requirements.txt
```

### 3. Start Temporal Server

Start the Temporal server using Docker Compose:

```bash
docker-compose up -d
```

This will start:
- Temporal server (port 7233)
- PostgreSQL database (port 5432)
- Temporal Web UI (port 8080)

Verify Temporal is running by visiting: http://localhost:8080

## Running the Service

You need to run **two processes** in separate terminals:

### Terminal 1: Start the Temporal Worker

```bash
python worker.py
```

You should see:
```
INFO:__main__:Connected to Temporal server
INFO:__main__:Worker started, listening on 'job-queue' task queue
INFO:__main__:Press Ctrl+C to stop the worker
```

### Terminal 2: Start the FastAPI Server

```bash
uvicorn api:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

## Usage

### Start a Job

**Request:**

```bash
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "input": {"numbers": [10, 20, 30]},
    "options": {"fail_first_attempt": true}
  }'
```

**Response:**

```json
{
  "job_id": "job-12345678-1234-1234-1234-123456789abc",
  "status": "RUNNING",
  "progress": {
    "stage": "initializing",
    "attempt": 0
  },
  "result": null,
  "error": null
}
```

### Check Job Status

**Request:**

```bash
curl http://localhost:8000/jobs/job-12345678-1234-1234-1234-123456789abc
```

**Response (while running):**

```json
{
  "job_id": "job-12345678-1234-1234-1234-123456789abc",
  "status": "RUNNING",
  "progress": {
    "stage": "compute",
    "attempt": 1
  },
  "result": null,
  "error": null
}
```

**Response (completed):**

```json
{
  "job_id": "job-12345678-1234-1234-1234-123456789abc",
  "status": "COMPLETED",
  "progress": {
    "stage": "completed",
    "attempt": 1
  },
  "result": 60,
  "error": null
}
```

### Health Check

```bash
curl http://localhost:8000/health
```

## API Endpoints

### `POST /jobs`

Start a new job.

**Request Body:**
```json
{
  "input": {
    "numbers": [1, 2, 3, 4, 5]
  },
  "options": {
    "fail_first_attempt": false
  }
}
```

**Response:** Job status with unique `job_id`

### `GET /jobs/{job_id}`

Get the current status of a job.

**Response:** Job status including:
- `status`: `RUNNING`, `COMPLETED`, `FAILED`, or `CANCELED`
- `progress`: Current stage and attempt count
- `result`: Final result (if completed)
- `error`: Error message (if failed)

### `GET /health`

Health check endpoint.

## Testing Retry Logic

To see the retry mechanism in action, start a job with `fail_first_attempt: true`:

```bash
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "input": {"numbers": [5, 10, 15]},
    "options": {"fail_first_attempt": true}
  }'
```

The activity will:
1. **First attempt**: Fail with a simulated error
2. **Second attempt**: Succeed and return the sum (30)

Check the worker logs to see the retry in action.

## Monitoring with Temporal Web UI

Visit http://localhost:8080 to:
- View all workflows
- See workflow execution history
- Inspect activity retries
- Debug failures

## Project Structure

```
.
├── api.py              # FastAPI application with REST endpoints
├── worker.py           # Temporal worker process
├── workflows.py        # Temporal workflow definitions
├── activities.py       # Temporal activity implementations
├── models.py           # Pydantic data models
├── requirements.txt    # Python dependencies
├── docker-compose.yml  # Temporal server infrastructure
├── .gitignore         # Git ignore patterns
└── README.md          # This file
```

## Design Decisions

### Workflow Determinism

The workflow (`workflows.py`) maintains deterministic execution by:
- Storing state in instance variables
- Using only Temporal activities for non-deterministic operations
- Avoiding `datetime.now()`, random numbers, or external I/O

### Query Handlers

The workflow exposes query handlers (`get_progress`, `get_result`, `get_error`) that allow the API to inspect the workflow state without interrupting execution or breaking determinism.

### Retry Policy

Activities are configured with a retry policy:
- **Initial interval**: 1 second
- **Maximum interval**: 10 seconds
- **Maximum attempts**: 3
- **Backoff coefficient**: 2.0 (exponential backoff)

This ensures transient failures are automatically retried without manual intervention.

### Job ID as Workflow ID

The `job_id` is used as the Temporal `workflow_id`, ensuring:
- Unique job identification
- Direct workflow lookup without a separate database
- Idempotency (starting the same job_id twice won't create duplicates)

## Troubleshooting

### Worker not processing jobs

- Ensure the worker is running (`python worker.py`)
- Check that both worker and API connect to the same Temporal server
- Verify the task queue name matches (`job-queue`)

### Connection refused errors

- Ensure Temporal server is running: `docker-compose ps`
- Check Temporal is accessible: `curl http://localhost:8233`
- Restart Temporal: `docker-compose restart`

### Jobs stuck in RUNNING state

- Check worker logs for errors
- Visit Temporal Web UI (http://localhost:8080) to inspect workflow details
- Ensure activities complete within the timeout (30 seconds)

## Stopping the Service

1. Stop the FastAPI server: Press `Ctrl+C` in Terminal 2
2. Stop the worker: Press `Ctrl+C` in Terminal 1
3. Stop Temporal server:

```bash
docker-compose down
```

To remove all data:

```bash
docker-compose down -v
```

## AI Usage Disclosure

The planning , understanding , documentation were done by GPT-5.
The implementation was done by claude sonnet-4.5 .



