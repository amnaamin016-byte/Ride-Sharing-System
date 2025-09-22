from crewai import Agent, Task, Crew
from config.llm_config import get_local_llm
import json
import uuid
from typing import Dict, List
from datetime import datetime

class DispatchAgent:
    def __init__(self):
        self.llm = get_local_llm()
        self.agent = Agent(
            role="Dispatch Coordinator", 
            goal="Optimize ride assignments and resolve operational conflicts efficiently",
            backstory="You are a master logistics coordinator with expertise in optimizing multi-variable assignments. You consider driver efficiency, passenger satisfaction, traffic patterns, and system-wide optimization when making decisions.",
            llm=self.llm,
            verbose=True
        )
        self.active_rides = {}  # Track ongoing rides
        
    async def optimize_driver_assignment(self, ride_request, available_drivers: List[Dict]) -> Dict:
        if not available_drivers:
            return {"status": "no_drivers", "selected_driver": None}
            
        task = Task(
            description=f"""
            Optimize driver assignment for this ride request:
            
            Ride Details:
            - Pickup: {ride_request.pickup_location.address}
            - Destination: {ride_request.destination.address}  
            - Request time: {ride_request.created_at}
            - Ride ID: {ride_request.id}
            
            Available Drivers:
            {json.dumps(available_drivers[:5], indent=2)}
            
            Optimization Criteria:
            1. Distance to pickup (weight: 40%) - closer is better
            2. Driver rating (weight: 30%) - higher rating preferred
            3. Driver experience/trips completed (weight: 20%)
            4. Vehicle suitability (weight: 10%)
            
            Return the driver_id of the OPTIMAL choice with detailed reasoning.
            Format: SELECTED: driver_id_here
            Reasoning: [detailed explanation of choice]
            """,
            agent=self.agent,
            expected_output="Driver selection with detailed reasoning"
        )
        
        crew = Crew(agents=[self.agent], tasks=[task], verbose=False)
        result = str(crew.kickoff())
        
        # Parse LLM response
        selected_driver = None
        reasoning = result
        
        try:
            if "SELECTED:" in result:
                lines = result.split('\n')
                for line in lines:
                    if "SELECTED:" in line:
                        driver_id = line.split("SELECTED:")[1].strip()
                        selected_driver = next(
                            (d for d in available_drivers if d.get("driver_id") == driver_id), 
                            available_drivers[0]  # Fallback to first driver
                        )
                        break
            else:
                selected_driver = available_drivers[0]  # Fallback
        except:
            selected_driver = available_drivers[0]
            
        # Store ride assignment
        self.active_rides[ride_request.id] = {
            "ride_id": ride_request.id,
            "driver_id": selected_driver["driver_id"],
            "status": "assigned",
            "assignment_time": str(datetime.now()),
            "reasoning": reasoning
        }
            
        return {
            "status": "optimized",
            "selected_driver": selected_driver,
            "reasoning": reasoning,
            "alternatives": available_drivers[1:3],
            "confidence_score": self._calculate_confidence_score(selected_driver, available_drivers)
        }
        
    async def handle_cancellation(self, ride_id: str, reason: str, cancelled_by: str) -> Dict:
        if ride_id not in self.active_rides:
            return {"status": "ride_not_found"}
            
        ride_info = self.active_rides[ride_id]
        
        task = Task(
            description=f"""
            Handle ride cancellation decision:
            - Ride ID: {ride_id}
            - Cancelled by: {cancelled_by} (passenger/driver/system)
            - Reason: {reason}
            - Current status: {ride_info.get('status', 'unknown')}
            - Time since assignment: Calculate from {ride_info.get('assignment_time', 'unknown')}
            
            Decision factors to consider:
            1. Should we charge a cancellation fee?
            2. What compensation (if any) is needed for driver/passenger?
            3. Should we reassign the driver immediately to another ride?
            4. Are there any policy violations?
            
            Return your decision with clear reasoning.
            Format: DECISION: [fee/no_fee] [compensation_needed/none] [driver_available/driver_busy]
            Reasoning: [explanation]
            """,
            agent=self.agent,
            expected_output="Cancellation handling decision with reasoning"
        )
        
        crew = Crew(agents=[self.agent], tasks=[task], verbose=False)
        decision = crew.kickoff()
        
        # Update ride status
        self.active_rides[ride_id]["status"] = "cancelled"
        self.active_rides[ride_id]["cancellation_reason"] = reason
        self.active_rides[ride_id]["cancelled_by"] = cancelled_by
        
        # Parse decision
        decision_str = str(decision)
        charge_fee = "fee" in decision_str.lower() and "no_fee" not in decision_str.lower()
        
        return {
            "status": "cancelled",
            "ride_id": ride_id,
            "decision": decision_str,
            "charge_fee": charge_fee,
            "refund_eligible": not charge_fee,
            "driver_available": True
        }
        
    async def handle_driver_rejection(self, ride_id: str, driver_id: str, 
                                    available_drivers: List[Dict]) -> Dict:
        task = Task(
            description=f"""
            Driver {driver_id} rejected ride {ride_id}.
            
            Situation:
            - Remaining available drivers: {len(available_drivers)}
            - Passenger is waiting for assignment
            
            Action options:
            1. Assign to next best driver automatically
            2. Re-search for more drivers in wider radius
            3. Notify passenger of delay and expected wait time
            4. Offer compensation for inconvenience
            
            Consider: passenger waiting time, driver pool size, system efficiency
            
            Return action plan with timeline.
            Format: ACTION: [assign_next/search_more/notify_delay]
            Timeline: [immediate/2-3min/5-10min]
            """,
            agent=self.agent,
            expected_output="Driver rejection response plan with timeline"
        )
        
        crew = Crew(agents=[self.agent], tasks=[task], verbose=False)
        action_plan = crew.kickoff()
        
        return {
            "status": "driver_rejected", 
            "rejected_driver": driver_id,
            "action_plan": str(action_plan),
            "next_drivers": available_drivers[:2],
            "estimated_delay": self._extract_timeline(str(action_plan))
        }
    
    def _calculate_confidence_score(self, selected_driver: Dict, all_drivers: List[Dict]) -> float:
        # Simple confidence calculation based on driver metrics
        distance_score = max(0, (5 - selected_driver.get("distance_km", 5)) / 5)
        rating_score = selected_driver.get("rating", 4.0) / 5.0
        experience_score = min(1.0, selected_driver.get("trips_completed", 0) / 100)
        
        return round((distance_score * 0.4 + rating_score * 0.4 + experience_score * 0.2), 2)
    
    def _extract_timeline(self, action_plan: str) -> str:
        if "immediate" in action_plan.lower():
            return "0-1 minutes"
        elif "2-3" in action_plan.lower():
            return "2-3 minutes"  
        elif "5-10" in action_plan.lower():
            return "5-10 minutes"
        else:
            return "2-5 minutes"