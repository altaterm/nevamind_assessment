"""FastAPI application for job management."""
import uuid
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from temporalio.client import Client, WorkflowFailureError

from models import StartJobRequest, JobStatusResponse, JobProgress
from workflows import JobWorkflow


# Initialize FastAPI app
app = FastAPI(
    title="Temporal Job Service",
    description="A minimal job service using Temporal for durable execution",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Temporal client (initialized on startup)
temporal_client: Optional[Client] = None


@app.on_event("startup")
async def startup_event():
    """Connect to Temporal server on startup."""
    global temporal_client
    temporal_client = await Client.connect("localhost:7233")


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on shutdown."""
    global temporal_client
    if temporal_client:
        await temporal_client.close()


@app.post("/jobs", response_model=JobStatusResponse)
async def start_job(request: StartJobRequest) -> JobStatusResponse:
    """
    Start a new job.
    
    Args:
        request: Job request with input data and options
        
    Returns:
        Job status response with job_id
        
    Raises:
        HTTPException: If unable to start the workflow
    """
    if not temporal_client:
        raise HTTPException(status_code=503, detail="Temporal client not initialized")
    
    # Generate unique job ID
    job_id = f"job-{uuid.uuid4()}"
    
    try:
        # Start the workflow
        await temporal_client.start_workflow(
            JobWorkflow.run,
            args=[request.input.numbers, request.options.fail_first_attempt],
            id=job_id,
            task_queue="job-queue",
        )
        
        return JobStatusResponse(
            job_id=job_id,
            status="RUNNING",
            progress=JobProgress(stage="initializing", attempt=0),
            result=None,
            error=None,
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start job: {str(e)}"
        )


@app.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str) -> JobStatusResponse:
    """
    Get the status of a job.
    
    Args:
        job_id: The unique job identifier
        
    Returns:
        Job status response with current state
        
    Raises:
        HTTPException: If job not found or query fails
    """
    if not temporal_client:
        raise HTTPException(status_code=503, detail="Temporal client not initialized")
    
    try:
        # Get workflow handle
        handle = temporal_client.get_workflow_handle(job_id)
        
        # Query the workflow for progress
        progress_data = await handle.query(JobWorkflow.get_progress)
        result = await handle.query(JobWorkflow.get_result)
        error = await handle.query(JobWorkflow.get_error)
        
        # Determine status based on workflow state
        try:
            # Check if workflow is still running
            description = await handle.describe()
            
            if description.status.name == "RUNNING":
                status = "RUNNING"
            elif description.status.name == "COMPLETED":
                status = "COMPLETED"
            elif description.status.name == "FAILED":
                status = "FAILED"
            elif description.status.name == "CANCELED":
                status = "CANCELED"
            else:
                status = description.status.name
                
        except Exception:
            # If we can't get the description, assume it's running
            status = "RUNNING"
        
        return JobStatusResponse(
            job_id=job_id,
            status=status,
            progress=JobProgress(
                stage=progress_data.stage,
                attempt=progress_data.attempt
            ),
            result=result,
            error=error,
        )
        
    except Exception as e:
        # Check if it's a "not found" error
        error_msg = str(e).lower()
        if "not found" in error_msg or "workflow not found" in error_msg:
            raise HTTPException(
                status_code=404,
                detail=f"Job {job_id} not found"
            )
        # Re-raise other exceptions
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get job status: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get job status: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "temporal-job-service"}

