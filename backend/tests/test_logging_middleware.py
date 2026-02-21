"""
Unit Tests for Logging Middleware

This module tests the request/response logging functionality to ensure
proper logging of API requests, responses, and errors.
"""

import pytest
import logging
from flask import Flask, jsonify, request
from api.logging_middleware import (
    log_request_response,
    setup_request_logging,
    get_logger,
    _sanitize_data,
    _get_client_ip
)


class TestSanitizeData:
    """Test suite for data sanitization function."""
    
    def test_sanitize_dict(self):
        """Test sanitization of dictionary data."""
        data = {"key": "value", "number": 42}
        result = _sanitize_data(data)
        
        assert isinstance(result, str)
        assert "key" in result
        assert "value" in result
    
    def test_sanitize_list(self):
        """Test sanitization of list data."""
        data = [1, 2, 3, "test"]
        result = _sanitize_data(data)
        
        assert isinstance(result, str)
        assert "test" in result
    
    def test_sanitize_string(self):
        """Test sanitization of string data."""
        data = "test string"
        result = _sanitize_data(data)
        
        assert result == "test string"
    
    def test_sanitize_long_data(self):
        """Test that long data is truncated."""
        data = "x" * 2000
        result = _sanitize_data(data, max_length=100)
        
        assert len(result) <= 120  # 100 + "... (truncated)"
        assert "truncated" in result
    
    def test_sanitize_complex_nested_data(self):
        """Test sanitization of complex nested structures."""
        data = {
            "level1": {
                "level2": {
                    "level3": [1, 2, 3]
                }
            }
        }
        result = _sanitize_data(data)
        
        assert isinstance(result, str)
        assert "level1" in result
        assert "level2" in result


class TestLogRequestResponseDecorator:
    """Test suite for log_request_response decorator."""
    
    def test_decorator_logs_successful_request(self, caplog):
        """Test that decorator logs successful requests."""
        app = Flask(__name__)
        
        @app.route('/test')
        @log_request_response
        def test_endpoint():
            return jsonify({"message": "success"})
        
        with caplog.at_level(logging.INFO):
            client = app.test_client()
            response = client.get('/test')
        
        assert response.status_code == 200
        
        # Check that request was logged
        log_messages = [record.message for record in caplog.records]
        assert any("Request: GET /test" in msg for msg in log_messages)
        assert any("Response: 200" in msg for msg in log_messages)
    
    def test_decorator_logs_post_request_body(self, caplog):
        """Test that decorator logs POST request body."""
        app = Flask(__name__)
        
        @app.route('/test', methods=['POST'])
        @log_request_response
        def test_endpoint():
            return jsonify({"message": "success"})
        
        with caplog.at_level(logging.INFO):
            client = app.test_client()
            response = client.post('/test', json={"data": "test"})
        
        assert response.status_code == 200
        
        # Check that request body was logged
        log_messages = [record.message for record in caplog.records]
        assert any("Request body:" in msg and "data" in msg for msg in log_messages)
    
    def test_decorator_logs_response_time(self, caplog):
        """Test that decorator logs response time."""
        app = Flask(__name__)
        
        @app.route('/test')
        @log_request_response
        def test_endpoint():
            return jsonify({"message": "success"})
        
        with caplog.at_level(logging.INFO):
            client = app.test_client()
            response = client.get('/test')
        
        assert response.status_code == 200
        
        # Check that response time was logged
        log_messages = [record.message for record in caplog.records]
        assert any("ms" in msg for msg in log_messages)
    
    def test_decorator_logs_errors(self, caplog):
        """Test that decorator logs errors."""
        app = Flask(__name__)
        
        @app.route('/test')
        @log_request_response
        def test_endpoint():
            raise ValueError("Test error")
        
        with caplog.at_level(logging.ERROR):
            client = app.test_client()
            
            # The error will be caught by Flask's error handler
            # We just need to verify it was logged
            response = client.get('/test')
        
        # Check that error was logged
        log_messages = [record.message for record in caplog.records]
        assert any("Error processing" in msg and "ValueError" in msg for msg in log_messages)
    
    def test_decorator_preserves_response(self):
        """Test that decorator doesn't modify the response."""
        app = Flask(__name__)
        
        @app.route('/test')
        @log_request_response
        def test_endpoint():
            return jsonify({"data": "value"}), 201
        
        client = app.test_client()
        response = client.get('/test')
        
        assert response.status_code == 201
        assert response.json == {"data": "value"}


class TestSetupRequestLogging:
    """Test suite for setup_request_logging function."""
    
    def test_setup_adds_before_request_handler(self, caplog):
        """Test that setup adds before_request handler."""
        app = Flask(__name__)
        setup_request_logging(app)
        
        @app.route('/test')
        def test_endpoint():
            return jsonify({"message": "success"})
        
        with caplog.at_level(logging.INFO):
            client = app.test_client()
            response = client.get('/test')
        
        assert response.status_code == 200
        
        # Check that before_request logged the request
        log_messages = [record.message for record in caplog.records]
        assert any("→" in msg and "GET /test" in msg for msg in log_messages)
    
    def test_setup_adds_after_request_handler(self, caplog):
        """Test that setup adds after_request handler."""
        app = Flask(__name__)
        setup_request_logging(app)
        
        @app.route('/test')
        def test_endpoint():
            return jsonify({"message": "success"})
        
        with caplog.at_level(logging.INFO):
            client = app.test_client()
            response = client.get('/test')
        
        assert response.status_code == 200
        
        # Check that after_request logged the response
        log_messages = [record.message for record in caplog.records]
        assert any("←" in msg and "200" in msg for msg in log_messages)
    
    def test_setup_logs_different_status_codes(self, caplog):
        """Test that setup logs different status codes appropriately."""
        app = Flask(__name__)
        setup_request_logging(app)
        
        @app.route('/success')
        def success_endpoint():
            return jsonify({"message": "success"}), 200
        
        @app.route('/error')
        def error_endpoint():
            return jsonify({"error": "bad request"}), 400
        
        @app.route('/server_error')
        def server_error_endpoint():
            return jsonify({"error": "server error"}), 500
        
        client = app.test_client()
        
        # Test 200 response
        with caplog.at_level(logging.INFO):
            caplog.clear()
            client.get('/success')
            log_messages = [record.message for record in caplog.records]
            assert any("200" in msg for msg in log_messages)
        
        # Test 400 response (should be warning)
        with caplog.at_level(logging.WARNING):
            caplog.clear()
            client.get('/error')
            log_messages = [record.message for record in caplog.records]
            assert any("400" in msg for msg in log_messages)
        
        # Test 500 response (should be error)
        with caplog.at_level(logging.ERROR):
            caplog.clear()
            client.get('/server_error')
            log_messages = [record.message for record in caplog.records]
            assert any("500" in msg for msg in log_messages)
    
    def test_setup_handles_exceptions(self, caplog):
        """Test that setup handles unhandled exceptions."""
        app = Flask(__name__)
        setup_request_logging(app)
        
        @app.route('/test')
        def test_endpoint():
            raise RuntimeError("Unhandled error")
        
        with caplog.at_level(logging.ERROR):
            client = app.test_client()
            response = client.get('/test')
        
        # Should return 500 error
        assert response.status_code == 500
        assert "error" in response.json
        
        # Check that exception was logged
        log_messages = [record.message for record in caplog.records]
        assert any("Unhandled exception" in msg and "RuntimeError" in msg for msg in log_messages)


class TestGetLogger:
    """Test suite for get_logger function."""
    
    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logger instance."""
        logger = get_logger()
        
        assert isinstance(logger, logging.Logger)
        assert logger.name == 'qfrag.api'
    
    def test_logger_has_correct_level(self):
        """Test that logger has correct logging level."""
        logger = get_logger()
        
        assert logger.level == logging.INFO


class TestLoggingIntegration:
    """Integration tests for logging with actual endpoints."""
    
    def test_logging_with_state_initialization(self, caplog):
        """Test logging with a realistic state initialization request."""
        app = Flask(__name__)
        setup_request_logging(app)
        
        @app.route('/api/state/initialize', methods=['POST'])
        @log_request_response
        def initialize():
            data = request.get_json()
            return jsonify({
                "state": {"alpha": {"real": 1.0, "imag": 0.0}},
                "bloch_coords": {"x": 0, "y": 0, "z": 1}
            })
        
        with caplog.at_level(logging.INFO):
            client = app.test_client()
            response = client.post(
                '/api/state/initialize',
                json={"state_type": "|0>"}
            )
        
        assert response.status_code == 200
        
        # Verify comprehensive logging
        log_messages = [record.message for record in caplog.records]
        
        # Should log request
        assert any("POST /api/state/initialize" in msg for msg in log_messages)
        
        # Should log request body
        assert any("state_type" in msg for msg in log_messages)
        
        # Should log response
        assert any("200" in msg for msg in log_messages)
    
    def test_logging_with_query_parameters(self, caplog):
        """Test logging with query parameters."""
        app = Flask(__name__)
        setup_request_logging(app)
        
        @app.route('/test')
        @log_request_response
        def test_endpoint():
            return jsonify({"message": "success"})
        
        with caplog.at_level(logging.INFO):
            client = app.test_client()
            response = client.get('/test?param1=value1&param2=value2')
        
        assert response.status_code == 200
        
        # Should log query parameters
        log_messages = [record.message for record in caplog.records]
        assert any("Query params:" in msg for msg in log_messages)
