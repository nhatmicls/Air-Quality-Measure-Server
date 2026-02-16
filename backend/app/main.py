"""
FastAPI Application Entry Point
Air Quality Monitoring System (AQMS)
"""

import asyncio
import logging
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from sqlalchemy import text

from app.core.config import settings
from app.core.logging_config import setup_logging, get_access_logger
from app.api.v1.api import api_router
from app.api.v1.endpoints.websocket import router as websocket_router
from app.db.session import engine, AsyncSessionLocal
from app.services.mqtt_client import mqtt_service
from app.services.websocket_manager import connection_manager
from app.middleware.rate_limit import rate_limiter
from app.middleware.device_validation import device_validator

# Initialize logging BEFORE creating FastAPI app
setup_logging()
logger = logging.getLogger(__name__)
access_logger = get_access_logger()

# Create FastAPI app instance
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Real-time air quality monitoring system with MQTT, TimescaleDB, and WebSocket support",
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Access logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests with timing information."""
    start_time = time.time()

    # Process request
    response = await call_next(request)

    # Calculate request duration
    process_time = time.time() - start_time

    # Log access information
    access_logger.info(
        f'{request.client.host}:{request.client.port} - '
        f'"{request.method} {request.url.path} HTTP/1.1" '
        f'{response.status_code} - {process_time:.3f}s'
    )

    # Add processing time header
    response.headers["X-Process-Time"] = f"{process_time:.3f}"

    return response


@app.on_event("startup")
async def startup_event():
    """Initialize services on application startup."""
    logger.info(f"🚀 Starting {settings.PROJECT_NAME} v{settings.VERSION}")
    logger.info(f"📊 Database: {settings.DATABASE_HOST}:{settings.DATABASE_PORT}/{settings.DATABASE_NAME}")
    logger.info(f"📡 MQTT Broker: {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}")
    logger.info(f"🔴 Redis: {settings.REDIS_HOST}:{settings.REDIS_PORT}")
    logger.info(f"🌐 API Documentation: http://localhost:8000/docs")
    logger.info(f"🔌 WebSocket: ws://localhost:8000{settings.API_V1_STR}/ws")

    # Initialize rate limiter
    await rate_limiter.init()
    logger.info("✅ Rate limiter initialized")

    # Initialize device validator
    await device_validator.init()
    logger.info("✅ Device validator initialized")

    # Start MQTT service in background
    asyncio.create_task(mqtt_service.subscribe_to_sensors(AsyncSessionLocal))
    logger.info("✅ MQTT service started - subscribing to sensors/#")

    # Start WebSocket heartbeat
    asyncio.create_task(connection_manager.start_heartbeat())
    logger.info("✅ WebSocket manager started")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    logger.info("👋 Shutting down...")
    await rate_limiter.close()
    await device_validator.close()
    await mqtt_service.stop()
    await engine.dispose()
    logger.info("✅ All services stopped")


@app.get("/")
async def root():
    """
    Root endpoint - API information.

    Returns basic API information and links to documentation.
    """
    return {
        "message": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "operational",
        "api": {
            "v1": f"{settings.API_V1_STR}",
            "docs": "/docs",
            "redoc": "/redoc",
            "websocket": f"ws://localhost:8000{settings.API_V1_STR}/ws",
        },
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint for Docker health checks.

    Returns the health status of the API and connected services.
    """
    # Check database connection
    db_status = "unknown"
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
            db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "api": "up",
            "database": db_status,
            "mqtt": "running" if mqtt_service.running else "stopped",
            "websocket": f"{len(connection_manager.active_connections)} connections",
        },
    }


# Include API v1 router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Include WebSocket router
app.include_router(websocket_router, prefix=settings.API_V1_STR, tags=["WebSocket"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
