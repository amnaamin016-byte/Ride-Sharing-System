from crewai import Agent, Task, Crew
from config.llm_config import get_local_llm
import json, uuid
from typing import Dict

class BillingAgent:
    def __init__(self):
        self.llm = get_local_llm()
        self.agent = Agent(
            role="Billing Specialist",
            goal="Calculate accurate and fair fares with dynamic pricing optimization",
            backstory="You are a financial expert specializing in ride-sharing pricing models. You analyze trips, apply dynamic pricing rules, consider market conditions, and ensure fair billing for all parties.",
            llm=self.llm,
            verbose=True
        )
        
    async def calculate_fare(self, distance_km: float, duration_min: float, 
                           surge_multiplier: float = 1.0, time_of_day: str = "normal") -> Dict:
        # Base pricing structure
        base_fare = 2.50
        per_km_rate = 1.20
        per_minute_rate = 0.35
        
        # Calculate preliminary fare
        preliminary_fare = (base_fare + (distance_km * per_km_rate) + 
                          (duration_min * per_minute_rate)) * surge_multiplier
        
        # LLM-powered dynamic pricing validation and optimization
        task = Task(
            description=f"""
            Review and optimize this fare calculation for a ride-sharing trip:
            
            Trip Details:
            - Distance: {distance_km} km
            - Duration: {duration_min} minutes  
            - Time of day: {time_of_day}
            - Current surge multiplier: {surge_multiplier}x
            
            Base Calculation:
            - Base fare: ${base_fare}
            - Distance charge: ${distance_km * per_km_rate:.2f}
            - Time charge: ${duration_min * per_minute_rate:.2f}
            - Preliminary total: ${preliminary_fare:.2f}
            
            Consider:
            1. Is this fare reasonable for the distance/time?
            2. Should any adjustments be made for time of day?
            3. Is the surge multiplier appropriate for current conditions?
            4. Are there any market factors to consider?
            
            Return 'APPROVED' if fair, or 'ADJUST $XX.XX' with new total if changes needed.
            Provide brief reasoning for your decision.
            """,
            agent=self.agent,
            expected_output="APPROVED or ADJUST with new fare amount and reasoning"
        )
        
        crew = Crew(agents=[self.agent], tasks=[task], verbose=False)
        result = str(crew.kickoff())
        
        # Process LLM recommendation
        final_fare = preliminary_fare
        adjustment_reason = "Standard pricing applied"
        
        if "ADJUST" in result.upper():
            try:
                # Extract adjusted fare from LLM response
                import re
                fare_match = re.search(r'\$(\d+\.?\d*)', result)
                if fare_match:
                    adjusted_fare = float(fare_match.group(1))
                    if adjusted_fare > 0:  # Sanity check
                        final_fare = adjusted_fare
                        adjustment_reason = "LLM-optimized pricing"
            except:
                pass  # Fall back to preliminary fare
        
        return {
            "base_fare": base_fare,
            "distance_charge": round(distance_km * per_km_rate, 2),
            "time_charge": round(duration_min * per_minute_rate, 2),
            "surge_multiplier": surge_multiplier,
            "preliminary_total": round(preliminary_fare, 2),
            "final_total": round(final_fare, 2),
            "adjustment_reason": adjustment_reason,
            "llm_recommendation": result,
            "trip_details": {
                "distance_km": distance_km,
                "duration_min": duration_min,
                "time_of_day": time_of_day
            }
        }
    
    async def process_payment(self, ride_id: str, amount: float, payment_method: str = "card") -> Dict:
        # Simulate payment processing with LLM validation
        task = Task(
            description=f"""
            Process payment for ride {ride_id}:
            - Amount: ${amount}
            - Payment method: {payment_method}
            
            Validate:
            1. Is the amount reasonable (between $2 and $200)?
            2. Is the payment method supported?
            
            Return 'SUCCESS' if valid, 'FAILED' with reason if not.
            """,
            agent=self.agent,
            expected_output="SUCCESS or FAILED with reason"
        )
        
        crew = Crew(agents=[self.agent], tasks=[task], verbose=False)
        result = crew.kickoff()
        
        if "SUCCESS" in str(result).upper():
            return {
                "status": "success",
                "transaction_id": f"txn_{ride_id}_{uuid.uuid4().hex[:8]}",
                "amount": amount,
                "payment_method": payment_method
            }
        else:
            return {
                "status": "failed",
                "reason": str(result),
                "amount": amount
            }