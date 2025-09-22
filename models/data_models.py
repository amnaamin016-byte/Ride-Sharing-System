from pydantic import BaseModel, validator
from enum import Enum
from typing import Optional, List
import uuid
from datetime import datetime

class RideStatus(str, Enum):
    REQUESTED = "requested"
    DRIVER_SEARCH = "driver_search"
    MATCHED = "matched"
    DRIVER_ASSIGNED = "driver_assigned"
    DRIVER_EN_ROUTE = "driver_en_route"
    DRIVER_ARRIVED = "driver_arrived"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Location(BaseModel):
    lat: float
    lng: float
    address: str
    
    @validator('lat')
    def validate_latitude(cls, v):
        if not -90 <= v <= 90:
            raise ValueError('Latitude must be between -90 and 90')
        return v
        
    @validator('lng')
    def validate_longitude(cls, v):
        if not -180 <= v <= 180:
            raise ValueError('Longitude must be between -180 and 180')
        return v

class RideRequest(BaseModel):
    id: str = None
    passenger_id: str
    pickup_location: Location
    destination: Location
    status: RideStatus = RideStatus.REQUESTED
    estimated_fare: Optional[float] = None
    driver_id: Optional[str] = None
    created_at: datetime = None
    
    def __init__(self, **data):
        if data.get('id') is None:
            data['id'] = str(uuid.uuid4())
        if data.get('created_at') is None:
            data['created_at'] = datetime.now()
        super().__init__(**data)

class Driver(BaseModel):
    driver_id: str = None
    name: str
    vehicle: str
    license: str
    location: dict
    available: bool = True
    rating: float = 4.5
    trips_completed: int = 0
    
    def __init__(self, **data):
        if data.get('driver_id') is None:
            data['driver_id'] = str(uuid.uuid4())
        super().__init__(**data)