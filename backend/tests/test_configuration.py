"""
Tests for Configuration Export Module

This module tests the configuration export functionality, ensuring that
simulator configurations are correctly serialized to JSON format with all
required fields.
"""

import json
import pytest
import numpy as np
from hypothesis import given, strategies as st

from app.configuration import export_configuration
from models.quantum_state import QuantumState


class TestConfigurationExport:
    """Unit tests for configuration export functionality."""
    
    def test_export_basic_configuration(self):
        """Test exporting a basic configuration with all required fields."""
        # Create a simple |+⟩ state
        state = QuantumState(
            alpha=1.0 / np.sqrt(2),
            beta=1.0 / np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        
        noise_params = {
            'T1': 50.0,
            'T2': 30.0,
            'depolarizing_rate': 0.01,
            'readout_error': 0.05
        }
        
        simulation_settings = {
            'time_step': 0.1,
            'time_scale': 1.0,
            'max_time': 200.0
        }
        
        # Export configuration
        config_json = export_configuration(state, noise_params, simulation_settings)
        
        # Parse JSON to verify it's valid
        config = json.loads(config_json)
        
        # Verify version field
        assert 'version' in config
        assert config['version'] == '1.0'
        
        # Verify initial_state field
        assert 'initial_state' in config
        assert 'type' in config['initial_state']
        assert config['initial_state']['type'] == 'custom'
        assert 'alpha' in config['initial_state']
        assert 'beta' in config['initial_state']
        
        # Verify alpha has real and imag components
        assert 'real' in config['initial_state']['alpha']
        assert 'imag' in config['initial_state']['alpha']
        assert isinstance(config['initial_state']['alpha']['real'], (int, float))
        assert isinstance(config['initial_state']['alpha']['imag'], (int, float))
        
        # Verify beta has real and imag components
        assert 'real' in config['initial_state']['beta']
        assert 'imag' in config['initial_state']['beta']
        assert isinstance(config['initial_state']['beta']['real'], (int, float))
        assert isinstance(config['initial_state']['beta']['imag'], (int, float))
        
        # Verify noise_parameters field
        assert 'noise_parameters' in config
        assert 'T1' in config['noise_parameters']
        assert 'T2' in config['noise_parameters']
        assert 'depolarizing_rate' in config['noise_parameters']
        assert 'readout_error' in config['noise_parameters']
        
        # Verify noise parameter values
        assert config['noise_parameters']['T1'] == 50.0
        assert config['noise_parameters']['T2'] == 30.0
        assert config['noise_parameters']['depolarizing_rate'] == 0.01
        assert config['noise_parameters']['readout_error'] == 0.05
        
        # Verify simulation_settings field
        assert 'simulation_settings' in config
        assert 'time_step' in config['simulation_settings']
        assert 'time_scale' in config['simulation_settings']
        assert 'max_time' in config['simulation_settings']
        
        # Verify simulation settings values
        assert config['simulation_settings']['time_step'] == 0.1
        assert config['simulation_settings']['time_scale'] == 1.0
        assert config['simulation_settings']['max_time'] == 200.0
    
    def test_export_ground_state(self):
        """Test exporting configuration with ground state |0⟩."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0, timestamp=0.0)
        
        noise_params = {
            'T1': 100.0,
            'T2': 50.0,
            'depolarizing_rate': 0.0,
            'readout_error': 0.0
        }
        
        simulation_settings = {
            'time_step': 0.1,
            'time_scale': 1.0,
            'max_time': 100.0
        }
        
        config_json = export_configuration(state, noise_params, simulation_settings)
        config = json.loads(config_json)
        
        # Verify alpha is 1.0
        assert np.isclose(config['initial_state']['alpha']['real'], 1.0)
        assert np.isclose(config['initial_state']['alpha']['imag'], 0.0)
        
        # Verify beta is 0.0
        assert np.isclose(config['initial_state']['beta']['real'], 0.0)
        assert np.isclose(config['initial_state']['beta']['imag'], 0.0)
    
    def test_export_excited_state(self):
        """Test exporting configuration with excited state |1⟩."""
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0, timestamp=0.0)
        
        noise_params = {
            'T1': 100.0,
            'T2': 50.0,
            'depolarizing_rate': 0.0,
            'readout_error': 0.0
        }
        
        simulation_settings = {
            'time_step': 0.1,
            'time_scale': 1.0,
            'max_time': 100.0
        }
        
        config_json = export_configuration(state, noise_params, simulation_settings)
        config = json.loads(config_json)
        
        # Verify alpha is 0.0
        assert np.isclose(config['initial_state']['alpha']['real'], 0.0)
        assert np.isclose(config['initial_state']['alpha']['imag'], 0.0)
        
        # Verify beta is 1.0
        assert np.isclose(config['initial_state']['beta']['real'], 1.0)
        assert np.isclose(config['initial_state']['beta']['imag'], 0.0)
    
    def test_export_complex_state(self):
        """Test exporting configuration with complex amplitudes."""
        # State with complex beta: |ψ⟩ = (1/√2)|0⟩ + (i/√2)|1⟩
        state = QuantumState(
            alpha=1.0 / np.sqrt(2),
            beta=1.0j / np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        
        noise_params = {
            'T1': 50.0,
            'T2': 30.0,
            'depolarizing_rate': 0.01,
            'readout_error': 0.05
        }
        
        simulation_settings = {
            'time_step': 0.1,
            'time_scale': 1.0,
            'max_time': 200.0
        }
        
        config_json = export_configuration(state, noise_params, simulation_settings)
        config = json.loads(config_json)
        
        # Verify alpha (real)
        assert np.isclose(config['initial_state']['alpha']['real'], 1.0 / np.sqrt(2))
        assert np.isclose(config['initial_state']['alpha']['imag'], 0.0)
        
        # Verify beta (imaginary)
        assert np.isclose(config['initial_state']['beta']['real'], 0.0)
        assert np.isclose(config['initial_state']['beta']['imag'], 1.0 / np.sqrt(2))
    
    def test_export_with_default_noise_params(self):
        """Test exporting with missing noise parameters uses defaults."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0, timestamp=0.0)
        
        # Provide minimal noise params
        noise_params = {
            'T1': 50.0,
            'T2': 30.0
        }
        
        simulation_settings = {
            'time_step': 0.1,
            'time_scale': 1.0,
            'max_time': 200.0
        }
        
        config_json = export_configuration(state, noise_params, simulation_settings)
        config = json.loads(config_json)
        
        # Verify defaults are used for missing parameters
        assert config['noise_parameters']['depolarizing_rate'] == 0.0
        assert config['noise_parameters']['readout_error'] == 0.0
    
    def test_export_with_default_simulation_settings(self):
        """Test exporting with missing simulation settings uses defaults."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0, timestamp=0.0)
        
        noise_params = {
            'T1': 50.0,
            'T2': 30.0,
            'depolarizing_rate': 0.01,
            'readout_error': 0.05
        }
        
        # Provide minimal simulation settings
        simulation_settings = {}
        
        config_json = export_configuration(state, noise_params, simulation_settings)
        config = json.loads(config_json)
        
        # Verify defaults are used
        assert config['simulation_settings']['time_step'] == 0.1
        assert config['simulation_settings']['time_scale'] == 1.0
        assert config['simulation_settings']['max_time'] == 200.0
    
    def test_export_json_is_human_readable(self):
        """Test that exported JSON is formatted for human readability."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0, timestamp=0.0)
        
        noise_params = {
            'T1': 50.0,
            'T2': 30.0,
            'depolarizing_rate': 0.01,
            'readout_error': 0.05
        }
        
        simulation_settings = {
            'time_step': 0.1,
            'time_scale': 1.0,
            'max_time': 200.0
        }
        
        config_json = export_configuration(state, noise_params, simulation_settings)
        
        # Verify JSON has indentation (human-readable)
        assert '\n' in config_json  # Multi-line
        assert '  ' in config_json  # Indentation
        
        # Verify it can be parsed
        config = json.loads(config_json)
        assert config is not None


class TestConfigurationExportProperties:
    """Property-based tests for configuration export."""
    
    @given(
        alpha_real=st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False),
        alpha_imag=st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False),
        beta_real=st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False),
        beta_imag=st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False),
        T1=st.floats(min_value=1.0, max_value=1000.0, allow_nan=False, allow_infinity=False),
        T2=st.floats(min_value=0.5, max_value=500.0, allow_nan=False, allow_infinity=False),
        depolarizing_rate=st.floats(min_value=0.0, max_value=0.1, allow_nan=False, allow_infinity=False),
        readout_error=st.floats(min_value=0.0, max_value=0.2, allow_nan=False, allow_infinity=False),
        time_step=st.floats(min_value=0.01, max_value=1.0, allow_nan=False, allow_infinity=False),
        time_scale=st.floats(min_value=0.1, max_value=10.0, allow_nan=False, allow_infinity=False),
        max_time=st.floats(min_value=10.0, max_value=1000.0, allow_nan=False, allow_infinity=False)
    )
    def test_export_completeness_property(
        self,
        alpha_real, alpha_imag,
        beta_real, beta_imag,
        T1, T2,
        depolarizing_rate, readout_error,
        time_step, time_scale, max_time
    ):
        """
        Feature: quantum-fragility-simulator, Property 10: Configuration Export Completeness
        
        For any simulator state, exporting the configuration must produce a JSON object
        containing all required fields: initial_state (with alpha and beta),
        noise_parameters (T1, T2, depolarizing_rate, readout_error), and
        simulation_settings (time_step, time_scale, max_time).
        
        **Validates: Requirements 13.3**
        """
        # Create quantum state with random amplitudes
        alpha = complex(alpha_real, alpha_imag)
        beta = complex(beta_real, beta_imag)
        
        # Normalize to ensure valid quantum state
        norm = np.sqrt(abs(alpha)**2 + abs(beta)**2)
        if norm < 1e-10:
            # Skip degenerate case
            return
        
        alpha = alpha / norm
        beta = beta / norm
        
        state = QuantumState(alpha=alpha, beta=beta, coherence=1.0, timestamp=0.0)
        
        # Create noise parameters
        noise_params = {
            'T1': T1,
            'T2': min(T2, 2 * T1),  # Enforce T2 <= 2*T1 constraint
            'depolarizing_rate': depolarizing_rate,
            'readout_error': readout_error
        }
        
        # Create simulation settings
        simulation_settings = {
            'time_step': time_step,
            'time_scale': time_scale,
            'max_time': max_time
        }
        
        # Export configuration
        config_json = export_configuration(state, noise_params, simulation_settings)
        
        # Parse JSON
        config = json.loads(config_json)
        
        # Property: All required fields must be present
        
        # Check version field
        assert 'version' in config, "Missing 'version' field"
        
        # Check initial_state field and its components
        assert 'initial_state' in config, "Missing 'initial_state' field"
        assert 'type' in config['initial_state'], "Missing 'type' in initial_state"
        assert 'alpha' in config['initial_state'], "Missing 'alpha' in initial_state"
        assert 'beta' in config['initial_state'], "Missing 'beta' in initial_state"
        
        # Check alpha components
        assert 'real' in config['initial_state']['alpha'], "Missing 'real' in alpha"
        assert 'imag' in config['initial_state']['alpha'], "Missing 'imag' in alpha"
        
        # Check beta components
        assert 'real' in config['initial_state']['beta'], "Missing 'real' in beta"
        assert 'imag' in config['initial_state']['beta'], "Missing 'imag' in beta"
        
        # Check noise_parameters field and its components
        assert 'noise_parameters' in config, "Missing 'noise_parameters' field"
        assert 'T1' in config['noise_parameters'], "Missing 'T1' in noise_parameters"
        assert 'T2' in config['noise_parameters'], "Missing 'T2' in noise_parameters"
        assert 'depolarizing_rate' in config['noise_parameters'], "Missing 'depolarizing_rate'"
        assert 'readout_error' in config['noise_parameters'], "Missing 'readout_error'"
        
        # Check simulation_settings field and its components
        assert 'simulation_settings' in config, "Missing 'simulation_settings' field"
        assert 'time_step' in config['simulation_settings'], "Missing 'time_step'"
        assert 'time_scale' in config['simulation_settings'], "Missing 'time_scale'"
        assert 'max_time' in config['simulation_settings'], "Missing 'max_time'"
        
        # Verify all values are numeric (not NaN or Infinity)
        assert np.isfinite(config['initial_state']['alpha']['real'])
        assert np.isfinite(config['initial_state']['alpha']['imag'])
        assert np.isfinite(config['initial_state']['beta']['real'])
        assert np.isfinite(config['initial_state']['beta']['imag'])
        assert np.isfinite(config['noise_parameters']['T1'])
        assert np.isfinite(config['noise_parameters']['T2'])
        assert np.isfinite(config['noise_parameters']['depolarizing_rate'])
        assert np.isfinite(config['noise_parameters']['readout_error'])
        assert np.isfinite(config['simulation_settings']['time_step'])
        assert np.isfinite(config['simulation_settings']['time_scale'])
        assert np.isfinite(config['simulation_settings']['max_time'])
    
    @given(
        alpha_real=st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False),
        alpha_imag=st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False),
        beta_real=st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False),
        beta_imag=st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False)
    )
    def test_export_preserves_state_values(
        self,
        alpha_real, alpha_imag,
        beta_real, beta_imag
    ):
        """
        Test that exported configuration preserves quantum state values.
        
        For any quantum state, the exported configuration must contain
        alpha and beta values that match the original state within
        numerical precision.
        """
        # Create quantum state with random amplitudes
        alpha = complex(alpha_real, alpha_imag)
        beta = complex(beta_real, beta_imag)
        
        # Normalize to ensure valid quantum state
        norm = np.sqrt(abs(alpha)**2 + abs(beta)**2)
        if norm < 1e-10:
            # Skip degenerate case
            return
        
        alpha = alpha / norm
        beta = beta / norm
        
        state = QuantumState(alpha=alpha, beta=beta, coherence=1.0, timestamp=0.0)
        
        noise_params = {
            'T1': 50.0,
            'T2': 30.0,
            'depolarizing_rate': 0.01,
            'readout_error': 0.05
        }
        
        simulation_settings = {
            'time_step': 0.1,
            'time_scale': 1.0,
            'max_time': 200.0
        }
        
        # Export configuration
        config_json = export_configuration(state, noise_params, simulation_settings)
        config = json.loads(config_json)
        
        # Property: Exported values must match original state
        exported_alpha = complex(
            config['initial_state']['alpha']['real'],
            config['initial_state']['alpha']['imag']
        )
        exported_beta = complex(
            config['initial_state']['beta']['real'],
            config['initial_state']['beta']['imag']
        )
        
        # Verify values match within numerical precision
        assert np.isclose(exported_alpha, state.alpha, atol=1e-10)
        assert np.isclose(exported_beta, state.beta, atol=1e-10)
