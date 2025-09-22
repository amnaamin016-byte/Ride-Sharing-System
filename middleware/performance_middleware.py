from fastapi import Request, Response
# from fastapi.middleware.base import BaseHTTPMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

import time
import logging
from services.monitoring_service import monitoring

class PerformanceMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Calculate processing time
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        
        # Record metrics
        endpoint = str(request.url.path)
        monitoring.record_request(endpoint, process_time, response.status_code)
        
        # Log slow requests
        if process_time > 10.0:  # Log requests taking more than 10 seconds
            logging.warning(f"Slow request: {endpoint} took {process_time:.2f}s")
        
        return response