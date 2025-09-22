from crewai import Agent, Task, Crew
from config.llm_config import get_local_llm
import httpx
from typing import Dict, List
from models.data_models import RideRequest


class PassengerAgent:
    def __init__(self):
        self.llm = get_local_llm()
        self.agent = Agent(
            role="Passenger Service Manager",
            goal="Handle passenger ride requests and provide excellent customer service",
            backstory="You are an expert customer service agent specializing in ride-sharing operations. You validate requests, communicate with other services, and ensure passenger satisfaction with intelligent decision-making.",
            llm=self.llm,
            verbose=True
        )
        
    async def request_ride(self, ride_request: RideRequest) -> Dict:
        # LLM-powered validation and decision making
        task = Task(
            description=f"""
            Analyze this ride request and determine if it's valid:
            - Pickup: {ride_request.pickup_location.address}
            - Destination: {ride_request.destination.address}
            - Passenger ID: {ride_request.passenger_id}
            - Distance between points: {self._estimate_distance(ride_request.pickup_location, ride_request.destination)} km
            
            Validate:
            1. Are pickup and destination different locations?
            2. Are coordinates reasonable (within normal city bounds)?
            3. Is this a legitimate request (not spam/invalid)?
            4. Is the distance reasonable for a ride-sharing service?
            
            Return 'VALID' if good, 'INVALID' with brief reason if not.
            """,
            agent=self.agent,
            expected_output="VALID or INVALID with brief reason"
        )
        
        crew = Crew(
            agents=[self.agent],
            tasks=[task],
            verbose=False
        )
        
        result = crew.kickoff()
        
        if "VALID" in str(result).upper():
            return await self.find_available_drivers(ride_request)
        else:
            return {
                "status": "invalid", 
                "reason": str(result),
                "ride_id": ride_request.id
            }
        
    async def find_available_drivers(self, request: RideRequest):
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    "http://localhost:8001/drivers/search",
                    json={
                        "location": request.pickup_location.dict(), 
                        "radius": 5,
                        "ride_id": request.id
                    }
                )
                return response.json()
        except httpx.RequestError:
            return {
                "status": "service_unavailable", 
                "message": "Driver service temporarily unavailable"
            }
    
    def _estimate_distance(self, loc1, loc2) -> float:
        # Simple distance estimation for validation
        import math
        R = 6371  # Earth's radius in km
        lat1, lng1 = math.radians(loc1.lat), math.radians(loc1.lng)
        lat2, lng2 = math.radians(loc2.lat), math.radians(loc2.lng)
        
        dlat = lat2 - lat1
        dlng = lng2 - lng1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c