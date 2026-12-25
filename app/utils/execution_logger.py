import asyncio
import inspect
import logging
import time

from functools import wraps

from app.database import SessionLocal
from app.models import ToolExecution


logger = logging.getLogger(__name__)


def save_execution(tool_name, repository, status, duration, error):

    try:
        with SessionLocal() as session:

            record = ToolExecution(
                tool_name=tool_name,
                repository=repository,
                status=status,
                execution_time_ms=round(duration, 3),
                error_message=error
            )

            session.add(record)
            session.commit()

    except Exception as exc:
        logger.warning(
            "Execution logging failed: %s",
            type(exc).__name__
        )


def log_execution(func):

    def get_repository(args, kwargs):

        arguments = inspect.signature(func).bind_partial(
            *args, **kwargs
        ).arguments

        owner = arguments.get("owner")
        repo = arguments.get("repo")

        if owner and repo:
            return f"{owner}/{repo}"[:255]

        return None

    @wraps(func)
    async def async_wrapper(*args, **kwargs):

        repository = get_repository(args, kwargs)
        start = time.perf_counter()
        status = "success"
        error = None

        try:
            return await func(*args, **kwargs)

        except asyncio.CancelledError:
            status = "cancelled"
            error = "CancelledError"
            raise

        except Exception as exc:
            status = "failed"
            error = type(exc).__name__
            raise

        finally:
            duration = (time.perf_counter() - start) * 1000

            await asyncio.to_thread(
                save_execution,
                func.__name__,
                repository,
                status,
                duration,
                error
            )

    @wraps(func)
    def sync_wrapper(*args, **kwargs):

        repository = get_repository(args, kwargs)
        start = time.perf_counter()
        status = "success"
        error = None

        try:
            return func(*args, **kwargs)

        except Exception as exc:
            status = "failed"
            error = type(exc).__name__
            raise

        finally:
            duration = (time.perf_counter() - start) * 1000

            save_execution(
                func.__name__,
                repository,
                status,
                duration,
                error
            )

    if inspect.iscoroutinefunction(func):
        return async_wrapper

    return sync_wrapper
