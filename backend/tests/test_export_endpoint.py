"""
Integration Tests for Configuration Export API Endpoint

This module tests the /api/state/export endpoint to ensure it correctly
handles requests and returns properly formatted configuration JSON.
"""

import json
import pytest


class TestExportEndpoint:
    """Integration tests for the /api/state/export endpoint."""
    
    def test_export_valid_configuration(self, client):
        """Test exporting a valid configuration."""
        request_data = {
            "state": {
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {
                "T1": 50.0,
                "T2": 30.0,
                "depolarizing_rate": 0.01,
                "readout_error": 0.05
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        
        response = client.post(
            '/api/state/export',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'configuration' in data
        
        # Parse the configuration JSON
        config = json.loads(data['configuration'])
        
        # Verify all required fields are present
        assert 'version' in config
        assert 'initial_state' in config
        assert 'noise_parameters' in config
        assert 'simulation_settings' in config
        
        # Verify initial_state structure
        assert 'type' in config['initial_state']
        assert 'alpha' in config['initial_state']
        assert 'beta' in config['initial_state']
        assert 'real' in config['initial_state']['alpha']
        assert 'imag' in config['initial_state']['alpha']
        assert 'real' in config['initial_state']['beta']
        assert 'imag' in config['initial_state']['beta']
        
        # Verify noise_parameters structure
        assert 'T1' in config['noise_parameters']
        assert 'T2' in config['noise_parameters']
        assert 'depolarizing_rate' in config['noise_parameters']
        assert 'readout_error' in config['noise_parameters']
        
        # Verify simulation_settings structure
        assert 'time_step' in config['simulation_settings']
        assert 'time_scale' in config['simulation_settings']
        assert 'max_time' in config['simulation_settings']
    
    def test_export_missing_state(self, client):
        """Test export with missing state field."""
        request_data = {
            "noise_params": {
                "T1": 50.0,
                "T2": 30.0
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        
        response = client.post(
            '/api/state/export',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'state' in data['details'].lower()
    
    def test_export_missing_noise_params(self, client):
        """Test export with missing noise_params field."""
        request_data = {
            "state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        
        response = client.post(
            '/api/state/export',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'noise_params' in data['details'].lower()
    
    def test_export_missing_simulation_settings(self, client):
        """Test export with missing simulation_settings field."""
        request_data = {
            "state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {
                "T1": 50.0,
                "T2": 30.0
            }
        }
        
        response = client.post(
            '/api/state/export',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'simulation_settings' in data['details'].lower()
    
    def test_export_invalid_state(self, client):
        """Test export with invalid state data."""
        request_data = {
            "state": {
                "alpha": {"real": "not_a_number", "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {
                "T1": 50.0,
                "T2": 30.0
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        
        response = client.post(
            '/api/state/export',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_export_invalid_noise_params(self, client):
        """Test export with invalid noise parameters."""
        request_data = {
            "state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {
                "T1": -50.0,  # Invalid: negative T1
                "T2": 30.0
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        
        response = client.post(
            '/api/state/export',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_export_missing_time_step(self, client):
        """Test export with missing time_step in simulation_settings."""
        request_data = {
            "state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {
                "T1": 50.0,
                "T2": 30.0
            },
            "simulation_settings": {
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        
        response = client.post(
            '/api/state/export',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'time_step' in data['details'].lower()
    
    def test_export_invalid_time_step(self, client):
        """Test export with invalid time_step value."""
        request_data = {
            "state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {
                "T1": 50.0,
                "T2": 30.0
            },
            "simulation_settings": {
                "time_step": -0.1,  # Invalid: negative
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        
        response = client.post(
            '/api/state/export',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'time_step' in data['details'].lower()
    
    def test_export_non_json_request(self, client):
        """Test export with non-JSON request body."""
        response = client.post(
            '/api/state/export',
            data='not json',
            content_type='text/plain'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'json' in data['details'].lower()
    
    def test_export_ground_state(self, client):
        """Test exporting ground state |0⟩."""
        request_data = {
            "state": {
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {
                "T1": 100.0,
                "T2": 50.0,
                "depolarizing_rate": 0.0,
                "readout_error": 0.0
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 100.0
            }
        }
        
        response = client.post(
            '/api/state/export',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        config = json.loads(data['configuration'])
        
        # Verify ground state
        assert abs(config['initial_state']['alpha']['real'] - 1.0) < 1e-6
        assert abs(config['initial_state']['alpha']['imag']) < 1e-6
        assert abs(config['initial_state']['beta']['real']) < 1e-6
        assert abs(config['initial_state']['beta']['imag']) < 1e-6
    
    def test_export_complex_superposition(self, client):
        """Test exporting complex superposition state."""
        request_data = {
            "state": {
                "alpha": {"real": 0.6, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.8},
                "coherence": 1.0,
                "timestamp": 0.0
            },
            "noise_params": {
                "T1": 50.0,
                "T2": 30.0,
                "depolarizing_rate": 0.01,
                "readout_error": 0.05
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        
        response = client.post(
            '/api/state/export',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        config = json.loads(data['configuration'])
        
        # Verify complex amplitudes are preserved
        assert abs(config['initial_state']['alpha']['real'] - 0.6) < 1e-6
        assert abs(config['initial_state']['beta']['imag'] - 0.8) < 1e-6
