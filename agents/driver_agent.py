from crewai import Agent, Task, Crew
from config.llm_config import get_local_llm
import uuid
import json
import math
from typing import Dict, List
from models.data_models import Location, Driver

class DriverAgent:
    def __init__(self):
        self.llm = get_local_llm()
        self.agent = Agent(
            role="Driver Coordinator",
            goal="Manage driver operations and optimize ride assignments",
            backstory="You are an expert logistics coordinator who manages driver operations, validates driver information, and makes intelligent assignment decisions based on location, availability, and efficiency.",
            llm=self.llm,
            verbose=True
        )
        self.drivers_db = {}  # In-memory driver storage
        
    async def register_driver(self, driver_data: Dict) -> Dict:
        # LLM validates driver registration data
        task = Task(
            description=f"""
            Validate this driver registration data:
            - Name: {driver_data.get('name', 'N/A')}
            - Vehicle: {driver_data.get('vehicle', 'N/A')}
            - License: {driver_data.get('license', 'N/A')}
            - Location: {driver_data.get('location', 'N/A')}
            
            Check if:
            1. All required fields (name, vehicle, license, location) are present
            2. License format looks valid (has letters and numbers)
            3. Vehicle info is reasonable (year, make, model)
            4. Name is not empty or suspicious
            5. Location coordinates are valid
            
            Return 'APPROVED' if valid, 'REJECTED' with specific reason if not.
            """,
            agent=self.agent,
            expected_output="APPROVED or REJECTED with brief reason"
        )
        
        crew = Crew(agents=[self.agent], tasks=[task], verbose=False)
        result = crew.kickoff()
        
        if "APPROVED" in str(result).upper():
            # Create driver object
            driver = Driver(**driver_data)
            self.drivers_db[driver.driver_id] = driver.dict()
            
            return {
                "driver_id": driver.driver_id, 
                "status": "registered",
                "message": "Driver successfully registered"
            }
        else:
            return {
                "status": "rejected", 
                "reason": str(result)
            }
            
    async def find_nearby_drivers(self, location: Location, radius: float = 5.0) -> Dict:
        available_drivers = []
        
        for driver_id, driver in self.drivers_db.items():
            if driver["available"]:
                distance = self.calculate_distance(
                    driver["location"], 
                    {"lat": location.lat, "lng": location.lng}
                )
                
                if distance <= radius:
                    driver_info = {
                        **driver,
                        "distance_km": round(distance, 2)
                    }
                    available_drivers.append(driver_info)
        
        # Sort by distance
        available_drivers.sort(key=lambda x: x["distance_km"])
        
        # LLM-powered driver ranking
        if available_drivers:
            task = Task(
                description=f"""
                Rank these available drivers for ride assignment:
                {json.dumps(available_drivers[:5], indent=2)}
                
                Consider these factors:
                1. Distance to pickup (closer is better)
                2. Driver rating (higher is better)
                3. Number of completed trips (experience matters)
                4. Vehicle type and condition
                
                Return the driver_id of the BEST choice and brief reasoning.
                Format: RECOMMENDED: driver_id_here
                Reason: [brief explanation]
                """,
                agent=self.agent,
                expected_output="Best driver recommendation with reasoning"
            )
            
            crew = Crew(agents=[self.agent], tasks=[task], verbose=False)
            recommendation = crew.kickoff()
            
            return {
                "available_drivers": available_drivers[:3],
                "recommendation": str(recommendation),
                "total_found": len(available_drivers)
            }
        
        return {
            "available_drivers": [], 
            "total_found": 0,
            "message": "No drivers available in the specified radius"
        }
        
    def calculate_distance(self, loc1: Dict, loc2: Dict) -> float:
        """Calculate distance between two locations using Haversine formula"""
        R = 6371  # Earth's radius in kilometers
        
        lat1, lng1 = math.radians(loc1["lat"]), math.radians(loc1["lng"])
        lat2, lng2 = math.radians(loc2["lat"]), math.radians(loc2["lng"])
        
        dlat = lat2 - lat1
        dlng = lng2 - lng1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    async def update_driver_availability(self, driver_id: str, available: bool) -> Dict:
        if driver_id in self.drivers_db:
            self.drivers_db[driver_id]["available"] = available
            return {"status": "updated", "driver_id": driver_id, "available": available}
        return {"status": "not_found"}