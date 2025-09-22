from fastapi import FastAPI, HTTPException, BackgroundTasks, Request, Depends
# from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.middleware.cors import CORSMiddleware

from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import uvicorn
import logging
import time
from datetime import datetime

# Import all components
from agents.passenger_agent import PassengerAgent
from agents.driver_agent import DriverAgent
from agents.billing_agent import BillingAgent
from agents.dispatch_agent import DispatchAgent
from gateway.ride_orchestrator import RideOrchestrator
from services.status_service import RideStatusService
from services.driver_response_service import DriverResponseService
from services.monitoring_service import monitoring
from models.data_models import RideRequest, Location
from models.api_models import DriverSearchRequest, CancellationRequest, FareRequest
from middleware.performance_middleware import PerformanceMiddleware
from middleware.security_middleware import rate_limit_middleware
from utils.retry_handler import async_retry

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Starting Multi-Agent Ride Sharing System")
    print("🦙 Initializing local Llama agents...")
    
    # Verify Ollama is running
    try:
        from config.llm_config import get_local_llm
        test_llm = get_local_llm()
        print("✅ Ollama connection verified")
    except Exception as e:
        print(f"❌ Ollama connection failed: {e}")
        print("Please ensure Ollama is running: ollama serve")
        
    yield
    # Shutdown
    print("🛑 Shutting down system")

app = FastAPI(
    title="Multi-Agent Ride Sharing API",
    description="LLM-powered ride sharing system using CrewAI agents with local Llama models",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
async def root():
    return {"message": "Hello, World!"}

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or specific domains like ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Performance middleware
app.add_middleware(PerformanceMiddleware)

# Rate limiting middleware
app.middleware("http")(rate_limit_middleware)

# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={
            "error": "validation_error",
            "message": "Invalid input data provided",
            "details": str(exc),
            "timestamp": datetime.now().isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error", 
            "message": "An unexpected error occurred",
            "timestamp": datetime.now().isoformat()
        }
    )

# Initialize services
ride_orchestrator = RideOrchestrator()
status_service = RideStatusService()
driver_response_service = DriverResponseService()
driver_agent = DriverAgent()
billing_agent = BillingAgent()

# === RIDE ENDPOINTS ===

@app.post("/api/v1/rides/request", tags=["Rides"])
@async_retry(max_attempts=2, delay=2.0)
async def request_ride(ride_request: RideRequest, background_tasks: BackgroundTasks):
    """Request a new ride with LLM-powered matching and optimization"""
    try:
        # Update status to processing
        await status_service.update_ride_status(ride_request.id, "processing_request")
        
        # Process ride request through orchestrator
        result = await ride_orchestrator.process_ride_request(ride_request)
        print(result)
        
        # Update final status
        final_status = "matched" if result.get("status") == "matched" else "failed"
        background_tasks.add_task(
            status_service.update_ride_status,
            ride_request.id, 
            final_status, 
            result
        )
        
        return result
        
    except Exception as e:
        await status_service.update_ride_status(
            ride_request.id, "error", {"error": str(e)}
        )
        raise HTTPException(status_code=500, detail=f"Error processing ride request: {str(e)}")

@app.get("/api/v1/rides/{ride_id}/status", tags=["Rides"]) 
async def get_ride_status(ride_id: str):
    """Get current ride status"""
    status = await status_service.get_ride_status(ride_id)
    if status.get("status") == "not_found":
        raise HTTPException(status_code=404, detail="Ride not found")
    return status

@app.get("/api/v1/rides/{ride_id}/history", tags=["Rides"])
async def get_ride_history(ride_id: str):
    """Get complete ride status history"""
    history = await status_service.get_ride_history(ride_id)
    if not history:
        raise HTTPException(status_code=404, detail="Ride not found")
    return {"ride_id": ride_id, "history": history}

@app.post("/api/v1/rides/{ride_id}/cancel", tags=["Rides"])
async def cancel_ride(ride_id: str, cancellation_data: CancellationRequest):
    """Cancel a ride with LLM-powered decision making"""
    dispatch_agent = DispatchAgent()
    
    result = await dispatch_agent.handle_cancellation(
        ride_id,
        cancellation_data.reason,
        cancellation_data.cancelled_by
    )
    
    await status_service.update_ride_status(ride_id, "cancelled", result)
    return result

# === DRIVER ENDPOINTS ===

@app.post("/api/v1/drivers/register", tags=["Drivers"])
async def register_driver(driver_data: dict):
    """Register a new driver with LLM validation"""
    return await driver_agent.register_driver(driver_data)

@app.post("/api/v1/drivers/search", tags=["Drivers"])
async def search_drivers(search_request: DriverSearchRequest):
    """Search for available drivers near location"""
    location = Location(**search_request.location)
    return await driver_agent.find_nearby_drivers(location, search_request.radius)

@app.post("/api/v1/drivers/{driver_id}/respond/{ride_id}", tags=["Drivers"])
async def driver_respond_to_ride(driver_id: str, ride_id: str, response_data: dict):
    """Handle driver acceptance/rejection of ride"""
    response = response_data.get("response")  # "accept" or "reject"
    available_drivers = response_data.get("available_drivers", [])
    
    if response not in ["accept", "reject"]:
        raise HTTPException(status_code=400, detail="Response must be 'accept' or 'reject'")
    
    result = await driver_response_service.handle_driver_response(
        ride_id, driver_id, response, available_drivers
    )
    return result

@app.patch("/api/v1/drivers/{driver_id}/location", tags=["Drivers"])
async def update_driver_location(driver_id: str, location_data: dict):
    """Update driver's current location"""
    # Update driver location in the driver agent
    result = await driver_agent.update_driver_availability(driver_id, True)
    return {"status": "location_updated", "driver_id": driver_id, **result}

@app.patch("/api/v1/drivers/{driver_id}/availability", tags=["Drivers"])
async def update_driver_availability(driver_id: str, availability_data: dict):
    """Update driver availability status"""
    available = availability_data.get("available", True)
    return await driver_agent.update_driver_availability(driver_id, available)

# === BILLING ENDPOINTS ===

@app.post("/api/v1/billing/calculate-fare", tags=["Billing"])
async def calculate_fare(fare_request: FareRequest):
    """Calculate fare with LLM-powered dynamic pricing"""
    return await billing_agent.calculate_fare(
        distance_km=fare_request.distance_km,
        duration_min=fare_request.duration_min,
        surge_multiplier=fare_request.surge_multiplier,
        time_of_day=fare_request.time_of_day
    )

@app.post("/api/v1/billing/process-payment", tags=["Billing"])
async def process_payment(payment_data: dict):
    """Process payment for completed ride"""
    ride_id = payment_data.get("ride_id")
    amount = payment_data.get("amount")
    payment_method = payment_data.get("payment_method", "card")
    
    if not all([ride_id, amount]):
        raise HTTPException(status_code=400, detail="ride_id and amount are required")
    
    return await billing_agent.process_payment(ride_id, amount, payment_method)

# === SYSTEM ENDPOINTS ===

@app.get("/api/v1/health",  tags=["System"])
@app.options("/api/v1/health", tags=["System"])
async def health_check():
    """System health check including LLM status"""
    try:
        from config.llm_config import get_local_llm
        from crewai import Agent, Task, Crew
        
        llm = get_local_llm()
        
        # Quick LLM test
        start_time = time.time()
        test_agent = Agent(
            role="Health Check Agent",
            goal="Test system health",
            backstory="I verify if the LLM system is working correctly",
            llm=llm
        )
        
        test_task = Task(
            description="Respond with exactly 'SYSTEM_HEALTHY' if working correctly",
            agent=test_agent,
            expected_output="SYSTEM_HEALTHY"
        )
        
        crew = Crew(agents=[test_agent], tasks=[test_task], verbose=False)
        result = crew.kickoff()
        llm_response_time = time.time() - start_time
        
        llm_status = "healthy" if "HEALTHY" in str(result).upper() else "degraded"
        
        return {
            "status": "healthy",
            "llm_status": llm_status,
            "llm_response_time": round(llm_response_time, 2),
            "version": "1.0.0",
            "agents": ["passenger", "driver", "billing", "dispatch"],
            "uptime": str(datetime.now() - app.state.start_time) if hasattr(app.state, 'start_time') else "unknown"
        }
    except Exception as e:
        return {
            "status": "degraded", 
            "llm_status": "offline",
            "error": str(e),
            "message": "Please ensure Ollama is running: ollama serve"
        }

@app.get("/api/v1/metrics", tags=["System"])
async def get_metrics():
    """Get comprehensive system metrics"""
    metrics = monitoring.get_metrics_summary()
    
    # Add real-time data
    active_rides = status_service.get_all_active_rides()
    metrics.update({
        "active_rides": len(active_rides),
        "total_requests_processed": len(status_service.status_history),
        "llm_model": "ollama/llama3",
        "timestamp": datetime.now().isoformat()
    })
    
    return metrics

@app.get("/api/v1/status/all", tags=["System"])
async def get_all_ride_statuses():
    """Get all active ride statuses (admin endpoint)"""
    return status_service.get_all_active_rides()

# === DEMO ENDPOINTS ===

@app.post("/api/v1/demo/setup", tags=["Demo"])
async def setup_demo_data():
    """Set up demo drivers and data for testing"""
    demo_drivers = [
        {
            "name": "Alex Johnson",
            "vehicle": "Tesla Model 3 2022",  
            "license": "NY123456789",
            "location": {"lat": 40.7128, "lng": -74.0060}
        },
        {
            "name": "Maria Garcia",
            "vehicle": "Toyota Prius 2021",
            "license": "CA987654321", 
            "location": {"lat": 40.7200, "lng": -74.0100}
        },
        {
            "name": "David Chen",
            "vehicle": "Honda Civic 2020",
            "license": "TX555666777",
            "location": {"lat": 40.7050, "lng": -74.0000}
        }
    ]
    
    registered_drivers = []
    for driver_data in demo_drivers:
        result = await driver_agent.register_driver(driver_data)
        registered_drivers.append(result)
    
    return {
        "message": "Demo data setup complete",
        "drivers_registered": len([d for d in registered_drivers if d.get("status") == "registered"]),
        "drivers": registered_drivers
    }

# Set startup time
@app.on_event("startup")
async def set_startup_time():
    app.state.start_time = datetime.now()

if __name__ == "__main__":
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True,
        log_level="info"
    )