"""Temporal workflows for job orchestration."""
from dataclasses import dataclass
from typing import List, Optional
from temporalio import workflow
from temporalio.common import RetryPolicy
from datetime import timedelta

# Import activity - must use with_start_workflow to avoid circular imports
with workflow.unsafe.imports_passed_through():
    from activities import compute_sum


@dataclass
class JobProgressData:
    """Data class for job progress tracking."""
    stage: str
    attempt: int


@workflow.defn
class JobWorkflow:
    """
    Workflow for processing a job with retry logic and progress tracking.
    
    This workflow is deterministic and uses queries to expose progress.
    """
    
    def __init__(self) -> None:
        self._stage: str = "initializing"
        self._attempt: int = 0
        self._result: Optional[int] = None
        self._error: Optional[str] = None
    
    @workflow.run
    async def run(self, numbers: List[int], fail_first_attempt: bool) -> int:
        """
        Execute the job workflow.
        
        Args:
            numbers: List of integers to process
            fail_first_attempt: Whether to simulate failure on first attempt
            
        Returns:
            The computed result
        """
        self._stage = "compute"
        self._attempt = 0
        
        # Configure retry policy for the activity
        retry_policy = RetryPolicy(
            initial_interval=timedelta(seconds=1),
            maximum_interval=timedelta(seconds=10),
            maximum_attempts=3,
            backoff_coefficient=2.0,
        )
        
        try:
            # Execute the compute activity with retry policy
            # We track attempts by incrementing before each call
            self._attempt += 1
            
            result = await workflow.execute_activity(
                compute_sum,
                args=[numbers, fail_first_attempt, self._attempt],
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=retry_policy,
            )
            
            self._result = result
            self._stage = "completed"
            return result
            
        except Exception as e:
            self._error = str(e)
            self._stage = "failed"
            raise
    
    @workflow.query
    def get_progress(self) -> JobProgressData:
        """
        Query handler to get current job progress.
        
        Returns:
            Current stage and attempt count
        """
        return JobProgressData(stage=self._stage, attempt=self._attempt)
    
    @workflow.query
    def get_result(self) -> Optional[int]:
        """
        Query handler to get the job result.
        
        Returns:
            The result if completed, None otherwise
        """
        return self._result
    
    @workflow.query
    def get_error(self) -> Optional[str]:
        """
        Query handler to get any error message.
        
        Returns:
            Error message if failed, None otherwise
        """
        return self._error

