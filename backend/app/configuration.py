"""
Configuration Export and Import Module

This module provides functions for exporting and importing simulator configurations
to/from JSON format. This enables users to save interesting scenarios and share
them with colleagues or return to previous experiments.

Configuration Format:
    {
        "version": "1.0",
        "initial_state": {
            "type": "custom",
            "alpha": {"real": float, "imag": float},
            "beta": {"real": float, "imag": float}
        },
        "noise_parameters": {
            "T1": float,
            "T2": float,
            "depolarizing_rate": float,
            "readout_error": float
        },
        "simulation_settings": {
            "time_step": float,
            "time_scale": float,
            "max_time": float
        }
    }
"""

import json
from typing import Dict, Any, Tuple
from models.quantum_state import QuantumState


class ConfigurationError(Exception):
    """Exception raised for configuration import errors."""
    pass


def export_configuration(
    state: QuantumState,
    noise_params: Dict[str, float],
    simulation_settings: Dict[str, float]
) -> str:
    """
    Export simulator configuration to JSON format.
    
    This function generates a human-readable JSON representation of the
    complete simulator state, including the quantum state, noise parameters,
    and simulation settings. The exported configuration can be saved to a
    file and later imported to restore the exact simulator configuration.
    
    Args:
        state: The current quantum state to export
        noise_params: Dictionary containing noise parameters:
            - 'T1': T1 relaxation time in microseconds
            - 'T2': T2 dephasing time in microseconds
            - 'depolarizing_rate': Depolarizing error rate [0, 1]
            - 'readout_error': Readout error probability [0, 1]
        simulation_settings: Dictionary containing simulation settings:
            - 'time_step': Time step size in microseconds (dt)
            - 'time_scale': Simulation speed multiplier
            - 'max_time': Maximum simulation time in microseconds
    
    Returns:
        str: JSON-formatted string containing the complete configuration
    
    Configuration Structure:
        The exported JSON includes:
        - version: Format version for future compatibility
        - initial_state: Quantum state with complex amplitudes
        - noise_parameters: All noise model parameters
        - simulation_settings: Time evolution parameters
    
    Example:
        >>> state = QuantumState(alpha=0.707, beta=0.707, coherence=1.0)
        >>> noise_params = {
        ...     'T1': 50.0,
        ...     'T2': 30.0,
        ...     'depolarizing_rate': 0.01,
        ...     'readout_error': 0.05
        ... }
        >>> sim_settings = {
        ...     'time_step': 0.1,
        ...     'time_scale': 1.0,
        ...     'max_time': 200.0
        ... }
        >>> json_str = export_configuration(state, noise_params, sim_settings)
        >>> print(json_str)
        {
          "version": "1.0",
          "initial_state": {
            "type": "custom",
            "alpha": {"real": 0.707, "imag": 0.0},
            "beta": {"real": 0.707, "imag": 0.0}
          },
          ...
        }
    """
    # Build configuration dictionary
    config = {
        "version": "1.0",
        "initial_state": {
            "type": "custom",
            "alpha": {
                "real": float(state.alpha.real),
                "imag": float(state.alpha.imag)
            },
            "beta": {
                "real": float(state.beta.real),
                "imag": float(state.beta.imag)
            }
        },
        "noise_parameters": {
            "T1": float(noise_params.get('T1', 50.0)),
            "T2": float(noise_params.get('T2', 30.0)),
            "depolarizing_rate": float(noise_params.get('depolarizing_rate', 0.0)),
            "readout_error": float(noise_params.get('readout_error', 0.0))
        },
        "simulation_settings": {
            "time_step": float(simulation_settings.get('time_step', 0.1)),
            "time_scale": float(simulation_settings.get('time_scale', 1.0)),
            "max_time": float(simulation_settings.get('max_time', 200.0))
        }
    }
    
    # Convert to JSON with human-readable formatting
    # Use indent=2 for readability and sort_keys for consistency
    json_str = json.dumps(config, indent=2, sort_keys=False)
    
    return json_str


def import_configuration(config_json: str) -> Tuple[QuantumState, Dict[str, float], Dict[str, float]]:
    """
    Import simulator configuration from JSON format.
    
    This function loads a previously exported configuration from JSON and
    validates all fields and values. It restores the quantum state, noise
    parameters, and simulation settings to enable users to return to saved
    experiments or load shared scenarios.
    
    Args:
        config_json: JSON-formatted string containing the configuration
    
    Returns:
        Tuple containing:
            - QuantumState: The restored quantum state
            - Dict[str, float]: Noise parameters dictionary
            - Dict[str, float]: Simulation settings dictionary
    
    Raises:
        ConfigurationError: If the JSON is malformed, missing required fields,
                           or contains invalid values
    
    Validation Checks:
        - JSON syntax is valid
        - All required fields are present
        - Version is compatible (currently only "1.0")
        - State amplitudes form a valid normalized quantum state
        - Noise parameters are within valid ranges
        - Simulation settings are positive and reasonable
        - T2 <= 2*T1 quantum constraint is satisfied
    
    Example:
        >>> config_json = '''
        ... {
        ...   "version": "1.0",
        ...   "initial_state": {
        ...     "type": "custom",
        ...     "alpha": {"real": 0.707, "imag": 0.0},
        ...     "beta": {"real": 0.707, "imag": 0.0}
        ...   },
        ...   "noise_parameters": {
        ...     "T1": 50.0,
        ...     "T2": 30.0,
        ...     "depolarizing_rate": 0.01,
        ...     "readout_error": 0.05
        ...   },
        ...   "simulation_settings": {
        ...     "time_step": 0.1,
        ...     "time_scale": 1.0,
        ...     "max_time": 200.0
        ...   }
        ... }
        ... '''
        >>> state, noise, sim = import_configuration(config_json)
        >>> print(f"State: α={state.alpha:.3f}, β={state.beta:.3f}")
        State: α=0.707+0.000j, β=0.707+0.000j
    """
    # Step 1: Parse JSON
    try:
        config = json.loads(config_json)
    except json.JSONDecodeError as e:
        raise ConfigurationError(
            f"Malformed JSON: {str(e)}\n"
            f"Details: Invalid JSON syntax at line {e.lineno}, column {e.colno}"
        )
    
    # Step 2: Validate top-level structure
    if not isinstance(config, dict):
        raise ConfigurationError(
            "Invalid configuration format: Expected a JSON object (dictionary)"
        )
    
    # Step 3: Validate version
    if 'version' not in config:
        raise ConfigurationError(
            "Missing required field: 'version'\n"
            "Suggestion: Add a 'version' field with value '1.0'"
        )
    
    version = config['version']
    if version != '1.0':
        raise ConfigurationError(
            f"Unsupported configuration version: {version}\n"
            f"Details: This simulator only supports version '1.0'\n"
            f"Suggestion: Check if you need to update the simulator"
        )
    
    # Step 4: Validate and extract initial_state
    if 'initial_state' not in config:
        raise ConfigurationError(
            "Missing required field: 'initial_state'\n"
            "Suggestion: Add an 'initial_state' object with 'alpha' and 'beta' fields"
        )
    
    initial_state = config['initial_state']
    if not isinstance(initial_state, dict):
        raise ConfigurationError(
            "Invalid 'initial_state' format: Expected a JSON object"
        )
    
    # Validate alpha
    if 'alpha' not in initial_state:
        raise ConfigurationError(
            "Missing required field: 'initial_state.alpha'\n"
            "Suggestion: Add an 'alpha' object with 'real' and 'imag' fields"
        )
    
    alpha_dict = initial_state['alpha']
    if not isinstance(alpha_dict, dict):
        raise ConfigurationError(
            "Invalid 'alpha' format: Expected a JSON object with 'real' and 'imag' fields"
        )
    
    if 'real' not in alpha_dict or 'imag' not in alpha_dict:
        raise ConfigurationError(
            "Missing required fields in 'alpha': Expected 'real' and 'imag'\n"
            "Suggestion: Add both 'real' and 'imag' numeric fields to 'alpha'"
        )
    
    # Validate beta
    if 'beta' not in initial_state:
        raise ConfigurationError(
            "Missing required field: 'initial_state.beta'\n"
            "Suggestion: Add a 'beta' object with 'real' and 'imag' fields"
        )
    
    beta_dict = initial_state['beta']
    if not isinstance(beta_dict, dict):
        raise ConfigurationError(
            "Invalid 'beta' format: Expected a JSON object with 'real' and 'imag' fields"
        )
    
    if 'real' not in beta_dict or 'imag' not in beta_dict:
        raise ConfigurationError(
            "Missing required fields in 'beta': Expected 'real' and 'imag'\n"
            "Suggestion: Add both 'real' and 'imag' numeric fields to 'beta'"
        )
    
    # Extract and validate alpha/beta values
    try:
        alpha_real = float(alpha_dict['real'])
        alpha_imag = float(alpha_dict['imag'])
        beta_real = float(beta_dict['real'])
        beta_imag = float(beta_dict['imag'])
    except (ValueError, TypeError) as e:
        raise ConfigurationError(
            f"Invalid amplitude values: {str(e)}\n"
            f"Details: Alpha and beta components must be numeric values\n"
            f"Suggestion: Ensure all 'real' and 'imag' fields contain numbers"
        )
    
    # Check for NaN or Infinity
    import math
    if not all(math.isfinite(x) for x in [alpha_real, alpha_imag, beta_real, beta_imag]):
        raise ConfigurationError(
            "Invalid amplitude values: Contains NaN or Infinity\n"
            "Suggestion: Ensure all amplitude values are finite numbers"
        )
    
    # Create complex amplitudes
    alpha = complex(alpha_real, alpha_imag)
    beta = complex(beta_real, beta_imag)
    
    # Validate normalization
    norm_squared = abs(alpha)**2 + abs(beta)**2
    if norm_squared < 1e-10:
        raise ConfigurationError(
            "Invalid quantum state: Both amplitudes are zero or near-zero\n"
            "Details: |α|² + |β|² ≈ 0\n"
            "Suggestion: At least one amplitude must be non-zero"
        )
    
    # Normalize the state (allow some tolerance for numerical errors in saved configs)
    if not (0.99 <= norm_squared <= 1.01):
        raise ConfigurationError(
            f"Invalid quantum state: Normalization constraint violated\n"
            f"Details: |α|² + |β|² = {norm_squared:.6f} (expected ≈ 1.0)\n"
            f"Suggestion: Ensure |α|² + |β|² = 1 for valid quantum states"
        )
    
    # Create quantum state (will be normalized)
    state = QuantumState(alpha=alpha, beta=beta, coherence=1.0, timestamp=0.0)
    state.normalize()
    
    # Step 5: Validate and extract noise_parameters
    if 'noise_parameters' not in config:
        raise ConfigurationError(
            "Missing required field: 'noise_parameters'\n"
            "Suggestion: Add a 'noise_parameters' object with T1, T2, depolarizing_rate, and readout_error"
        )
    
    noise_params_dict = config['noise_parameters']
    if not isinstance(noise_params_dict, dict):
        raise ConfigurationError(
            "Invalid 'noise_parameters' format: Expected a JSON object"
        )
    
    # Required noise parameter fields
    required_noise_fields = ['T1', 'T2', 'depolarizing_rate', 'readout_error']
    missing_noise_fields = [f for f in required_noise_fields if f not in noise_params_dict]
    if missing_noise_fields:
        raise ConfigurationError(
            f"Missing required noise parameter fields: {', '.join(missing_noise_fields)}\n"
            f"Suggestion: Add all required fields: {', '.join(required_noise_fields)}"
        )
    
    # Extract and validate noise parameters
    try:
        T1 = float(noise_params_dict['T1'])
        T2 = float(noise_params_dict['T2'])
        depolarizing_rate = float(noise_params_dict['depolarizing_rate'])
        readout_error = float(noise_params_dict['readout_error'])
    except (ValueError, TypeError) as e:
        raise ConfigurationError(
            f"Invalid noise parameter values: {str(e)}\n"
            f"Details: All noise parameters must be numeric values\n"
            f"Suggestion: Ensure T1, T2, depolarizing_rate, and readout_error are numbers"
        )
    
    # Validate noise parameter ranges
    if not math.isfinite(T1) or T1 <= 0:
        raise ConfigurationError(
            f"Invalid T1 value: {T1}\n"
            f"Details: T1 must be a positive finite number\n"
            f"Suggestion: Use T1 in range [0.1, 1000] microseconds"
        )
    
    if not math.isfinite(T2) or T2 <= 0:
        raise ConfigurationError(
            f"Invalid T2 value: {T2}\n"
            f"Details: T2 must be a positive finite number\n"
            f"Suggestion: Use T2 in range [0.1, 1000] microseconds"
        )
    
    # Validate T2 <= 2*T1 quantum constraint
    if T2 > 2 * T1:
        raise ConfigurationError(
            f"Invalid noise parameters: T2 ({T2}) exceeds 2×T1 ({2*T1})\n"
            f"Details: Quantum mechanics requires T2 ≤ 2×T1\n"
            f"Suggestion: Reduce T2 to at most {2*T1} or increase T1"
        )
    
    if not math.isfinite(depolarizing_rate) or not (0 <= depolarizing_rate <= 1):
        raise ConfigurationError(
            f"Invalid depolarizing_rate value: {depolarizing_rate}\n"
            f"Details: depolarizing_rate must be in range [0, 1]\n"
            f"Suggestion: Use values between 0 (no noise) and 0.1 (10% error rate)"
        )
    
    if not math.isfinite(readout_error) or not (0 <= readout_error <= 1):
        raise ConfigurationError(
            f"Invalid readout_error value: {readout_error}\n"
            f"Details: readout_error must be in range [0, 1]\n"
            f"Suggestion: Use values between 0 (perfect readout) and 0.2 (20% error rate)"
        )
    
    noise_params = {
        'T1': T1,
        'T2': T2,
        'depolarizing_rate': depolarizing_rate,
        'readout_error': readout_error
    }
    
    # Step 6: Validate and extract simulation_settings
    if 'simulation_settings' not in config:
        raise ConfigurationError(
            "Missing required field: 'simulation_settings'\n"
            "Suggestion: Add a 'simulation_settings' object with time_step, time_scale, and max_time"
        )
    
    sim_settings_dict = config['simulation_settings']
    if not isinstance(sim_settings_dict, dict):
        raise ConfigurationError(
            "Invalid 'simulation_settings' format: Expected a JSON object"
        )
    
    # Required simulation setting fields
    required_sim_fields = ['time_step', 'time_scale', 'max_time']
    missing_sim_fields = [f for f in required_sim_fields if f not in sim_settings_dict]
    if missing_sim_fields:
        raise ConfigurationError(
            f"Missing required simulation setting fields: {', '.join(missing_sim_fields)}\n"
            f"Suggestion: Add all required fields: {', '.join(required_sim_fields)}"
        )
    
    # Extract and validate simulation settings
    try:
        time_step = float(sim_settings_dict['time_step'])
        time_scale = float(sim_settings_dict['time_scale'])
        max_time = float(sim_settings_dict['max_time'])
    except (ValueError, TypeError) as e:
        raise ConfigurationError(
            f"Invalid simulation setting values: {str(e)}\n"
            f"Details: All simulation settings must be numeric values\n"
            f"Suggestion: Ensure time_step, time_scale, and max_time are numbers"
        )
    
    # Validate simulation setting ranges
    if not math.isfinite(time_step) or time_step <= 0:
        raise ConfigurationError(
            f"Invalid time_step value: {time_step}\n"
            f"Details: time_step must be a positive finite number\n"
            f"Suggestion: Use time_step in range [0.01, 1.0] microseconds"
        )
    
    if not math.isfinite(time_scale) or time_scale <= 0:
        raise ConfigurationError(
            f"Invalid time_scale value: {time_scale}\n"
            f"Details: time_scale must be a positive finite number\n"
            f"Suggestion: Use time_scale in range [0.1, 10.0]"
        )
    
    if not math.isfinite(max_time) or max_time <= 0:
        raise ConfigurationError(
            f"Invalid max_time value: {max_time}\n"
            f"Details: max_time must be a positive finite number\n"
            f"Suggestion: Use max_time in range [10, 1000] microseconds"
        )
    
    simulation_settings = {
        'time_step': time_step,
        'time_scale': time_scale,
        'max_time': max_time
    }
    
    # Return the restored configuration
    return state, noise_params, simulation_settings
