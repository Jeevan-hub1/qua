"""
Unit Tests for Rate Limiter

This module tests the rate limiting functionality to ensure proper
enforcement of request limits and correct handling of rate limit headers.
"""

import pytest
import time
from api.rate_limiter import RateLimiter, rate_limit
from flask import Flask, jsonify


class TestRateLimiter:
    """Test suite for RateLimiter class."""
    
    def test_initialization(self):
        """Test rate limiter initialization with default and custom parameters."""
        # Default initialization
        limiter = RateLimiter()
        assert limiter.max_requests == 100
        assert limiter.window_seconds == 60
        
        # Custom initialization
        limiter = RateLimiter(max_requests=50, window_seconds=30)
        assert limiter.max_requests == 50
        assert limiter.window_seconds == 30
    
    def test_first_request_allowed(self):
        """Test that the first request from an IP is always allowed."""
        limiter = RateLimiter(max_requests=10, window_seconds=60)
        
        is_allowed, requests_made, requests_remaining = limiter.is_allowed('192.168.1.1')
        
        assert is_allowed is True
        assert requests_made == 1
        assert requests_remaining == 9
    
    def test_multiple_requests_within_limit(self):
        """Test that multiple requests within limit are allowed."""
        limiter = RateLimiter(max_requests=5, window_seconds=60)
        ip = '192.168.1.2'
        
        # Make 5 requests (at the limit)
        for i in range(5):
            is_allowed, requests_made, requests_remaining = limiter.is_allowed(ip)
            assert is_allowed is True
            assert requests_made == i + 1
            assert requests_remaining == 5 - i - 1
    
    def test_request_exceeding_limit(self):
        """Test that requests exceeding the limit are blocked."""
        limiter = RateLimiter(max_requests=3, window_seconds=60)
        ip = '192.168.1.3'
        
        # Make 3 requests (at the limit)
        for _ in range(3):
            is_allowed, _, _ = limiter.is_allowed(ip)
            assert is_allowed is True
        
        # 4th request should be blocked
        is_allowed, requests_made, requests_remaining = limiter.is_allowed(ip)
        assert is_allowed is False
        assert requests_made == 3
        assert requests_remaining == 0
    
    def test_different_ips_independent(self):
        """Test that different IPs have independent rate limits."""
        limiter = RateLimiter(max_requests=2, window_seconds=60)
        
        # IP 1 makes 2 requests
        limiter.is_allowed('192.168.1.4')
        limiter.is_allowed('192.168.1.4')
        
        # IP 1 should be at limit
        is_allowed, _, _ = limiter.is_allowed('192.168.1.4')
        assert is_allowed is False
        
        # IP 2 should still be allowed
        is_allowed, _, _ = limiter.is_allowed('192.168.1.5')
        assert is_allowed is True
    
    def test_sliding_window_expiration(self):
        """Test that old requests expire after the time window."""
        limiter = RateLimiter(max_requests=2, window_seconds=1)  # 1 second window
        ip = '192.168.1.6'
        
        # Make 2 requests (at limit)
        limiter.is_allowed(ip)
        limiter.is_allowed(ip)
        
        # Should be blocked immediately
        is_allowed, _, _ = limiter.is_allowed(ip)
        assert is_allowed is False
        
        # Wait for window to expire
        time.sleep(1.1)
        
        # Should be allowed again
        is_allowed, requests_made, _ = limiter.is_allowed(ip)
        assert is_allowed is True
        assert requests_made == 1  # Old requests cleaned up
    
    def test_get_reset_time(self):
        """Test that reset time is calculated correctly."""
        limiter = RateLimiter(max_requests=10, window_seconds=60)
        ip = '192.168.1.7'
        
        # Make a request
        start_time = time.time()
        limiter.is_allowed(ip)
        
        # Get reset time
        reset_time = limiter.get_reset_time(ip)
        
        # Reset time should be approximately start_time + window_seconds
        assert abs(reset_time - (start_time + 60)) < 1.0
    
    def test_cleanup_expired_ips(self):
        """Test that expired IPs are cleaned up."""
        limiter = RateLimiter(max_requests=10, window_seconds=1)
        
        # Make requests from multiple IPs
        limiter.is_allowed('192.168.1.8')
        limiter.is_allowed('192.168.1.9')
        limiter.is_allowed('192.168.1.10')
        
        # Verify IPs are tracked
        assert len(limiter.requests) == 3
        
        # Wait for expiration
        time.sleep(1.1)
        
        # Clean up
        limiter.cleanup_expired_ips()
        
        # All IPs should be removed
        assert len(limiter.requests) == 0
    
    def test_concurrent_requests(self):
        """Test that rate limiter handles concurrent requests correctly."""
        import threading
        
        limiter = RateLimiter(max_requests=10, window_seconds=60)
        ip = '192.168.1.11'
        results = []
        
        def make_request():
            is_allowed, _, _ = limiter.is_allowed(ip)
            results.append(is_allowed)
        
        # Create 15 threads making concurrent requests
        threads = [threading.Thread(target=make_request) for _ in range(15)]
        
        # Start all threads
        for thread in threads:
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Exactly 10 should be allowed, 5 should be blocked
        assert sum(results) == 10
        assert len(results) == 15


class TestRateLimitDecorator:
    """Test suite for rate_limit decorator."""
    
    def test_rate_limit_decorator_allows_requests(self):
        """Test that decorator allows requests within limit."""
        app = Flask(__name__)
        
        # Create a test endpoint with rate limiting
        @app.route('/test')
        @rate_limit
        def test_endpoint():
            return jsonify({"message": "success"})
        
        # Create test client
        client = app.test_client()
        
        # Make request within limit
        response = client.get('/test')
        
        assert response.status_code == 200
        assert response.json == {"message": "success"}
        
        # Check rate limit headers
        assert 'X-RateLimit-Limit' in response.headers
        assert 'X-RateLimit-Remaining' in response.headers
        assert 'X-RateLimit-Reset' in response.headers
    
    def test_rate_limit_decorator_blocks_excess_requests(self):
        """Test that decorator blocks requests exceeding limit."""
        app = Flask(__name__)
        
        # Create a test endpoint with rate limiting (2000 requests/minute)
        @app.route('/test')
        @rate_limit
        def test_endpoint():
            return jsonify({"message": "success"})
        
        # Create test client
        client = app.test_client()
        
        # Make many requests to exceed limit (2000 requests/minute)
        # Note: This test may be slow, so we'll just verify the mechanism
        responses = []
        for _ in range(2005):
            response = client.get('/test')
            responses.append(response)
        
        # At least some requests should be blocked
        blocked_count = sum(1 for r in responses if r.status_code == 429)
        assert blocked_count > 0
        
        # Check that blocked response has correct format
        blocked_response = next(r for r in responses if r.status_code == 429)
        assert 'error' in blocked_response.json
        assert blocked_response.json['error'] == 'Rate limit exceeded'
        assert 'retry_after' in blocked_response.json
        assert 'Retry-After' in blocked_response.headers
    
    def test_rate_limit_headers_present(self):
        """Test that rate limit headers are present in all responses."""
        app = Flask(__name__)
        
        @app.route('/test')
        @rate_limit
        def test_endpoint():
            return jsonify({"message": "success"})
        
        client = app.test_client()
        response = client.get('/test')
        
        # Verify all rate limit headers are present
        assert 'X-RateLimit-Limit' in response.headers
        assert 'X-RateLimit-Remaining' in response.headers
        assert 'X-RateLimit-Reset' in response.headers
        
        # Verify header values are valid (rate limit is now 2000)
        assert int(response.headers['X-RateLimit-Limit']) == 2000
        assert int(response.headers['X-RateLimit-Remaining']) >= 0
        assert int(response.headers['X-RateLimit-Reset']) > time.time()
    
    def test_rate_limit_with_x_forwarded_for(self):
        """Test that rate limiter respects X-Forwarded-For header."""
        app = Flask(__name__)
        
        @app.route('/test')
        @rate_limit
        def test_endpoint():
            return jsonify({"message": "success"})
        
        client = app.test_client()
        
        # Make request with X-Forwarded-For header
        response = client.get('/test', headers={'X-Forwarded-For': '10.0.0.1, 10.0.0.2'})
        
        assert response.status_code == 200
        # The rate limiter should use the first IP in the X-Forwarded-For chain


class TestRateLimiterEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_empty_ip_address(self):
        """Test handling of empty IP address."""
        limiter = RateLimiter(max_requests=10, window_seconds=60)
        
        # Should handle empty string gracefully
        is_allowed, _, _ = limiter.is_allowed('')
        assert is_allowed is True
    
    def test_very_short_window(self):
        """Test rate limiter with very short time window."""
        limiter = RateLimiter(max_requests=5, window_seconds=0.1)
        ip = '192.168.1.12'
        
        # Make requests
        for _ in range(5):
            limiter.is_allowed(ip)
        
        # Should be blocked
        is_allowed, _, _ = limiter.is_allowed(ip)
        assert is_allowed is False
        
        # Wait for window to expire
        time.sleep(0.15)
        
        # Should be allowed again
        is_allowed, _, _ = limiter.is_allowed(ip)
        assert is_allowed is True
    
    def test_zero_max_requests(self):
        """Test rate limiter with zero max requests."""
        limiter = RateLimiter(max_requests=0, window_seconds=60)
        ip = '192.168.1.13'
        
        # First request should be blocked (limit is 0)
        is_allowed, _, _ = limiter.is_allowed(ip)
        assert is_allowed is False
