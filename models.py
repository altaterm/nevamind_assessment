"""Pydantic models for request/response schemas."""
from typing import Dict, List, Optional, Any
from pydantic import BaseModel


class JobInput(BaseModel):
    """Input data for the job."""
    numbers: List[int]


class JobOptions(BaseModel):
    """Options for job execution."""
    fail_first_attempt: bool = False


class StartJobRequest(BaseModel):
    """Request model for starting a new job."""
    input: JobInput
    options: JobOptions = JobOptions()


class JobProgress(BaseModel):
    """Progress tracking for a job."""
    stage: str
    attempt: int


class JobStatusResponse(BaseModel):
    """Response model for job status."""
    job_id: str
    status: str
    progress: Optional[JobProgress] = None
    result: Optional[Any] = None
    error: Optional[str] = None

