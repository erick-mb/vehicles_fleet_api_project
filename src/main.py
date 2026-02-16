"""Main FastAPI application initialization and configuration"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, HTTPException

from src.config import settings
from src.utils.database import DatabaseConnection
from src.utils.errors import APIError, ValidationError
from src.routes import health, test_endpoints, vehicles, drivers, assignments


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifecycle events.

    Startup:
    - Establish MongoDB connection

    Shutdown:
    - Close MongoDB connection
    """
    # Startup
    try:
        DatabaseConnection.connect()
    except Exception as e:
        print(f"Warning: Could not connect to MongoDB on startup: {e}")

    yield

    # Shutdown
    DatabaseConnection.close()


# Create FastAPI application
app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version,
    lifespan=lifespan,
)


# Error handling middleware
@app.exception_handler(APIError)
async def api_error_handler(request: Request, exc: APIError):
    """Handle custom API errors"""
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.to_dict(),
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle FastAPI HTTPException - check if detail is a dict with error structure"""
    if isinstance(exc.detail, dict) and "error_code" in exc.detail:
        # This is our custom error dict, return it directly
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.detail,
        )
    else:
        # Standard HTTPException, wrap in standard format
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": exc.detail,
                "timestamp": __import__("datetime").datetime.utcnow().isoformat() + "Z",
            },
        )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors"""
    # Extract field-level errors
    errors = {}
    for error in exc.errors():
        field = ".".join(str(x) for x in error["loc"][1:])
        errors[field] = error["msg"]

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "detail": "Validation error",
            "error_code": "VALIDATION_ERROR",
            "errors": errors,
            "timestamp": __import__("datetime").datetime.utcnow().isoformat() + "Z",
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Catch all unhandled exceptions"""
    import traceback

    if settings.debug:
        traceback.print_exc()

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "error_code": "INTERNAL_ERROR",
            "timestamp": __import__("datetime").datetime.utcnow().isoformat() + "Z",
        },
    )


# Register routers
app.include_router(health.router)
app.include_router(test_endpoints.router)
app.include_router(vehicles.router)
app.include_router(drivers.router)
app.include_router(assignments.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
