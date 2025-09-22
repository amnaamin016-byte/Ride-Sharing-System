from fastapi import Request, HTTPException
import time
from collections import defaultdict, deque
from typing import Dict

class RateLimiter:
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.clients: Dict[str, deque] = defaultdict(deque)
        
    def is_allowed(self, client_id: str) -> bool:
        now = time.time()
        client_requests = self.clients[client_id]
        
        # Remove old requests outside window
        while client_requests and client_requests[0] < now - self.window_seconds:
            client_requests.popleft()
            
        # Check if under limit
        if len(client_requests) < self.max_requests:
            client_requests.append(now)
            return True
            
        return False

    def get_remaining_requests(self, client_id: str) -> int:
        return max(0, self.max_requests - len(self.clients[client_id]))

# Global rate limiter
rate_limiter = RateLimiter(max_requests=50, window_seconds=60)

async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    
    if not rate_limiter.is_allowed(client_ip):
        remaining = rate_limiter.get_remaining_requests(client_ip)
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. {remaining} requests remaining in window.",
            headers={"Retry-After": "60"}
        )
        
    response = await call_next(request)
    remaining = rate_limiter.get_remaining_requests(client_ip)
    response.headers["X-RateLimit-Remaining"] = str(remaining)
    return response