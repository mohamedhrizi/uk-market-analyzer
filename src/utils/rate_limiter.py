"""Rate limiting functionality for API requests"""

import time
from threading import Lock
from collections import deque

class RateLimiter:
    """Thread-safe rate limiter for API requests"""
    
    def __init__(self, max_requests: int, time_window: int = 60):
        """Initialize rate limiter
        
        Args:
            max_requests: Maximum number of requests allowed in time window
            time_window: Time window in seconds (default: 60)
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = deque()
        self.lock = Lock()
    
    def wait(self) -> None:
        """Wait if necessary to respect rate limits
        
        This method is thread-safe and will block until a request can be made
        within the rate limits.
        """
        with self.lock:
            now = time.time()
            
            # Remove expired timestamps
            while self.requests and self.requests[0] <= now - self.time_window:
                self.requests.popleft()
            
            # If we're at the limit, wait until the oldest request expires
            if len(self.requests) >= self.max_requests:
                sleep_time = self.requests[0] - (now - self.time_window)
                if sleep_time > 0:
                    time.sleep(sleep_time)
            
            # Add current request timestamp
            self.requests.append(now)
    
    def reset(self) -> None:
        """Reset the rate limiter"""
        with self.lock:
            self.requests.clear()
    
    @property
    def remaining_requests(self) -> int:
        """Get number of remaining requests in current window"""
        with self.lock:
            now = time.time()
            
            # Remove expired timestamps
            while self.requests and self.requests[0] <= now - self.time_window:
                self.requests.popleft()
            
            return max(0, self.max_requests - len(self.requests))
    
    @property
    def is_limited(self) -> bool:
        """Check if we're currently rate limited"""
        return self.remaining_requests == 0
