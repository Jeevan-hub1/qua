"""
Unit Tests for State Management API Endpoints

This module tests the REST API endpoints for quantum state initialization,
ensuring proper input validation, error handling, and response formatting.
"""

import pytest
import json
import numpy as np


class TestStateInitializeEndpoint:
    """Tests for POST /api/state/initialize endpoint."""
    
    def test_initialize_ground_state(self, client):
        """Test initialization of ground state |0⟩."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify response structure
        assert 'state' in data
        assert 'bloch_coords' in data
        assert 'notation' in data
        
        # Verify state values for |0⟩
        assert data['state']['alpha']['real'] == pytest.approx(1.0, abs=1e-6)
        assert data['state']['alpha']['imag'] == pytest.approx(0.0, abs=1e-6)
        assert data['state']['beta']['real'] == pytest.approx(0.0, abs=1e-6)
        assert data['state']['beta']['imag'] == pytest.approx(0.0, abs=1e-6)
        assert data['state']['coherence'] == pytest.approx(1.0, abs=1e-6)
        
        # Verify Bloch coordinates for |0⟩ (north pole)
        assert data['bloch_coords']['x'] == pytest.approx(0.0, abs=1e-6)
        assert data['bloch_coords']['y'] == pytest.approx(0.0, abs=1e-6)
        assert data['bloch_coords']['z'] == pytest.approx(1.0, abs=1e-6)
        
        # Verify notation
        assert '|0⟩' in data['notation']
    
    def test_initialize_excited_state(self, client):
        """Test initialization of excited state |1⟩."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|1>'}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify state values for |1⟩
        assert data['state']['alpha']['real'] == pytest.approx(0.0, abs=1e-6)
        assert data['state']['alpha']['imag'] == pytest.approx(0.0, abs=1e-6)
        assert data['state']['beta']['real'] == pytest.approx(1.0, abs=1e-6)
        assert data['state']['beta']['imag'] == pytest.approx(0.0, abs=1e-6)
        
        # Verify Bloch coordinates for |1⟩ (south pole)
        assert data['bloch_coords']['x'] == pytest.approx(0.0, abs=1e-6)
        assert data['bloch_coords']['y'] == pytest.approx(0.0, abs=1e-6)
        assert data['bloch_coords']['z'] == pytest.approx(-1.0, abs=1e-6)
        
        # Verify notation
        assert '|1⟩' in data['notation']
    
    def test_initialize_plus_state(self, client):
        """Test initialization of plus state |+⟩."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify state values for |+⟩ = (1/√2)(|0⟩ + |1⟩)
        expected_val = 1.0 / np.sqrt(2)
        assert data['state']['alpha']['real'] == pytest.approx(expected_val, abs=1e-6)
        assert data['state']['alpha']['imag'] == pytest.approx(0.0, abs=1e-6)
        assert data['state']['beta']['real'] == pytest.approx(expected_val, abs=1e-6)
        assert data['state']['beta']['imag'] == pytest.approx(0.0, abs=1e-6)
        
        # Verify Bloch coordinates for |+⟩ (positive x-axis)
        assert data['bloch_coords']['x'] == pytest.approx(1.0, abs=1e-6)
        assert data['bloch_coords']['y'] == pytest.approx(0.0, abs=1e-6)
        assert data['bloch_coords']['z'] == pytest.approx(0.0, abs=1e-6)
    
    def test_initialize_minus_state(self, client):
        """Test initialization of minus state |−⟩."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|->'}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify state values for |−⟩ = (1/√2)(|0⟩ - |1⟩)
        expected_val = 1.0 / np.sqrt(2)
        assert data['state']['alpha']['real'] == pytest.approx(expected_val, abs=1e-6)
        assert data['state']['alpha']['imag'] == pytest.approx(0.0, abs=1e-6)
        assert data['state']['beta']['real'] == pytest.approx(-expected_val, abs=1e-6)
        assert data['state']['beta']['imag'] == pytest.approx(0.0, abs=1e-6)
        
        # Verify Bloch coordinates for |−⟩ (negative x-axis)
        assert data['bloch_coords']['x'] == pytest.approx(-1.0, abs=1e-6)
        assert data['bloch_coords']['y'] == pytest.approx(0.0, abs=1e-6)
        assert data['bloch_coords']['z'] == pytest.approx(0.0, abs=1e-6)
    
    def test_initialize_custom_state_equator(self, client):
        """Test initialization of custom state on equator."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'theta': np.pi / 2,  # Equator
                'phi': 0.0
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # For θ=π/2, φ=0: |ψ⟩ = (1/√2)|0⟩ + (1/√2)|1⟩ = |+⟩
        expected_val = 1.0 / np.sqrt(2)
        assert data['state']['alpha']['real'] == pytest.approx(expected_val, abs=1e-6)
        assert data['state']['beta']['real'] == pytest.approx(expected_val, abs=1e-6)
        
        # Should be on positive x-axis
        assert data['bloch_coords']['x'] == pytest.approx(1.0, abs=1e-6)
        assert data['bloch_coords']['z'] == pytest.approx(0.0, abs=1e-6)
    
    def test_initialize_custom_state_with_phase(self, client):
        """Test initialization of custom state with non-zero phase."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'theta': np.pi / 2,
                'phi': np.pi / 2  # 90 degree phase
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # For θ=π/2, φ=π/2: |ψ⟩ = (1/√2)|0⟩ + i(1/√2)|1⟩
        expected_val = 1.0 / np.sqrt(2)
        assert data['state']['alpha']['real'] == pytest.approx(expected_val, abs=1e-6)
        assert data['state']['beta']['real'] == pytest.approx(0.0, abs=1e-6)
        assert data['state']['beta']['imag'] == pytest.approx(expected_val, abs=1e-6)
        
        # Should be on positive y-axis
        assert data['bloch_coords']['x'] == pytest.approx(0.0, abs=1e-6)
        assert data['bloch_coords']['y'] == pytest.approx(1.0, abs=1e-6)
        assert data['bloch_coords']['z'] == pytest.approx(0.0, abs=1e-6)
    
    def test_initialize_with_custom_coherence(self, client):
        """Test initialization with custom coherence value."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': '|0>',
                'coherence': 0.5
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['state']['coherence'] == pytest.approx(0.5, abs=1e-6)
        
        # Bloch coordinates should be scaled by coherence
        assert data['bloch_coords']['z'] == pytest.approx(0.5, abs=1e-6)
    
    def test_initialize_with_custom_timestamp(self, client):
        """Test initialization with custom timestamp."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': '|0>',
                'timestamp': 10.5
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['state']['timestamp'] == pytest.approx(10.5, abs=1e-6)
    
    def test_missing_state_type(self, client):
        """Test error handling when state_type is missing."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'state_type' in data['details'].lower()
    
    def test_invalid_state_type(self, client):
        """Test error handling for invalid state_type."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': 'invalid'}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'Invalid state_type' in data['error']
    
    def test_custom_state_missing_theta(self, client):
        """Test error handling when theta is missing for custom state."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'phi': 0.0
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'theta' in data['details'].lower()
    
    def test_custom_state_missing_phi(self, client):
        """Test error handling when phi is missing for custom state."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'theta': 1.57
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'phi' in data['details'].lower()
    
    def test_invalid_theta_type(self, client):
        """Test error handling for non-numeric theta."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'theta': 'not_a_number',
                'phi': 0.0
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'theta' in data['details'].lower()
    
    def test_invalid_phi_type(self, client):
        """Test error handling for non-numeric phi."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'theta': 1.57,
                'phi': 'not_a_number'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'phi' in data['details'].lower()
    
    def test_invalid_coherence_range(self, client):
        """Test error handling for coherence outside [0, 1] range."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': '|0>',
                'coherence': 1.5
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'coherence' in data['details'].lower()
    
    def test_negative_timestamp(self, client):
        """Test error handling for negative timestamp."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': '|0>',
                'timestamp': -5.0
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'timestamp' in data['details'].lower()
    
    def test_non_json_request(self, client):
        """Test error handling for non-JSON request."""
        response = client.post(
            '/api/state/initialize',
            data='not json',
            content_type='text/plain'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'JSON' in data['details']
    
    def test_theta_clamping(self, client):
        """Test that theta values outside [0, π] are clamped."""
        # Test theta > π
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'theta': 2 * np.pi,  # Should be clamped to π
                'phi': 0.0
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # θ=π gives |1⟩ state (south pole)
        assert data['bloch_coords']['z'] == pytest.approx(-1.0, abs=1e-6)
    
    def test_phi_wrapping(self, client):
        """Test that phi values are wrapped to [0, 2π]."""
        # Test phi > 2π
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'theta': np.pi / 2,
                'phi': 3 * np.pi  # Should wrap to π
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # φ=π gives |−⟩ state (negative x-axis)
        assert data['bloch_coords']['x'] == pytest.approx(-1.0, abs=1e-6)
    
    def test_state_normalization(self, client):
        """Test that returned states are properly normalized."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'theta': 1.0,
                'phi': 0.5
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify normalization: |α|² + |β|² = 1
        alpha_real = data['state']['alpha']['real']
        alpha_imag = data['state']['alpha']['imag']
        beta_real = data['state']['beta']['real']
        beta_imag = data['state']['beta']['imag']
        
        norm_squared = (alpha_real**2 + alpha_imag**2 + 
                       beta_real**2 + beta_imag**2)
        
        assert norm_squared == pytest.approx(1.0, abs=1e-6)
    
    def test_bloch_sphere_constraint(self, client):
        """Test that Bloch coordinates satisfy x² + y² + z² ≤ 1."""
        response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'theta': 0.8,
                'phi': 1.2,
                'coherence': 0.7
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        x = data['bloch_coords']['x']
        y = data['bloch_coords']['y']
        z = data['bloch_coords']['z']
        
        radius_squared = x**2 + y**2 + z**2
        
        # For coherence < 1, radius should be less than 1
        assert radius_squared <= 1.0 + 1e-6
        assert radius_squared == pytest.approx(0.7**2, abs=1e-6)



class TestStateEvolveEndpoint:
    """Tests for POST /api/state/evolve endpoint."""
    
    def test_evolve_basic(self, client):
        """Test basic state evolution with T1 and T2 noise."""
        # Initialize a |+⟩ state
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        # Evolve the state
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0
                },
                'num_steps': 10
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify response structure
        assert 'final_state' in data
        assert 'computation_time_ms' in data
        # bloch_coords is optional now (only included if include_bloch_coords=true)
        
        # Verify final state structure
        assert 'alpha' in data['final_state']
        assert 'beta' in data['final_state']
        assert 'coherence' in data['final_state']
        assert 'timestamp' in data['final_state']
        
        # Verify timestamp increased
        assert data['final_state']['timestamp'] > initial_state['timestamp']
        
        # Verify computation time is reasonable (<50ms target)
        assert data['computation_time_ms'] < 100  # Allow some margin
    
    def test_evolve_with_trajectory(self, client):
        """Test state evolution with trajectory return."""
        # Initialize a |0⟩ state
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        # Evolve with trajectory
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0
                },
                'num_steps': 5,
                'return_trajectory': True
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify trajectory is present
        assert 'trajectory' in data
        assert isinstance(data['trajectory'], list)
        
        # Should have num_steps + 1 points (initial + 5 evolved)
        assert len(data['trajectory']) == 6
        
        # Verify trajectory structure
        for point in data['trajectory']:
            assert 'time' in point
            assert 'bloch_coords' in point
            assert 'coherence' in point
            assert 'x' in point['bloch_coords']
            assert 'y' in point['bloch_coords']
            assert 'z' in point['bloch_coords']
        
        # Verify time increases monotonically
        times = [point['time'] for point in data['trajectory']]
        assert all(times[i] < times[i+1] for i in range(len(times)-1))
    
    def test_evolve_with_depolarizing_noise(self, client):
        """Test evolution with depolarizing noise."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0,
                    'depolarizing_rate': 0.01
                },
                'num_steps': 10
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Should have final state
        assert 'final_state' in data
    
    def test_evolve_custom_dt(self, client):
        """Test evolution with custom time step."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0
                },
                'num_steps': 10,
                'dt': 0.5  # Custom time step
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify timestamp increased by num_steps * dt
        expected_time = initial_state['timestamp'] + 10 * 0.5
        assert data['final_state']['timestamp'] == pytest.approx(expected_time, abs=1e-6)
    
    def test_evolve_state_normalization(self, client):
        """Test that evolved states remain normalized."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0
                },
                'num_steps': 100
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify normalization: |α|² + |β|² = 1
        alpha_real = data['final_state']['alpha']['real']
        alpha_imag = data['final_state']['alpha']['imag']
        beta_real = data['final_state']['beta']['real']
        beta_imag = data['final_state']['beta']['imag']
        
        norm_squared = (alpha_real**2 + alpha_imag**2 + 
                       beta_real**2 + beta_imag**2)
        
        assert norm_squared == pytest.approx(1.0, abs=1e-6)
    
    def test_evolve_missing_current_state(self, client):
        """Test error handling when current_state is missing."""
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'noise_params': {'T1': 50.0, 'T2': 30.0},
                'num_steps': 10
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'current_state' in data['details'].lower()
    
    def test_evolve_missing_noise_params(self, client):
        """Test error handling when noise_params is missing."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'num_steps': 10
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'noise_params' in data['details'].lower()
    
    def test_evolve_missing_num_steps(self, client):
        """Test error handling when num_steps is missing."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {'T1': 50.0, 'T2': 30.0}
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'num_steps' in data['details'].lower()
    
    def test_evolve_invalid_state_structure(self, client):
        """Test error handling for invalid state structure."""
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': {'invalid': 'structure'},
                'noise_params': {'T1': 50.0, 'T2': 30.0},
                'num_steps': 10
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_evolve_missing_T1(self, client):
        """Test error handling when T1 is missing."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {'T2': 30.0},
                'num_steps': 10
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'T1' in data['details']
    
    def test_evolve_missing_T2(self, client):
        """Test error handling when T2 is missing."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {'T1': 50.0},
                'num_steps': 10
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'T2' in data['details']
    
    def test_evolve_invalid_T1(self, client):
        """Test error handling for invalid T1 value."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {'T1': -10.0, 'T2': 30.0},
                'num_steps': 10
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'T1' in data['details']
    
    def test_evolve_invalid_num_steps(self, client):
        """Test error handling for invalid num_steps."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {'T1': 50.0, 'T2': 30.0},
                'num_steps': -5
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'num_steps' in data['details']
    
    def test_evolve_num_steps_too_large(self, client):
        """Test error handling for num_steps exceeding limit."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {'T1': 50.0, 'T2': 30.0},
                'num_steps': 20000
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'num_steps' in data['details']
    
    def test_evolve_invalid_dt(self, client):
        """Test error handling for invalid dt value."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {'T1': 50.0, 'T2': 30.0},
                'num_steps': 10,
                'dt': -0.1
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'dt' in data['details']
    
    def test_evolve_non_json_request(self, client):
        """Test error handling for non-JSON request."""
        response = client.post(
            '/api/state/evolve',
            data='not json',
            content_type='text/plain'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'JSON' in data['details']
    
    def test_evolve_performance_target(self, client):
        """Test that evolution meets <50ms performance target for typical requests."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        
        # Test with typical parameters
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0,
                    'depolarizing_rate': 0.01
                },
                'num_steps': 10
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify computation time meets target
        # Allow some margin for test environment variability
        assert data['computation_time_ms'] < 50
    
    def test_evolve_coherence_decreases(self, client):
        """Test that coherence decreases under noise."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        initial_state = init_response.get_json()['state']
        initial_coherence = initial_state['coherence']
        
        response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': initial_state,
                'noise_params': {
                    'T1': 10.0,  # Short T1 for faster decoherence
                    'T2': 5.0    # Short T2 for faster decoherence
                },
                'num_steps': 100  # Increased steps to ensure visible decoherence
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        final_coherence = data['final_state']['coherence']
        
        # Coherence should decrease under noise (allow small tolerance for numerical precision)
        assert final_coherence <= initial_coherence



class TestStateMeasureEndpoint:
    """Tests for POST /api/state/measure endpoint."""
    
    def test_measure_ground_state(self, client):
        """Test measurement of ground state |0⟩ should always give 0."""
        # Initialize ground state
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        # Measure with no readout error
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': 100
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify response structure
        assert 'outcomes' in data
        assert 'probabilities' in data
        assert 'num_shots' in data
        assert 'readout_error' in data
        
        # For |0⟩ state, should get all 0 outcomes
        assert data['outcomes']['0'] == 100
        assert data['outcomes']['1'] == 0
        assert data['probabilities']['0'] == pytest.approx(1.0, abs=1e-6)
        assert data['probabilities']['1'] == pytest.approx(0.0, abs=1e-6)
        assert data['num_shots'] == 100
        assert data['readout_error'] == 0.0
    
    def test_measure_excited_state(self, client):
        """Test measurement of excited state |1⟩ should always give 1."""
        # Initialize excited state
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|1>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        # Measure with no readout error
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': 100
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # For |1⟩ state, should get all 1 outcomes
        assert data['outcomes']['0'] == 0
        assert data['outcomes']['1'] == 100
        assert data['probabilities']['0'] == pytest.approx(0.0, abs=1e-6)
        assert data['probabilities']['1'] == pytest.approx(1.0, abs=1e-6)

    
    def test_measure_plus_state(self, client):
        """Test measurement of |+⟩ state should give ~50/50 distribution."""
        # Initialize |+⟩ state
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        # Measure many times to verify statistics
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': 1000
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # For |+⟩ state, should get approximately 50/50 distribution
        # Allow for statistical variation (use 3-sigma bounds)
        # For 1000 shots, standard deviation is sqrt(1000 * 0.5 * 0.5) ≈ 15.8
        # 3-sigma is about 47 shots, so we expect 500 ± 50
        assert 450 <= data['outcomes']['0'] <= 550
        assert 450 <= data['outcomes']['1'] <= 550
        assert data['probabilities']['0'] == pytest.approx(0.5, abs=0.05)
        assert data['probabilities']['1'] == pytest.approx(0.5, abs=0.05)
    
    def test_measure_with_readout_error(self, client):
        """Test measurement with readout error flips outcomes."""
        # Initialize ground state |0⟩
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        # Measure with 10% readout error
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'readout_error': 0.1,
                'num_shots': 1000
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # With 10% readout error, should get ~10% wrong outcomes
        # For |0⟩ state, should get ~90% 0s and ~10% 1s
        # Allow for statistical variation
        assert 850 <= data['outcomes']['0'] <= 950
        assert 50 <= data['outcomes']['1'] <= 150
        assert data['probabilities']['0'] == pytest.approx(0.9, abs=0.05)
        assert data['probabilities']['1'] == pytest.approx(0.1, abs=0.05)
        assert data['readout_error'] == 0.1

    
    def test_measure_custom_state(self, client):
        """Test measurement of custom state with known probabilities."""
        # Initialize custom state with theta=π/3 (60 degrees from north pole)
        # This gives P(0) = cos²(θ/2) = cos²(π/6) = 3/4 = 0.75
        # and P(1) = sin²(θ/2) = sin²(π/6) = 1/4 = 0.25
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({
                'state_type': 'custom',
                'theta': np.pi / 3,
                'phi': 0.0
            }),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        # Measure many times
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': 1000
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Should get approximately 75% 0s and 25% 1s
        # Allow for statistical variation
        assert 700 <= data['outcomes']['0'] <= 800
        assert 200 <= data['outcomes']['1'] <= 300
        assert data['probabilities']['0'] == pytest.approx(0.75, abs=0.05)
        assert data['probabilities']['1'] == pytest.approx(0.25, abs=0.05)
    
    def test_measure_large_num_shots(self, client):
        """Test measurement with large number of shots."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        # Measure with 10000 shots
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': 10000
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # With more shots, should get closer to 50/50
        # Standard deviation is sqrt(10000 * 0.5 * 0.5) = 50
        # 3-sigma is 150, so expect 5000 ± 150
        assert 4850 <= data['outcomes']['0'] <= 5150
        assert 4850 <= data['outcomes']['1'] <= 5150
        assert data['num_shots'] == 10000

    
    def test_measure_missing_state(self, client):
        """Test error handling when state is missing."""
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'num_shots': 100
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'state' in data['details'].lower()
    
    def test_measure_missing_num_shots(self, client):
        """Test error handling when num_shots is missing."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'num_shots' in data['details'].lower()
    
    def test_measure_invalid_state_structure(self, client):
        """Test error handling for invalid state structure."""
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': {'invalid': 'structure'},
                'num_shots': 100
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_measure_invalid_num_shots_type(self, client):
        """Test error handling for non-integer num_shots."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': 'not_a_number'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'num_shots' in data['details']

    
    def test_measure_negative_num_shots(self, client):
        """Test error handling for negative num_shots."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': -100
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'num_shots' in data['details']
    
    def test_measure_zero_num_shots(self, client):
        """Test error handling for zero num_shots."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': 0
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'num_shots' in data['details']
    
    def test_measure_num_shots_too_large(self, client):
        """Test error handling for num_shots exceeding limit."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': 2000000  # Exceeds 1000000 limit
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'num_shots' in data['details']

    
    def test_measure_invalid_readout_error_type(self, client):
        """Test error handling for non-numeric readout_error."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'readout_error': 'not_a_number',
                'num_shots': 100
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'readout_error' in data['details']
    
    def test_measure_readout_error_out_of_range(self, client):
        """Test error handling for readout_error outside [0, 1] range."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|0>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        # Test readout_error > 1
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'readout_error': 1.5,
                'num_shots': 100
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'readout_error' in data['details']
        
        # Test readout_error < 0
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'readout_error': -0.1,
                'num_shots': 100
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'readout_error' in data['details']
    
    def test_measure_non_json_request(self, client):
        """Test error handling for non-JSON request."""
        response = client.post(
            '/api/state/measure',
            data='not json',
            content_type='text/plain'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'JSON' in data['details']
    
    def test_measure_probability_sum(self, client):
        """Test that probabilities sum to 1.0."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': 1000
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Probabilities should sum to exactly 1.0
        prob_sum = data['probabilities']['0'] + data['probabilities']['1']
        assert prob_sum == pytest.approx(1.0, abs=1e-10)
    
    def test_measure_outcome_sum(self, client):
        """Test that outcome counts sum to num_shots."""
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        state = init_response.get_json()['state']
        
        num_shots = 1000
        response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': state,
                'num_shots': num_shots
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Outcome counts should sum to num_shots
        outcome_sum = data['outcomes']['0'] + data['outcomes']['1']
        assert outcome_sum == num_shots
