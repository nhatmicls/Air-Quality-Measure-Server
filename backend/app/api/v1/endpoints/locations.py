"""Location endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db
from app.models.location import Location
from app.schemas.location import LocationCreate, LocationUpdate, LocationResponse

router = APIRouter()


@router.get("/", response_model=List[LocationResponse])
async def get_locations(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all locations.

    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        active_only: Filter for active locations only
        db: Database session

    Returns:
        List of locations
    """
    query = select(Location)
    if active_only:
        query = query.where(Location.is_active == True)  # noqa: E712
    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    locations = result.scalars().all()
    return locations


@router.get("/{location_id}", response_model=LocationResponse)
async def get_location(location_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get a specific location by ID.

    Args:
        location_id: Location ID
        db: Database session

    Returns:
        Location details

    Raises:
        HTTPException: 404 if location not found
    """
    result = await db.execute(select(Location).where(Location.id == location_id))
    location = result.scalar_one_or_none()

    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Location with ID {location_id} not found",
        )

    return location


@router.post("/", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
async def create_location(location: LocationCreate, db: AsyncSession = Depends(get_db)):
    """
    Create a new location.

    Args:
        location: Location data
        db: Database session

    Returns:
        Created location

    Raises:
        HTTPException: 400 if location name already exists
    """
    db_location = Location(**location.model_dump())

    try:
        db.add(db_location)
        await db.commit()
        await db.refresh(db_location)
        return db_location
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Location with this name already exists",
        )


@router.patch("/{location_id}", response_model=LocationResponse)
async def update_location(
    location_id: int,
    location_update: LocationUpdate,
    db: AsyncSession = Depends(get_db),
):
    """
    Update a location.

    Args:
        location_id: Location ID
        location_update: Updated location data
        db: Database session

    Returns:
        Updated location

    Raises:
        HTTPException: 404 if location not found
    """
    result = await db.execute(select(Location).where(Location.id == location_id))
    db_location = result.scalar_one_or_none()

    if not db_location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Location with ID {location_id} not found",
        )

    # Update only provided fields
    update_data = location_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_location, field, value)

    try:
        await db.commit()
        await db.refresh(db_location)
        return db_location
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Location with this name already exists",
        )


@router.delete("/{location_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_location(location_id: int, db: AsyncSession = Depends(get_db)):
    """
    Delete a location.

    Args:
        location_id: Location ID
        db: Database session

    Raises:
        HTTPException: 404 if location not found
        HTTPException: 400 if location has associated sensors
    """
    result = await db.execute(select(Location).where(Location.id == location_id))
    db_location = result.scalar_one_or_none()

    if not db_location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Location with ID {location_id} not found",
        )

    # Check if location has sensors
    if db_location.sensors:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete location with associated sensors",
        )

    await db.delete(db_location)
    await db.commit()
