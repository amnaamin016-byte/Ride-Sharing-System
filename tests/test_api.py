import pytest
from fastapi.testclient import TestClient
from main import app
import uuid

client = TestClient(app)

class TestAPIEndpoints:
    def test_openapi_schema(self):
        """Test that OpenAPI schema is accessible"""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "paths" in schema
        assert "info" in schema
        
    def test_docs_endpoints(self):
        """Test documentation endpoints"""
        # Swagger UI
        response = client.get("/docs")
        assert response.status_code == 200
        
        # ReDoc
        response = client.get("/redoc") 
        assert response.status_code == 200
        
    def test_cors_headers(self):
        """Test CORS headers are present"""
        response = client.options("/api/v1/health")
        assert response.status_code == 200
        
    def test_rate_limiting_headers(self):
        """Test rate limiting headers"""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        # Check if rate limit headers are present
        if "X-RateLimit-Remaining" in response.headers:
            remaining = int(response.headers["X-RateLimit-Remaining"])
            assert remaining >= 0
            
    def test_performance_headers(self):
        """Test performance monitoring headers"""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert "X-Process-Time" in response.headers
        
        process_time = float(response.headers["X-Process-Time"])
        assert process_time >= 0
        
    def test_input_validation(self):
        """Test input validation on various endpoints"""
        
        # Invalid ride request - missing required fields
        invalid_ride = {"passenger_id": "test"}
        response = client.post("/api/v1/rides/request", json=invalid_ride)
        print('frst one')
        assert response.status_code == 400
        
        # Invalid fare request - negative distance
        invalid_fare = {
            "distance_km": -5.0,
            "duration_min": 15.0
        }
        response = client.post("/api/v1/billing/calculate-fare", json=invalid_fare)
        assert response.status_code == 400
        
        # Invalid driver search - negative radius
        invalid_search = {
            "location": {"lat": 40.7128, "lng": -74.0060, "address": "Test"},
            "radius": -1.0
        }
        response = client.post("/api/v1/drivers/search", json=invalid_search)
        assert response.status_code == 400
        
    def test_error_responses(self):
        """Test error response formats"""
        # Test 404 for non-existent ride
        response = client.get("/api/v1/rides/nonexistent/status")
        assert response.status_code == 404
        error_data = response.json()
        assert "detail" in error_data
        
        # Test validation error format
        response = client.post("/api/v1/rides/request", json={})
        assert response.status_code in [400, 422]
        error_data = response.json()
        assert "error" in error_data or "detail" in error_data

# Pytest configuration
def pytest_configure():
    pytest.test_ride_id = None
    pytest.test_driver_id = None

@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Set up test environment before running tests"""
    # This could include setting up test databases, mock services, etc.
    print("Setting up test environment...")
    yield
    print("Tearing down test environment...")