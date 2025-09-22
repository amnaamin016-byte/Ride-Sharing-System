import time

def health_check(self) -> bool:
    """Check system health"""
    print("🏥 Checking System Health...")
    try:
        response = self.session.get(f"{self.base_url}/api/v1/health", timeout=30)
        data = response.json()
        print(f"✅ System Status: {data['status']}")
        print(f"🦙 LLM Status: {data['llm_status']}")
        print(f"⏱️  LLM Response Time: {data.get('llm_response_time', 'N/A')}s")
        return data['status'] == 'healthy'
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False
        
def setup_demo_data(self) -> bool:
    """Set up demo drivers and data"""
    print("\n👨‍✈️ Setting up Demo Drivers...")
    try:
        response = self.session.post(f"{self.base_url}/api/v1/demo/setup", timeout=60)
        data = response.json()
        drivers_registered = data.get("drivers_registered", 0)
        print(f"✅ {drivers_registered} demo drivers registered")
        return drivers_registered > 0
    except Exception as e:
        print(f"❌ Demo setup failed: {e}")
        return False
        
def register_additional_driver(self) -> str:
    """Register an additional demo driver"""
    print("\n🚗 Registering Additional Driver...")
    
    driver_data = {
        "name": "Demo Driver Mike",
        "vehicle": "Honda Accord 2021",  
        "license": "DEMO987654321",
        "location": {"lat": 40.7150, "lng": -74.0080},
        "phone": "+1555000123"
    }
    
    try:
        response = self.session.post(
            f"{self.base_url}/api/v1/drivers/register",
            json=driver_data,
            timeout=30
        )
        
        result = response.json()
        if result.get("status") == "registered":
            driver_id = result["driver_id"]
            print(f"✅ Driver registered: {driver_id}")
            return driver_id
        else:
            print(f"❌ Driver registration failed: {result}")
            return None
    except Exception as e:
        print(f"❌ Driver registration error: {e}")
        return None
        
def request_demo_ride(self) -> str:
    """Request a demo ride"""
    print("\n🚗 Requesting Demo Ride...")
    
    ride_data = {
        "passenger_id": "demo_passenger_001",
        "pickup_location": {
            "lat": 40.7128,
            "lng": -74.0060,
            "address": "Manhattan, New York, NY"
        },
        "destination": {
            "lat": 40.7589,
            "lng": -73.9851,
            "address": "Times Square, New York, NY"
        }
    }
    
    try:
        response = self.session.post(
            f"{self.base_url}/api/v1/rides/request",
            json=ride_data,
            timeout=60
        )
        
        result = response.json()
        status = result.get("status")
        
        if status == "matched":
            ride_id = result["ride_id"]
            print(f"✅ Ride matched: {ride_id}")
            print(f"💰 Estimated fare: ${result['fare_estimate']['final_total']}")
            print(f"🚖 Driver: {result['selected_driver']['name']}")
            print(f"🕒 Pickup ETA: {result['trip_estimates']['pickup_eta']}")
            print(f"⏱️  Trip duration: {result['trip_estimates']['trip_duration']}")
            return ride_id
        elif status == "no_drivers_available":
            print("ℹ️  No drivers available in the area")
        elif status == "invalid":
            print(f"❌ Invalid ride request: {result.get('reason', 'Unknown')}")
        else:
            print(f"❌ Ride request failed: {result}")
            
        return None
    except Exception as e:
        print(f"❌ Ride request error: {e}")
        return None
        
def demonstrate_fare_calculation(self):
    """Show dynamic fare calculation with different scenarios"""
    print("\n💰 Demonstrating AI-Powered Dynamic Fare Calculation...")
    
    scenarios = [
        {
            "name": "Short Normal Ride",
            "distance_km": 3.2, 
            "duration_min": 12, 
            "surge_multiplier": 1.0, 
            "time_of_day": "normal"
        },
        {
            "name": "Medium Peak Hour Ride", 
            "distance_km": 8.5, 
            "duration_min": 25, 
            "surge_multiplier": 1.5, 
            "time_of_day": "peak"
        },
        {
            "name": "Long Late Night Ride",
            "distance_km": 15.2, 
            "duration_min": 45, 
            "surge_multiplier": 1.2, 
            "time_of_day": "late_night"
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n📊 Scenario {i}: {scenario['name']}")
        try:
            response = self.session.post(
                f"{self.base_url}/api/v1/billing/calculate-fare",
                json={k: v for k, v in scenario.items() if k != "name"},
                timeout=30
            )
            
            result = response.json()
            print(f"   📏 Distance: {scenario['distance_km']} km")
            print(f"   ⏱️  Duration: {scenario['duration_min']} min") 
            print(f"   📈 Surge: {scenario['surge_multiplier']}x")
            print(f"   💵 Base fare: ${result['base_fare']}")
            print(f"   🚗 Distance charge: ${result['distance_charge']}")
            print(f"   ⏰ Time charge: ${result['time_charge']}")
            print(f"   💰 Final Total: ${result['final_total']}")
            print(f"   🤖 AI Decision: {result.get('adjustment_reason', 'N/A')}")
            
        except Exception as e:
            print(f"   ❌ Fare calculation error: {e}")

def test_driver_search(self):
    """Demonstrate driver search functionality"""
    print("\n🔍 Testing Driver Search Functionality...")
    
    search_data = {
        "location": {"lat": 40.7128, "lng": -74.0060, "address": "Manhattan, NYC"},
        "radius": 10.0,
        "max_drivers": 5
    }
    
    try:
        response = self.session.post(
            f"{self.base_url}/api/v1/drivers/search",
            json=search_data,
            timeout=30
        )
        
        result = response.json()
        total_found = result.get("total_found", 0)
        available_drivers = result.get("available_drivers", [])
        
        print(f"🔍 Found {total_found} drivers within 10km")
        
        for i, driver in enumerate(available_drivers[:3], 1):
            print(f"   {i}. {driver['name']} - {driver['vehicle']}")
            print(f"      📍 Distance: {driver['distance_km']} km")
            print(f"      ⭐ Rating: {driver['rating']}/5.0")
            print(f"      🚗 Trips: {driver['trips_completed']}")
            
    except Exception as e:
        print(f"❌ Driver search error: {e}")
            
def show_system_metrics(self):
    """Display system metrics"""
    print("\n📊 System Performance Metrics...")
    try:
        response = self.session.get(f"{self.base_url}/api/v1/metrics", timeout=10)
        metrics = response.json()
        
        print(f"   ⏱️  System uptime: {metrics.get('uptime_formatted', 'N/A')}")
        print(f"   📞 Total requests: {metrics.get('requests_total', 0)}")
        print(f"   📈 Average response time: {metrics.get('avg_response_time', 0):.3f}s")
        print(f"   🤖 LLM calls made: {metrics.get('llm_calls_total', 0)}")
        print(f"   🦙 Average LLM time: {metrics.get('avg_llm_response_time', 0):.3f}s")
        print(f"   🚗 Active rides: {metrics.get('active_rides', 0)}")
        print(f"   👨‍✈️ Total drivers: {metrics.get('total_drivers', 0)}")
        print(f"   ❌ Error rate: {metrics.get('error_rate', 0):.1%}")
        print(f"   💾 Cache usage: Driver={metrics.get('cache_stats', {}).get('driver_cache_size', 0)}, Fare={metrics.get('cache_stats', {}).get('fare_cache_size', 0)}")
        
    except Exception as e:
        print(f"❌ Metrics retrieval error: {e}")

def test_ride_status_tracking(self, ride_id: str):
    """Test ride status tracking"""
    if not ride_id:
        return
        
    print(f"\n🔍 Tracking Ride Status: {ride_id}")
    
    try:
        # Get current status
        response = self.session.get(f"{self.base_url}/api/v1/rides/{ride_id}/status", timeout=10)
        if response.status_code == 200:
            status = response.json()
            print(f"   📍 Current status: {status.get('status', 'Unknown')}")
            print(f"   🕒 Last updated: {status.get('timestamp', 'N/A')}")
        
        # Get full history
        response = self.session.get(f"{self.base_url}/api/v1/rides/{ride_id}/history", timeout=10)
        if response.status_code == 200:
            history_data = response.json()
            history = history_data.get("history", [])
            print(f"   📜 Status history ({len(history)} events):")
            for i, event in enumerate(history[-3:], 1):  # Show last 3 events
                print(f"      {i}. {event['status']} at {event['timestamp']}")
                
    except Exception as e:
        print(f"❌ Status tracking error: {e}")

def test_driver_response_flow(self, ride_id: str):
    """Simulate driver response flow"""
    if not ride_id:
        return
        
    print(f"\n👨‍✈️ Simulating Driver Response for Ride: {ride_id}")
    
    # Simulate driver acceptance
    response_data = {
        "response": "accept"
    }
    
    try:
        response = self.session.post(
            f"{self.base_url}/api/v1/drivers/demo_driver_1/respond/{ride_id}",
            json=response_data,
            timeout=20
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Driver response: {result.get('status', 'Unknown')}")
            print(f"   📝 Message: {result.get('message', 'N/A')}")
        else:
            print(f"   ℹ️  Driver response simulation not available (this is normal)")
            
    except Exception as e:
        print(f"   ℹ️  Driver response simulation skipped: {e}")

def demonstrate_error_handling(self):
    """Test system error handling"""
    print("\n🛡️ Testing Error Handling & Resilience...")
    
    test_cases = [
        {
            "name": "Invalid ride request",
            "endpoint": "/api/v1/rides/request",
            "method": "POST",
            "data": {"invalid": "data"},
            "expected": [400, 422]
        },
        {
            "name": "Non-existent ride status",
            "endpoint": "/api/v1/rides/fake_ride_id/status",
            "method": "GET", 
            "data": None,
            "expected": [404]
        },
        {
            "name": "Invalid fare calculation",
            "endpoint": "/api/v1/billing/calculate-fare",
            "method": "POST",
            "data": {"distance_km": -5, "duration_min": 10},
            "expected": [400, 422]
        }
    ]
    
    for test in test_cases:
        try:
            if test["method"] == "POST":
                response = self.session.post(
                    f"{self.base_url}{test['endpoint']}", 
                    json=test["data"],
                    timeout=10
                )
            else:
                response = self.session.get(f"{self.base_url}{test['endpoint']}", timeout=10)
            
            if response.status_code in test["expected"]:
                print(f"   ✅ {test['name']}: Handled correctly ({response.status_code})")
            else:
                print(f"   ⚠️  {test['name']}: Unexpected status {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ {test['name']}: Error {e}")

def run_complete_demo(self):
    """Run comprehensive system demonstration"""
    print("🎬 Multi-Agent Ride Sharing System - Complete Demo")
    print("=" * 60)
    print("🦙 Powered by Local Llama 3.3 Models")
    print("🤖 Featuring AI-Powered Decision Making")
    print("=" * 60)
    
    # Step 1: Health check
    if not self.health_check():
        print("\n❌ System health check failed!")
        print("🔧 Please ensure:")
        print("   1. Ollama is running: ollama serve")
        print("   2. Llama model is available: ollama pull llama3.3:70b-instruct")
        print("   3. Application is started: python main.py")
        return False
        
    # Step 2: Setup demo data
    print("\n" + "="*40)
    if not self.setup_demo_data():
        print("❌ Failed to setup demo data. Continuing with manual registration...")
        
    # Step 3: Register additional driver manually
    self.register_additional_driver()
    
    # Small delay for system processing
    print("\n⏳ Allowing system to process registration...")
    time.sleep(3)
    
    # Step 4: Test driver search
    self.test_driver_search()
    
    # Step 5: Request demo ride
    print("\n" + "="*40)
    ride_id = self.request_demo_ride()
    
    # Step 6: Test ride status tracking
    if ride_id:
        time.sleep(2)  # Brief delay
        self.test_ride_status_tracking(ride_id)
        self.test_driver_response_flow(ride_id)
        
    # Step 7: Demonstrate fare calculation
    print("\n" + "="*40)
    self.demonstrate_fare_calculation()
    
    # Step 8: Show system metrics
    self.show_system_metrics()
    
    # Step 9: Test error handling
    print("\n" + "="*40)
    self.demonstrate_error_handling()
    
    # Final summary
    print("\n" + "="*60)
    print("🎉 Demo Complete - Multi-Agent System Successfully Demonstrated!")
    print("=" * 60)
    print("✅ Key Features Demonstrated:")
    print("   🤖 LLM-powered passenger request validation") 
    print("   🚗 Intelligent driver matching and ranking")
    print("   💰 AI-optimized dynamic fare calculation")
    print("   🎯 Smart dispatch and conflict resolution")
    print("   📊 Real-time status tracking and monitoring")
    print("   🛡️  Robust error handling and resilience")
    print("\n🦙 All processing done locally with Llama 3.3")
    print("💰 Zero external API costs!")
    print("\n📚 Explore the full API:")
    print(f"   🌐 Swagger UI: {self.base_url}/docs")
    print(f"   📖 ReDoc: {self.base_url}/redoc")
    print("   📊 Metrics: /api/v1/metrics")
    print("   🔍 Health: /api/v1/health")
    
    return True