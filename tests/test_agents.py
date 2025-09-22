import pytest
import asyncio
from agents.passenger_agent import PassengerAgent
from agents.driver_agent import DriverAgent
from agents.billing_agent import BillingAgent
from agents.dispatch_agent import DispatchAgent
from models.data_models import RideRequest, Location, Driver
import datetime
import uuid

class TestPassengerAgent:
    @pytest.fixture
    def passenger_agent(self):
        return PassengerAgent()

    @pytest.fixture
    def sample_ride_request(self):
        return RideRequest(
            passenger_id="test_user_123",
            pickup_location=Location(lat=40.7128, lng=-74.0060, address="Manhattan, NYC"),
            destination=Location(lat=40.7589, lng=-73.9851, address="Times Square, NYC")
        )

    def test_passenger_agent_initialization(self, passenger_agent):
        assert passenger_agent.agent.role == "Passenger Service Manager"
        assert passenger_agent.llm is not None

    @pytest.mark.asyncio
    async def test_ride_request_validation(self, passenger_agent, sample_ride_request):
        # Mock the find_available_drivers method to avoid HTTP calls in tests
        async def mock_find_drivers(request):
            return {"status": "success", "drivers": []}
        
        passenger_agent.find_available_drivers = mock_find_drivers
        
        result = await passenger_agent.request_ride(sample_ride_request)
        assert result is not None
        assert "status" in result

class TestDriverAgent:
    @pytest.fixture
    def driver_agent(self):
        return DriverAgent()

    @pytest.fixture
    def sample_driver_data(self):
        return {
            "name": "Test Driver",
            "vehicle": "Toyota Camry 2020",
            "license": "TEST123456",
            "location": {"lat": 40.7128, "lng": -74.0060}
        }

    def test_driver_agent_initialization(self, driver_agent):
        assert driver_agent.agent.role == "Driver Coordinator"
        assert len(driver_agent.drivers_db) == 0

    @pytest.mark.asyncio
    async def test_driver_registration(self, driver_agent, sample_driver_data):
        result = await driver_agent.register_driver(sample_driver_data)
        assert result["status"] in ["registered", "rejected"]
        
        if result["status"] == "registered":
            assert "driver_id" in result
            assert len(driver_agent.drivers_db) == 1

    @pytest.mark.asyncio
    async def test_driver_search(self, driver_agent, sample_driver_data):
        # First register a driver
        await driver_agent.register_driver(sample_driver_data)
        
        # Search for drivers
        location = Location(lat=40.7128, lng=-74.0060, address="Test Location")
        result = await driver_agent.find_nearby_drivers(location, radius=10.0)
        
        assert "available_drivers" in result
        assert "total_found" in result

class TestBillingAgent:
    @pytest.fixture
    def billing_agent(self):
        return BillingAgent()

    def test_billing_agent_initialization(self, billing_agent):
        assert billing_agent.agent.role == "Billing Specialist"

    @pytest.mark.asyncio
    async def test_fare_calculation(self, billing_agent):
        result = await billing_agent.calculate_fare(
            distance_km=5.0,
            duration_min=15.0,
            surge_multiplier=1.0,
            time_of_day="normal"
        )
        
        assert "final_total" in result
        assert result["final_total"] > 0
        assert "base_fare" in result
        assert "distance_charge" in result
        assert "time_charge" in result

    @pytest.mark.asyncio
    async def test_payment_processing(self, billing_agent):
        result = await billing_agent.process_payment("test_ride_123", 25.50, "card")
        assert result["status"] in ["success", "failed"]

class TestDispatchAgent:
    @pytest.fixture
    def dispatch_agent(self):
        return DispatchAgent()

    @pytest.fixture
    def sample_drivers(self):
        return [
            {"driver_id": "d1", "name": "John", "rating": 4.8, "distance_km": 1.2, "trips_completed": 150},
            {"driver_id": "d2", "name": "Jane", "rating": 4.5, "distance_km": 2.1, "trips_completed": 89},
            {"driver_id": "d3", "name": "Bob", "rating": 4.9, "distance_km": 1.8, "trips_completed": 203}
        ]

    @pytest.fixture
    def sample_ride_request(self):
        return RideRequest(
            passenger_id="test_passenger",
            pickup_location=Location(lat=40.7128, lng=-74.0060, address="Manhattan, NYC"),
            destination=Location(lat=40.7589, lng=-73.9851, address="Times Square, NYC")
        )

    def test_dispatch_agent_initialization(self, dispatch_agent):
        assert dispatch_agent.agent.role == "Dispatch Coordinator"
        assert len(dispatch_agent.active_rides) == 0

    @pytest.mark.asyncio
    async def test_driver_optimization(self, dispatch_agent, sample_drivers, sample_ride_request):
        result = await dispatch_agent.optimize_driver_assignment(sample_ride_request, sample_drivers)
        assert result["status"] == "optimized"
        assert result["selected_driver"] is not None
        assert "reasoning" in result

    @pytest.mark.asyncio
    async def test_cancellation_handling(self, dispatch_agent):
        # First add a ride to active rides
        dispatch_agent.active_rides["test_ride"] = {"status": "assigned"}
        
        result = await dispatch_agent.handle_cancellation("test_ride", "passenger_request", "passenger")
        assert result["status"] == "cancelled"

    @pytest.mark.asyncio
    async def test_driver_rejection_handling(self, dispatch_agent, sample_drivers):
        result = await dispatch_agent.handle_driver_rejection("test_ride", "d1", sample_drivers[1:])
        assert result["status"] == "driver_rejected"
        assert "action_plan" in result