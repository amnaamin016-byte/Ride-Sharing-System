from agents.passenger_agent import PassengerAgent
from agents.driver_agent import DriverAgent
from agents.billing_agent import BillingAgent
from agents.dispatch_agent import DispatchAgent
from models.data_models import RideRequest, Location
import math
from datetime import datetime

class RideOrchestrator:
    def __init__(self):
        self.passenger_agent = PassengerAgent()
        self.driver_agent = DriverAgent() 
        self.billing_agent = BillingAgent()
        self.dispatch_agent = DispatchAgent()
        
    async def process_ride_request(self, ride_request: RideRequest) -> dict:
        try:
            # Step 1: Validate ride request through passenger agent
            print(f"Processing ride request: {ride_request.id}")
            validation_result = await self.passenger_agent.request_ride(ride_request)
            
            if validation_result.get("status") == "invalid":
                return validation_result
            
            # Step 2: Find available drivers
            drivers_response = await self.driver_agent.find_nearby_drivers(
                ride_request.pickup_location, radius=5.0
            )
            
            if drivers_response["total_found"] == 0:
                return {
                    "status": "no_drivers_available",
                    "message": "No drivers available in your area",
                    "ride_id": ride_request.id
                }
                
            # Step 3: Get dispatch optimization
            available_drivers = drivers_response["available_drivers"]
            dispatch_result = await self.dispatch_agent.optimize_driver_assignment(
                ride_request, available_drivers
            )
            
            if dispatch_result["status"] != "optimized":
                return dispatch_result
                
            # Step 4: Calculate estimated fare
            estimated_distance = self.calculate_distance(
                ride_request.pickup_location, 
                ride_request.destination
            )
            
            # Estimate duration (assume 30 km/h average speed in city)
            estimated_duration = (estimated_distance / 30) * 60  # Convert to minutes
            
            # Get current time context for pricing
            current_hour = datetime.now().hour
            time_context = "peak" if current_hour in [7, 8, 9, 17, 18, 19] else "normal"
            surge_multiplier = 1.3 if time_context == "peak" else 1.0
            
            fare_details = await self.billing_agent.calculate_fare(
                estimated_distance, 
                estimated_duration,
                surge_multiplier=surge_multiplier,
                time_of_day=time_context
            )
            
            # Step 5: Prepare comprehensive response
            selected_driver = dispatch_result["selected_driver"]
            
            return {
                "status": "matched",
                "ride_id": ride_request.id,
                "selected_driver": selected_driver,
                "alternative_drivers": dispatch_result.get("alternatives", []),
                "dispatch_reasoning": dispatch_result.get("reasoning", ""),
                "confidence_score": dispatch_result.get("confidence_score", 0.8),
                "fare_estimate": fare_details,
                "trip_estimates": {
                    "pickup_eta": f"{selected_driver['distance_km'] * 2:.0f} minutes",
                    "trip_duration": f"{estimated_duration:.0f} minutes",
                    "total_distance": f"{estimated_distance:.1f} km"
                },
                "next_steps": [
                    "Driver will be notified",
                    "Await driver acceptance", 
                    "Driver will head to pickup location"
                ]
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to process ride request: {str(e)}",
                "ride_id": ride_request.id
            }
            
    def calculate_distance(self, loc1: Location, loc2: Location) -> float:
        """Calculate distance between two locations using Haversine formula"""
        R = 6371  # Earth's radius in kilometers
        
        lat1, lng1 = math.radians(loc1.lat), math.radians(loc1.lng)
        lat2, lng2 = math.radians(loc2.lat), math.radians(loc2.lng)
        
        dlat = lat2 - lat1
        dlng = lng2 - lng1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c