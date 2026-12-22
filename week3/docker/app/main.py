from fastapi import FastAPI
import json
import logging
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.leads import router as leads_router

# Create the main FastAPI application instance.
app = FastAPI(
    title="Crewsite SmartLead API",
    description="Lead management and AI automation",
    version="0.1.0",
)

# Structured JSON request logging (Day 22).
# One JSON line per request: level, msg, method, path, status, ms.
request_logger = logging.getLogger("smartlead.requests")

if not request_logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("%(message)s"))
    request_logger.addHandler(_handler)
    request_logger.setLevel(logging.INFO)
    request_logger.propagate = False


class JsonRequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        ms = round((time.perf_counter() - start) * 1000, 2)
        request_logger.info(
            json.dumps(
                {
                    "level": "info",
                    "msg": "request",
                    "method": request.method,
                    "path": request.url.path,
                    "status": response.status_code,
                    "ms": ms,
                }
            )
        )
        return response


app.add_middleware(JsonRequestLogMiddleware)

# Initialize dependency overrides container
app.dependency_overrides = {}

# Register API routes
app.include_router(leads_router, prefix="/api/v1")


# Register an HTTP GET endpoint.
@app.get("/health")
def health_check():
    """Return basic application health information."""
    return {
        "status": "healthy",
        "service": "crewsite-smartlead",
        "version": "0.1.0",
    }
