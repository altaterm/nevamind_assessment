"""Temporal worker that processes workflows and activities."""
import asyncio
import logging
from temporalio.client import Client
from temporalio.worker import Worker

from workflows import JobWorkflow
from activities import compute_sum


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    """Start the Temporal worker."""
    # Connect to Temporal server
    client = await Client.connect("localhost:7233")
    
    logger.info("Connected to Temporal server")
    
    # Create worker that listens on the "job-queue" task queue
    worker = Worker(
        client,
        task_queue="job-queue",
        workflows=[JobWorkflow],
        activities=[compute_sum],
    )
    
    logger.info("Worker started, listening on 'job-queue' task queue")
    logger.info("Press Ctrl+C to stop the worker")
    
    # Run the worker
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())

