"""
API v1 Router
Aggregates all v1 API endpoints.
"""

from fastapi import APIRouter
from app.api.v1.endpoints import locations, sensors, readings, device_registration, admin_registration

api_router = APIRouter()


@api_router.get("/status")
async def api_v1_status():
    """
    API v1 status endpoint.

    Returns the status of API v1 and available endpoints.
    """
    return {
        "api_version": "v1",
        "status": "operational",
        "endpoints": {
            "locations": "/api/v1/locations",
            "sensors": "/api/v1/sensors",
            "readings": "/api/v1/readings",
            "aqi": "/api/v1/aqi (coming soon)",
        },
        "database": {
            "schema": "aqms",
            "tables": ["locations", "sensors", "sensor_readings"],
            "hypertables": ["sensor_readings"],
            "continuous_aggregates": ["sensor_readings_hourly", "sensor_readings_daily"],
        },
    }


# Include endpoint routers
api_router.include_router(locations.router, prefix="/locations", tags=["Locations"])
api_router.include_router(sensors.router, prefix="/sensors", tags=["Sensors"])
api_router.include_router(readings.router, prefix="/readings", tags=["Readings"])
api_router.include_router(
    device_registration.router,
    prefix="/sensors",
    tags=["Device Registration"]
)
api_router.include_router(
    admin_registration.router,
    prefix="/admin",
    tags=["Admin - Registration"]
)
