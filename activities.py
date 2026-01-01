"""Temporal activities for job processing."""
from typing import List
from temporalio import activity


@activity.defn
async def compute_sum(numbers: List[int], fail_first_attempt: bool, attempt: int) -> int:
    """
    Compute the sum of a list of numbers.
    
    Args:
        numbers: List of integers to sum
        fail_first_attempt: If True, raise an exception on the first attempt
        attempt: Current attempt number (1-indexed)
    
    Returns:
        The sum of all numbers
        
    Raises:
        RuntimeError: If fail_first_attempt is True and this is the first attempt
    """
    activity.logger.info(
        f"Computing sum of {len(numbers)} numbers (attempt {attempt})"
    )
    
    # Simulate controlled failure on first attempt
    if fail_first_attempt and attempt == 1:
        activity.logger.warning("Simulating failure on first attempt")
        raise RuntimeError("Simulated failure on first attempt")
    
    result = sum(numbers)
    activity.logger.info(f"Successfully computed sum: {result}")
    return result

