from fastapi import FastAPI

from app.leads import router as leads_router

# Create the main FastAPI application instance.
app = FastAPI(
    title="Crewsite SmartLead API",
    description="Lead management and AI automation",
    version="0.1.0",
)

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
