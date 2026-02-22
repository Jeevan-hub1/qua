"""
Integration Tests for API Error Handling and Validation

This module tests the complete error handling system including:
- Input validation for all endpoints
- Error responses with descriptive messages
- Rate limiting enforcement
- Request/response logging
"""

import pytest
import time
import logging
from flask import Flask
from api.state_endpoints import state_bp
from api.logging_middleware import setup_request_logging


@pytest.fixture
def app():
    """Create Flask app with all middleware for testing."""
    app = Flask(__name__)
    setup_request_logging(app)
    app.register_blueprint(state_bp)
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


class TestInitializeEndpointValidation:
    """Test input validation for /api/state/initialize endpoint."""
    
    def test_missing_state_type(self, client):
        """Test error when state_type is missing."""
        response = client.post('/api/state/initialize', json={})
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'state_type' in response.json['details']
    
    def test_invalid_state_type(self, client):
        """Test error when state_type is invalid."""
        response = client.post('/api/state/initialize', json={
            "state_type": "invalid"
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'Invalid state_type' in response.json['error']
    
    def test_custom_state_missing_theta(self, client):
        """Test error when custom state is missing theta."""
        response = client.post('/api/state/initialize', json={
            "state_type": "custom",
            "phi": 0.0
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'theta' in response.json['details']
    
    def test_custom_state_missing_phi(self, client):
        """Test error when custom state is missing phi."""
        response = client.post('/api/state/initialize', json={
            "state_type": "custom",
            "theta": 1.57
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'phi' in response.json['details']
    
    def test_custom_state_non_numeric_theta(self, client):
        """Test error when theta is not numeric."""
        response = client.post('/api/state/initialize', json={
            "state_type": "custom",
            "theta": "not_a_number",
            "phi": 0.0
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'theta' in response.json['details']
        assert 'numeric' in response.json['details']
    
    def test_custom_state_infinite_theta(self, client):
        """Test error when theta is infinite."""
        response = client.post('/api/state/initialize', json={
            "state_type": "custom",
            "theta": float('inf'),
            "phi": 0.0
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'finite' in response.json['details']
    
    def test_invalid_coherence_value(self, client):
        """Test error when coherence is out of range."""
        response = client.post('/api/state/initialize', json={
            "state_type": "|0>",
            "coherence": 1.5
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'Coherence' in response.json['details']
    
    def test_negative_timestamp(self, client):
        """Test error when timestamp is negative."""
        response = client.post('/api/state/initialize', json={
            "state_type": "|0>",
            "timestamp": -10.0
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'Timestamp' in response.json['details']
    
    def test_non_json_request(self, client):
        """Test error when request is not JSON."""
        response = client.post('/api/state/initialize', data="not json")
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'JSON' in response.json['details']
    
    def test_valid_initialization(self, client):
        """Test successful initialization with valid input."""
        response = client.post('/api/state/initialize', json={
            "state_type": "|0>"
        })
        
        assert response.status_code == 200
        assert 'state' in response.json
        assert 'bloch_coords' in response.json
        assert 'notation' in response.json


class TestEvolveEndpointValidation:
    """Test input validation for /api/state/evolve endpoint."""
    
    def test_missing_current_state(self, client):
        """Test error when current_state is missing."""
        response = client.post('/api/state/evolve', json={
            "noise_params": {"T1": 50.0, "T2": 30.0},
            "num_steps": 10
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'current_state' in response.json['details']
    
    def test_missing_noise_params(self, client):
        """Test error when noise_params is missing."""
        response = client.post('/api/state/evolve', json={
            "current_state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "num_steps": 10
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'noise_params' in response.json['details']
    
    def test_missing_num_steps(self, client):
        """Test error when num_steps is missing."""
        response = client.post('/api/state/evolve', json={
            "current_state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {"T1": 50.0, "T2": 30.0}
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'num_steps' in response.json['details']
    
    def test_invalid_state_missing_alpha(self, client):
        """Test error when state is missing alpha."""
        response = client.post('/api/state/evolve', json={
            "current_state": {
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {"T1": 50.0, "T2": 30.0},
            "num_steps": 10
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'alpha' in response.json['details']
    
    def test_missing_t1_parameter(self, client):
        """Test error when T1 is missing from noise_params."""
        response = client.post('/api/state/evolve', json={
            "current_state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {"T2": 30.0},
            "num_steps": 10
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'T1' in response.json['details']
    
    def test_negative_t1(self, client):
        """Test error when T1 is negative."""
        response = client.post('/api/state/evolve', json={
            "current_state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {"T1": -10.0, "T2": 30.0},
            "num_steps": 10
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'T1' in response.json['details']
        assert 'positive' in response.json['details']
    
    def test_invalid_depolarizing_rate(self, client):
        """Test error when depolarizing_rate is out of range."""
        response = client.post('/api/state/evolve', json={
            "current_state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {
                "T1": 50.0,
                "T2": 30.0,
                "depolarizing_rate": 1.5
            },
            "num_steps": 10
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'depolarizing_rate' in response.json['details']
    
    def test_zero_num_steps(self, client):
        """Test error when num_steps is zero."""
        response = client.post('/api/state/evolve', json={
            "current_state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {"T1": 50.0, "T2": 30.0},
            "num_steps": 0
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'num_steps' in response.json['details']
        assert 'positive' in response.json['details']
    
    def test_excessive_num_steps(self, client):
        """Test error when num_steps is too large."""
        response = client.post('/api/state/evolve', json={
            "current_state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {"T1": 50.0, "T2": 30.0},
            "num_steps": 20000
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'num_steps' in response.json['details']
        assert 'too large' in response.json['details']
    
    def test_valid_evolution(self, client):
        """Test successful evolution with valid input."""
        response = client.post('/api/state/evolve', json={
            "current_state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {"T1": 50.0, "T2": 30.0},
            "num_steps": 10
        })
        
        assert response.status_code == 200
        assert 'final_state' in response.json
        assert 'computation_time_ms' in response.json
        # bloch_coords is optional now (only included if include_bloch_coords=true)


class TestMeasureEndpointValidation:
    """Test input validation for /api/state/measure endpoint."""
    
    def test_missing_state(self, client):
        """Test error when state is missing."""
        response = client.post('/api/state/measure', json={
            "num_shots": 1000
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'state' in response.json['details']
    
    def test_missing_num_shots(self, client):
        """Test error when num_shots is missing."""
        response = client.post('/api/state/measure', json={
            "state": {
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            }
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'num_shots' in response.json['details']
    
    def test_zero_num_shots(self, client):
        """Test error when num_shots is zero."""
        response = client.post('/api/state/measure', json={
            "state": {
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "num_shots": 0
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'num_shots' in response.json['details']
    
    def test_excessive_num_shots(self, client):
        """Test error when num_shots is too large."""
        response = client.post('/api/state/measure', json={
            "state": {
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "num_shots": 2000000
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'num_shots' in response.json['details']
    
    def test_invalid_readout_error(self, client):
        """Test error when readout_error is out of range."""
        response = client.post('/api/state/measure', json={
            "state": {
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "num_shots": 1000,
            "readout_error": 1.5
        })
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert 'readout_error' in response.json['details']
    
    def test_valid_measurement(self, client):
        """Test successful measurement with valid input."""
        response = client.post('/api/state/measure', json={
            "state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "num_shots": 1000
        })
        
        assert response.status_code == 200
        assert 'outcomes' in response.json
        assert 'probabilities' in response.json
        assert 'num_shots' in response.json


class TestRateLimitingIntegration:
    """Test rate limiting across all endpoints."""
    
    def test_rate_limit_headers_present(self, client):
        """Test that rate limit headers are present in responses."""
        response = client.post('/api/state/initialize', json={
            "state_type": "|0>"
        })
        
        assert 'X-RateLimit-Limit' in response.headers
        assert 'X-RateLimit-Remaining' in response.headers
        assert 'X-RateLimit-Reset' in response.headers
    
    def test_rate_limit_decreases_with_requests(self, client):
        """Test that remaining requests decrease with each request."""
        # First request
        response1 = client.post('/api/state/initialize', json={
            "state_type": "|0>"
        })
        remaining1 = int(response1.headers['X-RateLimit-Remaining'])
        
        # Second request
        response2 = client.post('/api/state/initialize', json={
            "state_type": "|0>"
        })
        remaining2 = int(response2.headers['X-RateLimit-Remaining'])
        
        # Remaining should decrease
        assert remaining2 < remaining1


class TestErrorResponseFormat:
    """Test that all error responses follow consistent format."""
    
    def test_error_response_has_error_field(self, client):
        """Test that error responses have 'error' field."""
        response = client.post('/api/state/initialize', json={})
        
        assert response.status_code == 400
        assert 'error' in response.json
        assert isinstance(response.json['error'], str)
    
    def test_error_response_has_details_field(self, client):
        """Test that error responses have 'details' field."""
        response = client.post('/api/state/initialize', json={})
        
        assert response.status_code == 400
        assert 'details' in response.json
        assert isinstance(response.json['details'], str)
    
    def test_error_messages_are_descriptive(self, client):
        """Test that error messages are descriptive and helpful."""
        response = client.post('/api/state/initialize', json={
            "state_type": "invalid_type"
        })
        
        assert response.status_code == 400
        error_msg = response.json['details']
        
        # Should mention what's wrong and what's valid
        assert 'invalid_type' in error_msg.lower() or 'invalid' in error_msg.lower()
        assert 'valid' in error_msg.lower() or 'options' in error_msg.lower()


class TestLoggingIntegration:
    """Test that logging works correctly with all endpoints."""
    
    def test_requests_are_logged(self, client, caplog):
        """Test that requests are logged."""
        with caplog.at_level(logging.INFO):
            client.post('/api/state/initialize', json={
                "state_type": "|0>"
            })
        
        log_messages = [record.message for record in caplog.records]
        assert any("POST /api/state/initialize" in msg for msg in log_messages)
    
    def test_errors_are_logged(self, client, caplog):
        """Test that errors are logged appropriately."""
        with caplog.at_level(logging.INFO):
            client.post('/api/state/initialize', json={})
        
        # Should log the request even if it fails
        log_messages = [record.message for record in caplog.records]
        assert any("POST /api/state/initialize" in msg for msg in log_messages)
