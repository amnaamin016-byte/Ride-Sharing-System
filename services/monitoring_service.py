from datetime import datetime, timedelta
from typing import Dict, List
import json

class MonitoringService:
    def __init__(self):
        self.metrics = {
            "requests_total": 0,
            "requests_by_endpoint": {},
            "response_times": [],
            "error_count": 0,
            "llm_calls": 0,
            "llm_response_times": [],
            "active_rides": 0,
            "total_drivers": 0
        }
        self.start_time = datetime.now()
        
    def record_request(self, endpoint: str, response_time: float, status_code: int):
        self.metrics["requests_total"] += 1
        self.metrics["requests_by_endpoint"][endpoint] = self.metrics["requests_by_endpoint"].get(endpoint, 0) + 1
        self.metrics["response_times"].append(response_time)
        
        if status_code >= 400:
            self.metrics["error_count"] += 1
            
    def record_llm_call(self, response_time: float):
        self.metrics["llm_calls"] += 1
        self.metrics["llm_response_times"].append(response_time)
        
    def get_metrics_summary(self) -> Dict:
        uptime = datetime.now() - self.start_time
        from cachetools import LRUCache  # or just use a dict if simple caching is fine

        driver_cache = LRUCache(maxsize=100)  # cache for driver info
        fare_cache = LRUCache(maxsize=100)
        
        avg_response_time = (
            sum(self.metrics["response_times"]) / len(self.metrics["response_times"])
            if self.metrics["response_times"] else 0
        )
        
        avg_llm_time = (
            sum(self.metrics["llm_response_times"]) / len(self.metrics["llm_response_times"])
            if self.metrics["llm_response_times"] else 0
        )
        
        return {
            "uptime_seconds": uptime.total_seconds(),
            "uptime_formatted": str(uptime),
            "requests_total": self.metrics["requests_total"],
            "error_rate": self.metrics["error_count"] / max(self.metrics["requests_total"], 1),
            "avg_response_time": round(avg_response_time, 3),
            "avg_llm_response_time": round(avg_llm_time, 3),
            "llm_calls_total": self.metrics["llm_calls"],
            "requests_by_endpoint": self.metrics["requests_by_endpoint"],
            "active_rides": self.metrics["active_rides"],
            "total_drivers": self.metrics["total_drivers"],
            "cache_stats": {
                "driver_cache_size": driver_cache.currsize,
                "fare_cache_size": fare_cache.currsize
            }
        }

# Global monitoring service
monitoring = MonitoringService()