"""
Tests for Configuration Import Module

This module tests the configuration import functionality, ensuring that
JSON configurations are correctly validated and parsed, with comprehensive
error handling for malformed or invalid inputs.
"""

import json
import pytest
import numpy as np
from hypothesis import given, strategies as st

from app.configuration import import_configuration, export_configuration, ConfigurationError
from models.quantum_state import QuantumState


class TestConfigurationImport:
    """Unit tests for configuration import functionality."""
    
    def test_import_basic_configuration(self):
        """Test importing a basic valid configuration."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "noise_parameters": {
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
        """
        
        state, noise_params, sim_settings = import_configuration(config_json)
        
        # Verify state
        assert isinstance(state, QuantumState)
        assert np.isclose(abs(state.alpha), 0.707, atol=0.01)
        assert np.isclose(abs(state.beta), 0.707, atol=0.01)
        
        # Verify noise parameters
        assert noise_params['T1'] == 50.0
        assert noise_params['T2'] == 30.0
        assert noise_params['depolarizing_rate'] == 0.01
        assert noise_params['readout_error'] == 0.05
        
        # Verify simulation settings
        assert sim_settings['time_step'] == 0.1
        assert sim_settings['time_scale'] == 1.0
        assert sim_settings['max_time'] == 200.0
    
    def test_import_ground_state(self):
        """Test importing configuration with ground state |0⟩."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 1.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0}
            },
            "noise_parameters": {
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
        """
        
        state, noise_params, sim_settings = import_configuration(config_json)
        
        # Verify ground state
        assert np.isclose(abs(state.alpha), 1.0)
        assert np.isclose(abs(state.beta), 0.0)

    def test_import_complex_state(self):
        """Test importing configuration with complex amplitudes."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.707}
            },
            "noise_parameters": {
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
        """
        
        state, noise_params, sim_settings = import_configuration(config_json)
        
        # Verify complex state
        assert np.isclose(state.alpha.real, 0.707, atol=0.01)
        assert np.isclose(state.alpha.imag, 0.0, atol=0.01)
        assert np.isclose(state.beta.real, 0.0, atol=0.01)
        assert np.isclose(state.beta.imag, 0.707, atol=0.01)

    def test_import_malformed_json(self):
        """Test that malformed JSON raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0}
                # Missing comma here
                "beta": {"real": 0.707, "imag": 0.0}
            }
        }
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Malformed JSON" in str(exc_info.value)
    
    def test_import_missing_version(self):
        """Test that missing version field raises ConfigurationError."""
        config_json = """
        {
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "noise_parameters": {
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
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Missing required field: 'version'" in str(exc_info.value)

    def test_import_unsupported_version(self):
        """Test that unsupported version raises ConfigurationError."""
        config_json = """
        {
            "version": "2.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "noise_parameters": {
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
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Unsupported configuration version" in str(exc_info.value)

    def test_import_missing_initial_state(self):
        """Test that missing initial_state raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "noise_parameters": {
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
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Missing required field: 'initial_state'" in str(exc_info.value)
    
    def test_import_missing_alpha(self):
        """Test that missing alpha raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "noise_parameters": {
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
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Missing required field: 'initial_state.alpha'" in str(exc_info.value)

    def test_import_invalid_normalization(self):
        """Test that invalid normalization raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 2.0, "imag": 0.0},
                "beta": {"real": 2.0, "imag": 0.0}
            },
            "noise_parameters": {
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
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Normalization constraint violated" in str(exc_info.value)

    def test_import_zero_state(self):
        """Test that zero state raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.0, "imag": 0.0},
                "beta": {"real": 0.0, "imag": 0.0}
            },
            "noise_parameters": {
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
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Both amplitudes are zero" in str(exc_info.value)
    
    def test_import_missing_noise_parameters(self):
        """Test that missing noise_parameters raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Missing required field: 'noise_parameters'" in str(exc_info.value)

    def test_import_missing_T1(self):
        """Test that missing T1 raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "noise_parameters": {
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
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Missing required noise parameter fields" in str(exc_info.value)
        assert "T1" in str(exc_info.value)
    
    def test_import_invalid_T2_constraint(self):
        """Test that T2 > 2*T1 raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "noise_parameters": {
                "T1": 10.0,
                "T2": 50.0,
                "depolarizing_rate": 0.01,
                "readout_error": 0.05
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "T2" in str(exc_info.value)
        assert "2×T1" in str(exc_info.value)

    def test_import_negative_T1(self):
        """Test that negative T1 raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "noise_parameters": {
                "T1": -10.0,
                "T2": 5.0,
                "depolarizing_rate": 0.01,
                "readout_error": 0.05
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Invalid T1 value" in str(exc_info.value)
    
    def test_import_invalid_depolarizing_rate(self):
        """Test that depolarizing_rate > 1 raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "noise_parameters": {
                "T1": 50.0,
                "T2": 30.0,
                "depolarizing_rate": 1.5,
                "readout_error": 0.05
            },
            "simulation_settings": {
                "time_step": 0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Invalid depolarizing_rate value" in str(exc_info.value)

    def test_import_missing_simulation_settings(self):
        """Test that missing simulation_settings raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "noise_parameters": {
                "T1": 50.0,
                "T2": 30.0,
                "depolarizing_rate": 0.01,
                "readout_error": 0.05
            }
        }
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Missing required field: 'simulation_settings'" in str(exc_info.value)
    
    def test_import_negative_time_step(self):
        """Test that negative time_step raises ConfigurationError."""
        config_json = """
        {
            "version": "1.0",
            "initial_state": {
                "type": "custom",
                "alpha": {"real": 0.707, "imag": 0.0},
                "beta": {"real": 0.707, "imag": 0.0}
            },
            "noise_parameters": {
                "T1": 50.0,
                "T2": 30.0,
                "depolarizing_rate": 0.01,
                "readout_error": 0.05
            },
            "simulation_settings": {
                "time_step": -0.1,
                "time_scale": 1.0,
                "max_time": 200.0
            }
        }
        """
        
        with pytest.raises(ConfigurationError) as exc_info:
            import_configuration(config_json)
        
        assert "Invalid time_step value" in str(exc_info.value)


class TestConfigurationRoundTrip:
    """Tests for configuration export-import round-trip preservation."""

    def test_round_trip_ground_state(self):
        """Test that ground state survives export-import round trip."""
        # Create original state
        original_state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0, timestamp=0.0)
        original_noise = {
            'T1': 100.0,
            'T2': 50.0,
            'depolarizing_rate': 0.0,
            'readout_error': 0.0
        }
        original_sim = {
            'time_step': 0.1,
            'time_scale': 1.0,
            'max_time': 100.0
        }
        
        # Export
        config_json = export_configuration(original_state, original_noise, original_sim)
        
        # Import
        restored_state, restored_noise, restored_sim = import_configuration(config_json)
        
        # Verify state matches
        assert np.isclose(restored_state.alpha, original_state.alpha, atol=1e-10)
        assert np.isclose(restored_state.beta, original_state.beta, atol=1e-10)
        
        # Verify noise parameters match
        assert restored_noise['T1'] == original_noise['T1']
        assert restored_noise['T2'] == original_noise['T2']
        assert restored_noise['depolarizing_rate'] == original_noise['depolarizing_rate']
        assert restored_noise['readout_error'] == original_noise['readout_error']
        
        # Verify simulation settings match
        assert restored_sim['time_step'] == original_sim['time_step']
        assert restored_sim['time_scale'] == original_sim['time_scale']
        assert restored_sim['max_time'] == original_sim['max_time']

    def test_round_trip_superposition_state(self):
        """Test that superposition state survives export-import round trip."""
        # Create |+⟩ state
        original_state = QuantumState(
            alpha=1.0 / np.sqrt(2),
            beta=1.0 / np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        original_noise = {
            'T1': 50.0,
            'T2': 30.0,
            'depolarizing_rate': 0.01,
            'readout_error': 0.05
        }
        original_sim = {
            'time_step': 0.1,
            'time_scale': 1.0,
            'max_time': 200.0
        }
        
        # Export
        config_json = export_configuration(original_state, original_noise, original_sim)
        
        # Import
        restored_state, restored_noise, restored_sim = import_configuration(config_json)
        
        # Verify state matches within numerical precision
        assert np.isclose(restored_state.alpha, original_state.alpha, atol=1e-10)
        assert np.isclose(restored_state.beta, original_state.beta, atol=1e-10)

    def test_round_trip_complex_state(self):
        """Test that complex state survives export-import round trip."""
        # Create state with complex beta
        original_state = QuantumState(
            alpha=1.0 / np.sqrt(2),
            beta=1.0j / np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        original_noise = {
            'T1': 75.0,
            'T2': 40.0,
            'depolarizing_rate': 0.02,
            'readout_error': 0.03
        }
        original_sim = {
            'time_step': 0.05,
            'time_scale': 2.0,
            'max_time': 150.0
        }
        
        # Export
        config_json = export_configuration(original_state, original_noise, original_sim)
        
        # Import
        restored_state, restored_noise, restored_sim = import_configuration(config_json)
        
        # Verify complex amplitudes match
        assert np.isclose(restored_state.alpha, original_state.alpha, atol=1e-10)
        assert np.isclose(restored_state.beta, original_state.beta, atol=1e-10)


class TestConfigurationImportProperties:
    """Property-based tests for configuration import."""
    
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
    def test_round_trip_preservation_property(
        self,
        alpha_real, alpha_imag,
        beta_real, beta_imag,
        T1, T2,
        depolarizing_rate, readout_error,
        time_step, time_scale, max_time
    ):
        """
        Feature: quantum-fragility-simulator, Property 11: Configuration Round-Trip Preservation
        
        For any valid simulator configuration, exporting to JSON and then importing
        the JSON must restore a configuration equivalent to the original (all state
        vectors and parameters match within numerical precision).
        
        **Validates: Requirements 13.4**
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
        
        original_state = QuantumState(alpha=alpha, beta=beta, coherence=1.0, timestamp=0.0)
        
        # Create noise parameters with T2 <= 2*T1 constraint
        original_noise = {
            'T1': T1,
            'T2': min(T2, 2 * T1),
            'depolarizing_rate': depolarizing_rate,
            'readout_error': readout_error
        }
        
        # Create simulation settings
        original_sim = {
            'time_step': time_step,
            'time_scale': time_scale,
            'max_time': max_time
        }
        
        # Export configuration
        config_json = export_configuration(original_state, original_noise, original_sim)
        
        # Import configuration
        restored_state, restored_noise, restored_sim = import_configuration(config_json)
        
        # Property: Round-trip must preserve all values within numerical precision
        
        # Verify state amplitudes match
        assert np.isclose(restored_state.alpha, original_state.alpha, atol=1e-10), \
            f"Alpha mismatch: {restored_state.alpha} != {original_state.alpha}"
        assert np.isclose(restored_state.beta, original_state.beta, atol=1e-10), \
            f"Beta mismatch: {restored_state.beta} != {original_state.beta}"
        
        # Verify noise parameters match
        assert np.isclose(restored_noise['T1'], original_noise['T1'], atol=1e-10)
        assert np.isclose(restored_noise['T2'], original_noise['T2'], atol=1e-10)
        assert np.isclose(restored_noise['depolarizing_rate'], original_noise['depolarizing_rate'], atol=1e-10)
        assert np.isclose(restored_noise['readout_error'], original_noise['readout_error'], atol=1e-10)
        
        # Verify simulation settings match
        assert np.isclose(restored_sim['time_step'], original_sim['time_step'], atol=1e-10)
        assert np.isclose(restored_sim['time_scale'], original_sim['time_scale'], atol=1e-10)
        assert np.isclose(restored_sim['max_time'], original_sim['max_time'], atol=1e-10)
