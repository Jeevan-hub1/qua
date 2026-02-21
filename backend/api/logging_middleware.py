"""
Request/Response Logging Middleware for Q-FRAG API

This module provides comprehensive logging for all API requests and responses,
enabling debugging, monitoring, and performance analysis.

Logging Features:
    - Request details (method, path, IP, headers)
    - Request body (for POST requests)
    - Response status code and body
    - Request duration timing
    - Error tracking
"""

import logging
import time
import json
from flask import request, g
from functools import wraps
from typing import Any, Dict


# Configure logger
logger = logging.getLogger('qfrag.api')
logger.setLevel(logging.INFO)

# Create console handler with formatting
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# Create formatter
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
console_handler.setFormatter(formatter)

# Add handler to logger
if not logger.handlers:
    logger.addHandler(console_handler)


def _sanitize_data(data: Any, max_length: int = 1000) -> str:
    """
    Sanitize data for logging by converting to string and truncating.
    
    Args:
        data: Data to sanitize
        max_length: Maximum length of output string
    
    Returns:
        Sanitized string representation
    """
    try:
        if isinstance(data, (dict, list)):
            data_str = json.dumps(data, indent=None)
        else:
            data_str = str(data)
        
        if len(data_str) > max_length:
            return data_str[:max_length] + '... (truncated)'
        
        return data_str
    except Exception:
        return '<unable to serialize>'


def _get_client_ip() -> str:
    """
    Get the client IP address from the request.
    
    Returns:
        Client IP address
    """
    # Check X-Forwarded-For header for proxied requests
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    return request.remote_addr or 'unknown'


def log_request_response(f):
    """
    Decorator to log request and response details for Flask routes.
    
    This decorator logs:
    - Request: method, path, IP, query params, body
    - Response: status code, body (truncated), duration
    - Errors: exception details
    
    Usage:
        @app.route('/api/endpoint')
        @log_request_response
        def endpoint():
            return {"data": "value"}
    
    Log Format:
        INFO: Request: POST /api/state/initialize from 127.0.0.1
        INFO: Request body: {"state_type": "|0>"}
        INFO: Response: 200 in 15.3ms
        INFO: Response body: {"state": {...}}
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Record start time
        start_time = time.time()
        
        # Get request details
        method = request.method
        path = request.path
        client_ip = _get_client_ip()
        
        # Log request
        logger.info(f"Request: {method} {path} from {client_ip}")
        
        # Log query parameters if present
        if request.args:
            logger.info(f"Query params: {dict(request.args)}")
        
        # Log request body for POST/PUT requests
        if method in ['POST', 'PUT'] and request.is_json:
            try:
                body = request.get_json()
                logger.info(f"Request body: {_sanitize_data(body)}")
            except Exception as e:
                logger.warning(f"Failed to parse request body: {e}")
        
        try:
            # Execute the route function
            response = f(*args, **kwargs)
            
            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000
            
            # Extract status code
            if isinstance(response, tuple):
                status_code = response[1] if len(response) > 1 else 200
                response_data = response[0]
            else:
                status_code = 200
                response_data = response
            
            # Log response
            logger.info(f"Response: {status_code} in {duration_ms:.1f}ms")
            
            # Log response body (truncated)
            if hasattr(response_data, 'get_json'):
                try:
                    body = response_data.get_json()
                    logger.info(f"Response body: {_sanitize_data(body, max_length=500)}")
                except Exception:
                    pass
            elif isinstance(response_data, dict):
                logger.info(f"Response body: {_sanitize_data(response_data, max_length=500)}")
            
            # Store duration in Flask g object for potential use
            g.request_duration_ms = duration_ms
            
            return response
        
        except Exception as e:
            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000
            
            # Log error
            logger.error(
                f"Error processing {method} {path}: {type(e).__name__}: {str(e)} "
                f"(after {duration_ms:.1f}ms)"
            )
            
            # Re-raise the exception to be handled by Flask
            raise
    
    return decorated_function


def setup_request_logging(app):
    """
    Set up request/response logging for the entire Flask application.
    
    This function adds before_request and after_request handlers to log
    all incoming requests and outgoing responses.
    
    Args:
        app: Flask application instance
    
    Usage:
        app = Flask(__name__)
        setup_request_logging(app)
    """
    @app.before_request
    def before_request():
        """Log request start and store start time."""
        g.request_start_time = time.time()
        
        method = request.method
        path = request.path
        client_ip = _get_client_ip()
        
        logger.info(f"→ {method} {path} from {client_ip}")
    
    @app.after_request
    def after_request(response):
        """Log response details and duration."""
        # Calculate duration if start time was recorded
        if hasattr(g, 'request_start_time'):
            duration_ms = (time.time() - g.request_start_time) * 1000
            
            method = request.method
            path = request.path
            status_code = response.status_code
            
            # Log with appropriate level based on status code
            if status_code >= 500:
                logger.error(f"← {method} {path} {status_code} in {duration_ms:.1f}ms")
            elif status_code >= 400:
                logger.warning(f"← {method} {path} {status_code} in {duration_ms:.1f}ms")
            else:
                logger.info(f"← {method} {path} {status_code} in {duration_ms:.1f}ms")
        
        return response
    
    @app.errorhandler(Exception)
    def handle_exception(e):
        """Log unhandled exceptions."""
        method = request.method
        path = request.path
        client_ip = _get_client_ip()
        
        logger.error(
            f"Unhandled exception in {method} {path} from {client_ip}: "
            f"{type(e).__name__}: {str(e)}",
            exc_info=True
        )
        
        # Return generic error response
        return {
            "error": "Internal server error",
            "details": "An unexpected error occurred"
        }, 500


def get_logger() -> logging.Logger:
    """
    Get the API logger instance.
    
    Returns:
        Logger instance for Q-FRAG API
    """
    return logger
