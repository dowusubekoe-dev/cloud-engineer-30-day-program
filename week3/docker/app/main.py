from fastapi import FastAPI
import json
import logging
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from starlette.responses import Response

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

# Prometheus metrics (Day 22), recorded by the same middleware that
# writes the JSON log line, so logs and metrics never disagree.
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total application requests",
    ["method", "path", "status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "Application request latency in seconds",
    ["method", "path"],
)

class JsonRequestLogMiddleware(BaseHTTPMiddleware):
    def _record(self, request: Request, status: int, start: float) -> None:
        ms = round((time.perf_counter() - start) * 1000, 2)
        request_logger.info(
            json.dumps(
                {
                    "level": "info",
                    "msg": "request",
                    "method": request.method,
                    "path": request.url.path,
                    "status": status,
                    "ms": ms,
                }
            )
        )
        REQUEST_COUNT.labels(
            method=request.method,
            path=request.url.path,
            status=str(status),
        ).inc()
        REQUEST_LATENCY.labels(
            method=request.method,
            path=request.url.path,
        ).observe(ms / 1000)

    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            # Unhandled route errors bypass the normal return path on
            # their way to Starlette's ServerErrorMiddleware. Record
            # them here as 500s, then re-raise so the client-visible
            # behavior is unchanged. (Day 23: closes Day 22 issue 7.)
            self._record(request, 500, start)
            raise
        self._record(request, response.status_code, start)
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

@app.get("/metrics")
def metrics():
    """Expose Prometheus metrics."""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
