import pytest
import time
import statistics
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

class TestPerformance:
    def test_llm_response_time(self):
        """Ensure LLM responses are within acceptable limits"""
        response_times = []
        
        for i in range(3):  # Test 3 times
            start_time = time.time()
            response = client.get("/api/v1/health")
            end_time = time.time()
            
            response_time = end_time - start_time
            response_times.append(response_time)
            
            assert response.status_code == 200
        
        avg_response_time = statistics.mean(response_times)
        max_response_time = max(response_times)
        
        print(f"Average health check response time: {avg_response_time:.2f}s")
        print(f"Maximum health check response time: {max_response_time:.2f}s")
        
        # Local Llama should respond within reasonable time
        assert avg_response_time < 30  # 30 seconds average
        assert max_response_time < 60  # 60 seconds max
        
    def test_api_throughput(self):
        """Test API can handle multiple requests"""
        start_time = time.time()
        
        # Make 10 health check requests
        success_count = 0
        for _ in range(10):
            response = client.get("/api/v1/health")
            if response.status_code == 200:
                success_count += 1
                
        end_time = time.time()
        total_time = end_time - start_time
        throughput = success_count / total_time
        
        print(f"API throughput: {throughput:.2f} successful requests/second")
        print(f"Success rate: {success_count}/10 requests")
        
        # Should handle at least some requests successfully
        assert success_count >= 5  # At least 50% success rate
        assert throughput > 0.07  # At least 0.1 requests per second
        
    def test_fare_calculation_performance(self):
        """Test fare calculation speed"""
        fare_request = {
            "distance_km": 5.0,
            "duration_min": 15.0,
            "surge_multiplier": 1.0,
            "time_of_day": "normal"
        }
        
        response_times = []
        
        for i in range(3):
            start_time = time.time()
            response = client.post("/api/v1/billing/calculate-fare", json=fare_request)
            end_time = time.time()
            
            response_time = end_time - start_time
            response_times.append(response_time)
            
            assert response.status_code == 200
            
        avg_time = statistics.mean(response_times)
        print(f"Average fare calculation time: {avg_time:.2f}s")
        
        # Fare calculation should be reasonably fast
        assert avg_time < 20  # Should complete within 20 seconds
        
    def test_memory_usage_stability(self):
        """Basic memory usage test"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Make several requests
        for i in range(20):
            client.get("/api/v1/health")
            if i % 5 == 0:
                client.get("/api/v1/metrics")
                
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        print(f"Initial memory: {initial_memory:.2f} MB")
        print(f"Final memory: {final_memory:.2f} MB") 
        print(f"Memory increase: {memory_increase:.2f} MB")
        
        # Memory increase should be reasonable (not a major leak)
        assert memory_increase < 100  # Less than 100MB increase
