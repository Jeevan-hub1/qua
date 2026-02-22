"""
Rate Limiting Middleware for Q-FRAG API

This module provides rate limiting functionality to prevent API abuse and
ensure fair resource allocation. The rate limiter tracks requests per IP
address and enforces a configurable limit.

Default Configuration:
    - 100 requests per minute per IP address
    - Sliding window implementation for accurate rate limiting
    - Automatic cleanup of expired entries
"""

from flask import request, jsonify
from functools import wraps
from typing import Dict, Tuple
import time
from collections import defaultdict
import threading


class RateLimiter:
    """
    Rate limiter using sliding window algorithm.
    
    This implementation tracks request timestamps per IP address and
    enforces a maximum number of requests within a time window.
    
    Attributes:
        max_requests: Maximum number of requests allowed per window
        window_seconds: Time window in seconds
        requests: Dictionary mapping IP addresses to request timestamps
        lock: Thread lock for concurrent access protection
    """
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        """
        Initialize rate limiter.
        
        Args:
            max_requests: Maximum requests allowed per window (default: 100)
            window_seconds: Time window in seconds (default: 60)
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: Dict[str, list] = defaultdict(list)
        self.lock = threading.Lock()
    
    def _cleanup_old_requests(self, ip: str, current_time: float) -> None:
        """
        Remove request timestamps outside the current window.
        
        Args:
            ip: IP address to clean up
            current_time: Current timestamp
        """
        cutoff_time = current_time - self.window_seconds
        self.requests[ip] = [
            timestamp for timestamp in self.requests[ip]
            if timestamp > cutoff_time
        ]
    
    def is_allowed(self, ip: str) -> Tuple[bool, int, int]:
        """
        Check if a request from the given IP is allowed.
        
        Args:
            ip: IP address making the request
        
        Returns:
            Tuple of (is_allowed, requests_made, requests_remaining)
        """
        with self.lock:
            current_time = time.time()
            
            # Clean up old requests
            self._cleanup_old_requests(ip, current_time)
            
            # Count requests in current window
            requests_made = len(self.requests[ip])
            
            # Check if limit exceeded
            if requests_made >= self.max_requests:
                return False, requests_made, 0
            
            # Add current request timestamp
            self.requests[ip].append(current_time)
            
            # Calculate remaining requests
            requests_remaining = self.max_requests - requests_made - 1
            
            return True, requests_made + 1, requests_remaining
    
    def get_reset_time(self, ip: str) -> float:
        """
        Get the time when the rate limit will reset for an IP.
        
        Args:
            ip: IP address
        
        Returns:
            Unix timestamp when the oldest request expires
        """
        with self.lock:
            if not self.requests[ip]:
                return time.time()
            
            oldest_request = min(self.requests[ip])
            return oldest_request + self.window_seconds
    
    def cleanup_expired_ips(self) -> None:
        """
        Remove IP addresses with no recent requests.
        
        This method should be called periodically to prevent memory growth.
        """
        with self.lock:
            current_time = time.time()
            cutoff_time = current_time - self.window_seconds
            
            # Find IPs with no recent requests
            expired_ips = [
                ip for ip, timestamps in self.requests.items()
                if not timestamps or max(timestamps) < cutoff_time
            ]
            
            # Remove expired IPs
            for ip in expired_ips:
                del self.requests[ip]


# Global rate limiter instance
# Increased to 2000 requests per minute to support continuous simulation at 20 fps
_rate_limiter = RateLimiter(max_requests=2000, window_seconds=60)


def rate_limit(f):
    """
    Decorator to apply rate limiting to Flask routes.
    
    This decorator checks if the requesting IP has exceeded the rate limit
    and returns a 429 Too Many Requests response if so.
    
    Usage:
        @app.route('/api/endpoint')
        @rate_limit
        def endpoint():
            return {"data": "value"}
    
    Response Headers:
        X-RateLimit-Limit: Maximum requests per window
        X-RateLimit-Remaining: Requests remaining in current window
        X-RateLimit-Reset: Unix timestamp when limit resets
    
    Error Response (429):
        {
            "error": "Rate limit exceeded",
            "details": "Maximum 100 requests per minute allowed",
            "retry_after": <seconds_until_reset>
        }
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get client IP address
        # Check X-Forwarded-For header for proxied requests
        if request.headers.get('X-Forwarded-For'):
            ip = request.headers.get('X-Forwarded-For').split(',')[0].strip()
        else:
            ip = request.remote_addr or 'unknown'
        
        # Check rate limit
        is_allowed, requests_made, requests_remaining = _rate_limiter.is_allowed(ip)
        
        # Get reset time
        reset_time = _rate_limiter.get_reset_time(ip)
        
        # Add rate limit headers to response
        def add_rate_limit_headers(response):
            response.headers['X-RateLimit-Limit'] = str(_rate_limiter.max_requests)
            response.headers['X-RateLimit-Remaining'] = str(requests_remaining)
            response.headers['X-RateLimit-Reset'] = str(int(reset_time))
            return response
        
        # If rate limit exceeded, return 429 error
        if not is_allowed:
            retry_after = int(reset_time - time.time())
            response = jsonify({
                "error": "Rate limit exceeded",
                "details": f"Maximum {_rate_limiter.max_requests} requests per minute allowed",
                "retry_after": max(1, retry_after)
            })
            response.status_code = 429
            response.headers['Retry-After'] = str(max(1, retry_after))
            return add_rate_limit_headers(response)
        
        # Execute the route function
        response = f(*args, **kwargs)
        
        # Handle tuple responses (response_data, status_code)
        if isinstance(response, tuple) and len(response) >= 2:
            # Flask returns (response, status_code) tuples
            response_data, status_code = response[0], response[1]
            
            # jsonify() already returns a Response object
            # Just set the status code on it
            if hasattr(response_data, 'status_code'):
                response_data.status_code = status_code
                response = response_data
            else:
                # If it's a dict, convert to Response
                from flask import make_response
                response = make_response(response_data, status_code)
        
        # Add rate limit headers to successful response
        if hasattr(response, 'headers'):
            return add_rate_limit_headers(response)
        
        return response
    
    return decorated_function


def get_rate_limiter() -> RateLimiter:
    """
    Get the global rate limiter instance.
    
    Returns:
        Global RateLimiter instance
    """
    return _rate_limiter
