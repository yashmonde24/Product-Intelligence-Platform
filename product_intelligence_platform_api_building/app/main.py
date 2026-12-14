# from fastapi import FastAPI

# from app.routers import (customers_seg, product_recommendation, forecasting, assistant)

# app = FastAPI(
#     title="Product Intelligence API",
#     description=(
#         "API for customer segmentation, "
#         "product recommendations and demand analytics."
#     ),
#     version="1.0.0"
# )

# app.include_router(customers_seg.router, prefix="/api/v1")
# app.include_router(product_recommendation.router, prefix="/api/v1")
# app.include_router(forecasting.router, prefix="/api/v1")
# app.include_router(assistant.router, prefix="/api/v1")

# @app.get("/")
# def root():

#     return {
#         "message": "Product Intelligence API is running",
#         "version": "1.0.0"
#     }

# @app.get("/health")
# def health():

#     return {
#         "status": "healthy"
#     }

# New 
import asyncio

from fastapi import HTTPException
from app.rate_limiter import limiter
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.config import settings
from app.routers import assistant, customers_seg, forecasting, product_recommendation
from app.services.database import (
    fetch_all,
    DatabaseExecutionError,
)

import logging
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Product Intelligence API",
    description=("Retail analytics and AI data assistant"),
    version="1.0.0",
)


@app.middleware("http")
async def timeout_middleware(request: Request, call_next):
    try:
        return await asyncio.wait_for(
            call_next(request),
            timeout=settings.request_timeout_seconds,
        )
    except asyncio.TimeoutError:
        return JSONResponse(
            status_code=504,
            content={"detail": "Request timed out while processing your query."},
        )

# Register rate limiter
app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)

# # Register API routers
app.include_router(customers_seg.router, prefix="/api/v1")
app.include_router(product_recommendation.router, prefix="/api/v1")
app.include_router(forecasting.router, prefix="/api/v1")
app.include_router(assistant.router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "message": "Product Intelligence API is running",
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "product-intelligence-api"
    }

# Verify database connectivity
# This endpoint checks that FastAPI can execute a simple query against Databricks. 
# It does not prove that every Gold table or AI service is working.
@app.get("/ready")
def readiness_check():
    try:
        fetch_all("SELECT 1 AS database_status")

        return {
            "status": "ready",
            "database": "connected",
        }

    except DatabaseExecutionError:
        logger.exception("Database readiness check failed.")

        raise HTTPException(
            status_code=503,
            detail="Database service is unavailable.",
        )