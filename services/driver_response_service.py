from agents.dispatch_agent import DispatchAgent
from services.status_service import RideStatusService
from typing import Dict, List

class DriverResponseService:
    def __init__(self):
        self.dispatch_agent = DispatchAgent()
        self.status_service = RideStatusService()
        
    async def handle_driver_response(self, ride_id: str, driver_id: str, response: str, 
                                   available_drivers: List[Dict] = None) -> Dict:
        if response == "accept":
            return await self.handle_acceptance(ride_id, driver_id)
        elif response == "reject":
            return await self.handle_rejection(ride_id, driver_id, available_drivers or [])
        else:
            return {"status": "invalid_response", "message": "Response must be 'accept' or 'reject'"}
            
    async def handle_acceptance(self, ride_id: str, driver_id: str) -> Dict:
        await self.status_service.update_ride_status(
            ride_id, 
            "driver_assigned", 
            {
                "driver_id": driver_id, 
                "eta": "5-8 minutes",
                "next_step": "driver_en_route"
            }
        )
        
        return {
            "status": "accepted",
            "ride_id": ride_id,
            "driver_id": driver_id,
            "message": "Driver has accepted the ride",
            "next_step": "driver_en_route"
        }
        
    async def handle_rejection(self, ride_id: str, driver_id: str, available_drivers: List[Dict]) -> Dict:
        dispatch_result = await self.dispatch_agent.handle_driver_rejection(
            ride_id, driver_id, available_drivers
        )
        
        await self.status_service.update_ride_status(
            ride_id,
            "seeking_driver", 
            {
                "rejected_by": driver_id, 
                "alternatives_available": len(available_drivers),
                "action_taken": dispatch_result.get("action_plan", "searching")
            }
        )
        
        return dispatch_result