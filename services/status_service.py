from typing import Dict, List
from datetime import datetime
import json

class RideStatusService:
    def __init__(self):
        self.ride_statuses = {}
        self.status_history = {}
        
    async def update_ride_status(self, ride_id: str, new_status: str, details: Dict = None):
        
        timestamp = datetime.now().isoformat()
        
        status_update = {
            "status": new_status,
            "timestamp": timestamp,
            "details": details or {}
        }
        
        # Update current status
        self.ride_statuses[ride_id] = status_update
        
        # Add to history
        if ride_id not in self.status_history:
            self.status_history[ride_id] = []
        
        self.status_history[ride_id].append(status_update)
        
        return status_update
        
    async def get_ride_status(self, ride_id: str):
        return self.ride_statuses.get(ride_id, {"status": "not_found"})
        
    async def get_ride_history(self, ride_id: str):
        return self.status_history.get(ride_id, [])
    

    
    def get_all_active_rides(self) -> Dict:
        return {
            ride_id: status for ride_id, status in self.ride_statuses.items()
            if status.get("status") not in ["completed", "cancelled"]
        }