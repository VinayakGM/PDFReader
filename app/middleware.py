import time
import uuid
import logging
from fastapi import Request

async def logging_middleware(request: Request, call_next):
    logger = logging.getLogger("app")

    request_id = str(uuid.uuid4())
    start_time = time.time()

    logger.info(f"[{request_id}] {request.method} {request.url}")

    try:
        response = await call_next(request)
    except Exception:
        logger.exception(f"[{request_id}] Unhandled error")
        raise

    duration = time.time() - start_time

    logger.info(
        f"[{request_id}] Completed {response.status_code} in {duration:.3f}s"
    )

    return response