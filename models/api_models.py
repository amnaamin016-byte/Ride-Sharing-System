from pydantic import BaseModel, validator
from typing import Optional, List
from enum import Enum

class ResponseStatus(str, Enum):
    SUCCESS = "success"
    ERROR = "error"
    PARTIAL = "partial"

class ApiResponse(BaseModel):
    status: ResponseStatus
    message: str
    data: Optional[dict] = None
    error_code: Optional[str] = None

class DriverSearchRequest(BaseModel):
    location: dict
    radius: Optional[float] = 5.0
    max_drivers: Optional[int] = 10
    
    @validator('radius')
    def radius_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('Radius must be positive')
        return v

class CancellationRequest(BaseModel):
    reason: str
    cancelled_by: str
    
    @validator('cancelled_by')  
    def valid_canceller(cls, v):
        if v not in ['passenger', 'driver', 'system']:
            raise ValueError('cancelled_by must be passenger, driver, or system')
        return v

class FareRequest(BaseModel):
    distance_km: float
    duration_min: float
    surge_multiplier: Optional[float] = 1.0
    time_of_day: Optional[str] = "normal"
    
    @validator('distance_km')
    def distance_positive(cls, v):
        if v <= 0:
            raise ValueError('Distance must be positive')
        return v