"""
State Management API Endpoints

This module provides REST API endpoints for quantum state initialization,
evolution, and measurement operations in the Q-FRAG simulator.

Endpoints:
    POST /api/state/initialize - Initialize a quantum state
    POST /api/state/evolve - Evolve state under noise
    POST /api/state/measure - Measure state with readout error
"""

from flask import Blueprint, request, jsonify
from typing import Dict, Any, List
import numpy as np
import time

from app.state_initialization import initialize_state, format_braket_notation
from app.time_evolution_engine import TimeEvolutionEngine
from app.configuration import export_configuration
from app.state_cache import get_cache_stats
from models.quantum_state import QuantumState
from noise.t1_relaxation import T1Relaxation
from noise.t2_dephasing import T2Dephasing
from noise.depolarizing_noise import DepolarizingNoise
from api.rate_limiter import rate_limit
from api.logging_middleware import log_request_response


# Create Blueprint for state endpoints
state_bp = Blueprint('state', __name__, url_prefix='/api/state')


def _validate_state_type(state_type: str) -> tuple[bool, str]:
    """
    Validate that state_type is one of the allowed values.
    
    Args:
        state_type: The state type string to validate
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    valid_types = ['|0>', '0', 'zero', '|1>', '1', 'one', 
                   '|+>', '+', 'plus', '|->', '-', 'minus', 'custom']
    
    if state_type.strip().lower() not in valid_types:
        return False, (
            f"Invalid state_type: '{state_type}'. "
            f"Valid options: '|0>', '|1>', '|+>', '|->', 'custom'"
        )
    
    return True, ""


def _validate_custom_params(custom_params: Dict[str, Any]) -> tuple[bool, str]:
    """
    Validate custom state parameters.
    
    Args:
        custom_params: Dictionary of custom parameters
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if 'theta' not in custom_params:
        return False, "Missing required parameter 'theta' for custom state"
    
    if 'phi' not in custom_params:
        return False, "Missing required parameter 'phi' for custom state"
    
    # Validate theta is numeric
    try:
        theta = float(custom_params['theta'])
    except (ValueError, TypeError):
        return False, f"Parameter 'theta' must be numeric, got: {custom_params['theta']}"
    
    # Validate phi is numeric
    try:
        phi = float(custom_params['phi'])
    except (ValueError, TypeError):
        return False, f"Parameter 'phi' must be numeric, got: {custom_params['phi']}"
    
    # Check if theta is finite
    if not np.isfinite(theta):
        return False, f"Parameter 'theta' must be finite, got: {theta}"
    
    # Check if phi is finite
    if not np.isfinite(phi):
        return False, f"Parameter 'phi' must be finite, got: {phi}"
    
    return True, ""


def _serialize_complex(c: complex) -> Dict[str, float]:
    """
    Serialize a complex number to JSON-compatible dict.
    
    Args:
        c: Complex number
    
    Returns:
        Dictionary with 'real' and 'imag' keys
    """
    return {
        "real": float(np.real(c)),
        "imag": float(np.imag(c))
    }


def _serialize_state(state: QuantumState) -> Dict[str, Any]:
    """
    Serialize a QuantumState to JSON-compatible dict.
    
    Args:
        state: QuantumState object
    
    Returns:
        Dictionary representation of the state
    """
    return {
        "alpha": _serialize_complex(state.alpha),
        "beta": _serialize_complex(state.beta),
        "coherence": float(state.coherence),
        "timestamp": float(state.timestamp)
    }


@state_bp.route('/initialize', methods=['POST'])
@rate_limit
@log_request_response
def initialize():
    """
    Initialize a quantum state.
    
    Request Body (JSON):
        {
            "state_type": str,  // Required: '|0>', '|1>', '|+>', '|->', 'custom'
            "theta": float,     // Optional: polar angle for custom state [0, π]
            "phi": float,       // Optional: azimuthal angle for custom state [0, 2π]
            "coherence": float, // Optional: initial coherence [0, 1], default 1.0
            "timestamp": float  // Optional: initial timestamp in μs, default 0.0
        }
    
    Response (JSON):
        {
            "state": {
                "alpha": {"real": float, "imag": float},
                "beta": {"real": float, "imag": float},
                "coherence": float,
                "timestamp": float
            },
            "bloch_coords": {
                "x": float,
                "y": float,
                "z": float
            },
            "notation": str  // Bra-ket notation representation
        }
    
    Error Response (JSON):
        {
            "error": str,
            "details": str
        }
    
    Status Codes:
        200: Success
        400: Bad request (invalid parameters)
        500: Internal server error
    
    Examples:
        >>> # Initialize ground state
        >>> POST /api/state/initialize
        >>> {"state_type": "|0>"}
        >>> Response: {"state": {...}, "bloch_coords": {"x": 0, "y": 0, "z": 1}}
        
        >>> # Initialize custom state
        >>> POST /api/state/initialize
        >>> {"state_type": "custom", "theta": 1.57, "phi": 0.0}
        >>> Response: {"state": {...}, "bloch_coords": {"x": 1, "y": 0, "z": 0}}
    """
    try:
        # Parse request body
        if not request.is_json:
            return jsonify({
                "error": "Invalid request format",
                "details": "Request body must be JSON"
            }), 400
        
        data = request.get_json()
        
        # Validate required field: state_type
        if 'state_type' not in data:
            return jsonify({
                "error": "Missing required parameter",
                "details": "Request must include 'state_type' field"
            }), 400
        
        state_type = data['state_type']
        
        # Validate state_type
        is_valid, error_msg = _validate_state_type(state_type)
        if not is_valid:
            return jsonify({
                "error": "Invalid state_type",
                "details": error_msg
            }), 400
        
        # Build custom_params dictionary
        custom_params = {}
        
        # For custom states, validate theta and phi
        if state_type.strip().lower() == 'custom':
            is_valid, error_msg = _validate_custom_params(data)
            if not is_valid:
                return jsonify({
                    "error": "Invalid custom parameters",
                    "details": error_msg
                }), 400
            
            custom_params['theta'] = float(data['theta'])
            custom_params['phi'] = float(data['phi'])
        
        # Extract optional parameters
        if 'coherence' in data:
            try:
                coherence = float(data['coherence'])
                if not (0.0 <= coherence <= 1.0):
                    return jsonify({
                        "error": "Invalid coherence value",
                        "details": f"Coherence must be in range [0, 1], got: {coherence}"
                    }), 400
                custom_params['coherence'] = coherence
            except (ValueError, TypeError):
                return jsonify({
                    "error": "Invalid coherence value",
                    "details": f"Coherence must be numeric, got: {data['coherence']}"
                }), 400
        
        if 'timestamp' in data:
            try:
                timestamp = float(data['timestamp'])
                if timestamp < 0:
                    return jsonify({
                        "error": "Invalid timestamp value",
                        "details": f"Timestamp must be non-negative, got: {timestamp}"
                    }), 400
                custom_params['timestamp'] = timestamp
            except (ValueError, TypeError):
                return jsonify({
                    "error": "Invalid timestamp value",
                    "details": f"Timestamp must be numeric, got: {data['timestamp']}"
                }), 400
        
        # Initialize the quantum state
        state = initialize_state(state_type, custom_params if custom_params else None)
        
        # Convert to Bloch sphere coordinates
        x, y, z = state.to_bloch_vector()
        
        # Format in bra-ket notation
        notation = format_braket_notation(state)
        
        # Build response
        response = {
            "state": _serialize_state(state),
            "bloch_coords": {
                "x": float(x),
                "y": float(y),
                "z": float(z)
            },
            "notation": notation
        }
        
        return jsonify(response), 200
    
    except ValueError as e:
        # Handle validation errors from initialize_state
        return jsonify({
            "error": "State initialization failed",
            "details": str(e)
        }), 400
    
    except Exception as e:
        # Handle unexpected errors
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500


def _deserialize_complex(data: Dict[str, float]) -> complex:
    """
    Deserialize a complex number from JSON-compatible dict.
    
    Args:
        data: Dictionary with 'real' and 'imag' keys
    
    Returns:
        Complex number
    
    Raises:
        ValueError: If required keys are missing or values are invalid
    """
    if 'real' not in data or 'imag' not in data:
        raise ValueError("Complex number must have 'real' and 'imag' fields")
    
    try:
        real = float(data['real'])
        imag = float(data['imag'])
    except (ValueError, TypeError) as e:
        raise ValueError(f"Complex number components must be numeric: {e}")
    
    if not (np.isfinite(real) and np.isfinite(imag)):
        raise ValueError("Complex number components must be finite")
    
    return complex(real, imag)


def _deserialize_state(data: Dict[str, Any]) -> QuantumState:
    """
    Deserialize a QuantumState from JSON-compatible dict.
    
    Args:
        data: Dictionary representation of the state
    
    Returns:
        QuantumState object
    
    Raises:
        ValueError: If required fields are missing or values are invalid
    """
    required_fields = ['alpha', 'beta', 'coherence', 'timestamp']
    for field in required_fields:
        if field not in data:
            raise ValueError(f"Missing required field: '{field}'")
    
    try:
        alpha = _deserialize_complex(data['alpha'])
        beta = _deserialize_complex(data['beta'])
        coherence = float(data['coherence'])
        timestamp = float(data['timestamp'])
    except ValueError as e:
        raise ValueError(f"Invalid state data: {e}")
    
    # Validate coherence range
    if not (0.0 <= coherence <= 1.0):
        raise ValueError(f"Coherence must be in range [0, 1], got: {coherence}")
    
    # Validate timestamp
    if timestamp < 0:
        raise ValueError(f"Timestamp must be non-negative, got: {timestamp}")
    
    return QuantumState(alpha, beta, coherence, timestamp)


def _validate_noise_params(noise_params: Dict[str, Any]) -> tuple[bool, str]:
    """
    Validate noise parameters.
    
    Args:
        noise_params: Dictionary of noise parameters
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check for required parameters
    if 'T1' not in noise_params:
        return False, "Missing required parameter 'T1'"
    if 'T2' not in noise_params:
        return False, "Missing required parameter 'T2'"
    
    # Validate T1
    try:
        T1 = float(noise_params['T1'])
    except (ValueError, TypeError):
        return False, f"Parameter 'T1' must be numeric, got: {noise_params['T1']}"
    
    if not np.isfinite(T1):
        return False, f"Parameter 'T1' must be finite, got: {T1}"
    
    if T1 <= 0:
        return False, f"Parameter 'T1' must be positive, got: {T1}"
    
    # Validate T2
    try:
        T2 = float(noise_params['T2'])
    except (ValueError, TypeError):
        return False, f"Parameter 'T2' must be numeric, got: {noise_params['T2']}"
    
    if not np.isfinite(T2):
        return False, f"Parameter 'T2' must be finite, got: {T2}"
    
    if T2 <= 0:
        return False, f"Parameter 'T2' must be positive, got: {T2}"
    
    # Validate optional depolarizing_rate
    if 'depolarizing_rate' in noise_params:
        try:
            rate = float(noise_params['depolarizing_rate'])
        except (ValueError, TypeError):
            return False, f"Parameter 'depolarizing_rate' must be numeric"
        
        if not (0.0 <= rate <= 1.0):
            return False, f"Parameter 'depolarizing_rate' must be in range [0, 1], got: {rate}"
    
    # Validate optional readout_error
    if 'readout_error' in noise_params:
        try:
            error = float(noise_params['readout_error'])
        except (ValueError, TypeError):
            return False, f"Parameter 'readout_error' must be numeric"
        
        if not (0.0 <= error <= 1.0):
            return False, f"Parameter 'readout_error' must be in range [0, 1], got: {error}"
    
    return True, ""


@state_bp.route('/evolve', methods=['POST'])
@rate_limit
@log_request_response
def evolve():
    """
    Evolve a quantum state under noise for multiple time steps.
    
    This endpoint simulates the time evolution of a quantum state under the
    influence of various noise sources (T1 relaxation, T2 dephasing, and
    optionally depolarizing noise). The evolution uses discrete time stepping
    with a configurable time step size.
    
    Request Body (JSON):
        {
            "current_state": {
                "alpha": {"real": float, "imag": float},
                "beta": {"real": float, "imag": float},
                "coherence": float,
                "timestamp": float
            },
            "noise_params": {
                "T1": float,                    // Required: T1 relaxation time in μs
                "T2": float,                    // Required: T2 dephasing time in μs
                "depolarizing_rate": float,     // Optional: depolarizing error rate [0, 1]
                "readout_error": float          // Optional: readout error probability [0, 1]
            },
            "num_steps": int,                   // Required: number of time steps to evolve
            "dt": float,                        // Optional: time step size in μs (default: 0.1)
            "return_trajectory": bool           // Optional: return full trajectory (default: false)
        }
    
    Response (JSON):
        {
            "final_state": {
                "alpha": {"real": float, "imag": float},
                "beta": {"real": float, "imag": float},
                "coherence": float,
                "timestamp": float
            },
            "bloch_coords": {               // Optional: only if include_bloch_coords=true
                "x": float,
                "y": float,
                "z": float
            },
            "trajectory": [                     // Only if return_trajectory=true
                {
                    "time": float,
                    "bloch_coords": {"x": float, "y": float, "z": float},
                    "coherence": float
                },
                ...
            ],
            "computation_time_ms": float        // Time taken for computation
        }
    
    Note:
        - bloch_coords is optional to reduce payload size (~40 bytes savings)
        - Frontend can compute Bloch coordinates from state using:
          x = 2 * Re(α* β), y = 2 * Im(α* β), z = |α|² - |β|²
        - Set include_bloch_coords=true in request to receive pre-computed coordinates
    
    Error Response (JSON):
        {
            "error": str,
            "details": str
        }
    
    Status Codes:
        200: Success
        400: Bad request (invalid parameters)
        500: Internal server error
    
    Performance:
        - Target response time: <50ms for typical requests
        - Optimized for num_steps <= 100
        - Trajectory computation adds ~10-20% overhead
    
    Examples:
        >>> # Evolve state for 10 steps with T1 and T2 noise
        >>> POST /api/state/evolve
        >>> {
        ...     "current_state": {...},
        ...     "noise_params": {"T1": 50.0, "T2": 30.0},
        ...     "num_steps": 10
        ... }
        >>> Response: {"final_state": {...}, "bloch_coords": {...}}
        
        >>> # Evolve with trajectory
        >>> POST /api/state/evolve
        >>> {
        ...     "current_state": {...},
        ...     "noise_params": {"T1": 50.0, "T2": 30.0, "depolarizing_rate": 0.01},
        ...     "num_steps": 10,
        ...     "return_trajectory": true
        ... }
        >>> Response: {"final_state": {...}, "trajectory": [...]}
    """
    # Start timing for performance monitoring
    start_time = time.time()
    
    try:
        # Parse request body
        if not request.is_json:
            return jsonify({
                "error": "Invalid request format",
                "details": "Request body must be JSON"
            }), 400
        
        data = request.get_json()
        
        # Validate required fields
        if 'current_state' not in data:
            return jsonify({
                "error": "Missing required parameter",
                "details": "Request must include 'current_state' field"
            }), 400
        
        if 'noise_params' not in data:
            return jsonify({
                "error": "Missing required parameter",
                "details": "Request must include 'noise_params' field"
            }), 400
        
        if 'num_steps' not in data:
            return jsonify({
                "error": "Missing required parameter",
                "details": "Request must include 'num_steps' field"
            }), 400
        
        # Deserialize current state
        try:
            state = _deserialize_state(data['current_state'])
        except ValueError as e:
            return jsonify({
                "error": "Invalid current_state",
                "details": str(e)
            }), 400
        
        # Validate noise parameters
        noise_params = data['noise_params']
        is_valid, error_msg = _validate_noise_params(noise_params)
        if not is_valid:
            return jsonify({
                "error": "Invalid noise_params",
                "details": error_msg
            }), 400
        
        # Validate num_steps
        try:
            num_steps = int(data['num_steps'])
        except (ValueError, TypeError):
            return jsonify({
                "error": "Invalid num_steps",
                "details": f"num_steps must be an integer, got: {data['num_steps']}"
            }), 400
        
        if num_steps <= 0:
            return jsonify({
                "error": "Invalid num_steps",
                "details": f"num_steps must be positive, got: {num_steps}"
            }), 400
        
        if num_steps > 10000:
            return jsonify({
                "error": "Invalid num_steps",
                "details": f"num_steps too large (max 10000), got: {num_steps}"
            }), 400
        
        # Get optional dt parameter
        dt = 0.1  # Default time step
        if 'dt' in data:
            try:
                dt = float(data['dt'])
            except (ValueError, TypeError):
                return jsonify({
                    "error": "Invalid dt",
                    "details": f"dt must be numeric, got: {data['dt']}"
                }), 400
            
            if dt <= 0:
                return jsonify({
                    "error": "Invalid dt",
                    "details": f"dt must be positive, got: {dt}"
                }), 400
        
        # Get optional return_trajectory parameter
        return_trajectory = data.get('return_trajectory', False)
        
        # Create time evolution engine
        engine = TimeEvolutionEngine(dt=dt)
        
        # Register noise models
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        
        # Register depolarizing noise if rate is provided
        if 'depolarizing_rate' in noise_params and noise_params['depolarizing_rate'] > 0:
            engine.register_noise(DepolarizingNoise())
        
        # Initialize trajectory if requested
        trajectory = []
        if return_trajectory:
            # Add initial state to trajectory
            x, y, z = state.to_bloch_vector()
            trajectory.append({
                "time": float(state.timestamp),
                "bloch_coords": {
                    "x": float(x),
                    "y": float(y),
                    "z": float(z)
                },
                "coherence": float(state.coherence)
            })
        
        # Evolve state for num_steps
        for _ in range(num_steps):
            state = engine.evolve(state, noise_params)
            
            # Add to trajectory if requested
            if return_trajectory:
                x, y, z = state.to_bloch_vector()
                trajectory.append({
                    "time": float(state.timestamp),
                    "bloch_coords": {
                        "x": float(x),
                        "y": float(y),
                        "z": float(z)
                    },
                    "coherence": float(state.coherence)
                })
        
        # Calculate computation time
        computation_time_ms = (time.time() - start_time) * 1000
        
        # Build response
        response = {
            "final_state": _serialize_state(state),
            "computation_time_ms": float(computation_time_ms)
        }
        
        # Include bloch_coords only if explicitly requested (for backward compatibility)
        include_bloch = data.get('include_bloch_coords', False)
        if include_bloch:
            x, y, z = state.to_bloch_vector()
            response["bloch_coords"] = {
                "x": float(x),
                "y": float(y),
                "z": float(z)
            }
        
        # Add trajectory if requested
        if return_trajectory:
            response["trajectory"] = trajectory
        
        return jsonify(response), 200
    
    except Exception as e:
        # Handle unexpected errors
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500


@state_bp.route('/measure', methods=['POST'])
@rate_limit
@log_request_response
def measure():
    """
    Perform measurements on a quantum state with readout error.

    This endpoint simulates multiple measurements (shots) of a quantum state
    in the computational basis {|0⟩, |1⟩}. Each measurement is probabilistic
    according to the Born rule, and readout error can be applied to model
    imperfect measurement devices.

    Request Body (JSON):
        {
            "state": {
                "alpha": {"real": float, "imag": float},
                "beta": {"real": float, "imag": float},
                "coherence": float,
                "timestamp": float
            },
            "readout_error": float,     // Optional: readout error probability [0, 1] (default: 0.0)
            "num_shots": int            // Required: number of measurements to perform
        }

    Response (JSON):
        {
            "outcomes": {
                "0": int,               // Count of 0 outcomes
                "1": int                // Count of 1 outcomes
            },
            "probabilities": {
                "0": float,             // Empirical probability of 0
                "1": float              // Empirical probability of 1
            },
            "num_shots": int,           // Total number of measurements
            "readout_error": float      // Readout error used
        }

    Error Response (JSON):
        {
            "error": str,
            "details": str
        }

    Status Codes:
        200: Success
        400: Bad request (invalid parameters)
        500: Internal server error

    Examples:
        >>> # Measure |+⟩ state 1000 times with no readout error
        >>> POST /api/state/measure
        >>> {
        ...     "state": {
        ...         "alpha": {"real": 0.707, "imag": 0.0},
        ...         "beta": {"real": 0.707, "imag": 0.0},
        ...         "coherence": 1.0,
        ...         "timestamp": 0.0
        ...     },
        ...     "num_shots": 1000
        ... }
        >>> Response: {
        ...     "outcomes": {"0": 503, "1": 497},
        ...     "probabilities": {"0": 0.503, "1": 0.497}
        ... }

        >>> # Measure with 5% readout error
        >>> POST /api/state/measure
        >>> {
        ...     "state": {...},
        ...     "readout_error": 0.05,
        ...     "num_shots": 1000
        ... }
    """
    try:
        # Parse request body
        if not request.is_json:
            return jsonify({
                "error": "Invalid request format",
                "details": "Request body must be JSON"
            }), 400

        data = request.get_json()

        # Validate required fields
        if 'state' not in data:
            return jsonify({
                "error": "Missing required parameter",
                "details": "Request must include 'state' field"
            }), 400

        if 'num_shots' not in data:
            return jsonify({
                "error": "Missing required parameter",
                "details": "Request must include 'num_shots' field"
            }), 400

        # Deserialize state
        try:
            state = _deserialize_state(data['state'])
        except ValueError as e:
            return jsonify({
                "error": "Invalid state",
                "details": str(e)
            }), 400

        # Validate num_shots
        try:
            num_shots = int(data['num_shots'])
        except (ValueError, TypeError):
            return jsonify({
                "error": "Invalid num_shots",
                "details": f"num_shots must be an integer, got: {data['num_shots']}"
            }), 400

        if num_shots <= 0:
            return jsonify({
                "error": "Invalid num_shots",
                "details": f"num_shots must be positive, got: {num_shots}"
            }), 400

        if num_shots > 1000000:
            return jsonify({
                "error": "Invalid num_shots",
                "details": f"num_shots too large (max 1000000), got: {num_shots}"
            }), 400

        # Get optional readout_error parameter
        readout_error = 0.0  # Default: no readout error
        if 'readout_error' in data:
            try:
                readout_error = float(data['readout_error'])
            except (ValueError, TypeError):
                return jsonify({
                    "error": "Invalid readout_error",
                    "details": f"readout_error must be numeric, got: {data['readout_error']}"
                }), 400

            if not (0.0 <= readout_error <= 1.0):
                return jsonify({
                    "error": "Invalid readout_error",
                    "details": f"readout_error must be in range [0, 1], got: {readout_error}"
                }), 400

        # Perform measurements
        outcomes = {"0": 0, "1": 0}
        for _ in range(num_shots):
            result = state.measure(readout_error=readout_error)
            outcomes[str(result)] += 1

        # Calculate probabilities
        probabilities = {
            "0": outcomes["0"] / num_shots,
            "1": outcomes["1"] / num_shots
        }

        # Build response
        response = {
            "outcomes": outcomes,
            "probabilities": probabilities,
            "num_shots": num_shots,
            "readout_error": float(readout_error)
        }

        return jsonify(response), 200

    except Exception as e:
        # Handle unexpected errors
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500



@state_bp.route('/export', methods=['POST'])
@rate_limit
@log_request_response
def export():
    """
    Export simulator configuration to JSON format.
    
    This endpoint generates a complete configuration file containing the
    current quantum state, noise parameters, and simulation settings. The
    exported JSON can be saved and later imported to restore the exact
    simulator configuration.
    
    Request Body (JSON):
        {
            "state": {
                "alpha": {"real": float, "imag": float},
                "beta": {"real": float, "imag": float},
                "coherence": float,
                "timestamp": float
            },
            "noise_params": {
                "T1": float,                    // T1 relaxation time in μs
                "T2": float,                    // T2 dephasing time in μs
                "depolarizing_rate": float,     // Depolarizing error rate [0, 1]
                "readout_error": float          // Readout error probability [0, 1]
            },
            "simulation_settings": {
                "time_step": float,             // Time step size in μs
                "time_scale": float,            // Simulation speed multiplier
                "max_time": float               // Maximum simulation time in μs
            }
        }
    
    Response (JSON):
        {
            "configuration": str                // JSON string of the configuration
        }
    
    Error Response (JSON):
        {
            "error": str,
            "details": str
        }
    
    Status Codes:
        200: Success
        400: Bad request (invalid parameters)
        500: Internal server error
    
    Examples:
        >>> # Export current simulator state
        >>> POST /api/state/export
        >>> {
        ...     "state": {
        ...         "alpha": {"real": 0.707, "imag": 0.0},
        ...         "beta": {"real": 0.707, "imag": 0.0},
        ...         "coherence": 1.0,
        ...         "timestamp": 0.0
        ...     },
        ...     "noise_params": {
        ...         "T1": 50.0,
        ...         "T2": 30.0,
        ...         "depolarizing_rate": 0.01,
        ...         "readout_error": 0.05
        ...     },
        ...     "simulation_settings": {
        ...         "time_step": 0.1,
        ...         "time_scale": 1.0,
        ...         "max_time": 200.0
        ...     }
        ... }
        >>> Response: {
        ...     "configuration": "{\"version\": \"1.0\", ...}"
        ... }
    """
    try:
        # Parse request body
        if not request.is_json:
            return jsonify({
                "error": "Invalid request format",
                "details": "Request body must be JSON"
            }), 400
        
        data = request.get_json()
        
        # Validate required fields
        if 'state' not in data:
            return jsonify({
                "error": "Missing required parameter",
                "details": "Request must include 'state' field"
            }), 400
        
        if 'noise_params' not in data:
            return jsonify({
                "error": "Missing required parameter",
                "details": "Request must include 'noise_params' field"
            }), 400
        
        if 'simulation_settings' not in data:
            return jsonify({
                "error": "Missing required parameter",
                "details": "Request must include 'simulation_settings' field"
            }), 400
        
        # Deserialize state
        try:
            state = _deserialize_state(data['state'])
        except ValueError as e:
            return jsonify({
                "error": "Invalid state",
                "details": str(e)
            }), 400
        
        # Validate noise parameters
        noise_params = data['noise_params']
        is_valid, error_msg = _validate_noise_params(noise_params)
        if not is_valid:
            return jsonify({
                "error": "Invalid noise_params",
                "details": error_msg
            }), 400
        
        # Validate simulation settings
        simulation_settings = data['simulation_settings']
        
        # Validate time_step
        if 'time_step' not in simulation_settings:
            return jsonify({
                "error": "Missing required parameter",
                "details": "simulation_settings must include 'time_step'"
            }), 400
        
        try:
            time_step = float(simulation_settings['time_step'])
            if time_step <= 0:
                return jsonify({
                    "error": "Invalid time_step",
                    "details": f"time_step must be positive, got: {time_step}"
                }), 400
        except (ValueError, TypeError):
            return jsonify({
                "error": "Invalid time_step",
                "details": f"time_step must be numeric"
            }), 400
        
        # Validate time_scale
        if 'time_scale' not in simulation_settings:
            return jsonify({
                "error": "Missing required parameter",
                "details": "simulation_settings must include 'time_scale'"
            }), 400
        
        try:
            time_scale = float(simulation_settings['time_scale'])
            if time_scale <= 0:
                return jsonify({
                    "error": "Invalid time_scale",
                    "details": f"time_scale must be positive, got: {time_scale}"
                }), 400
        except (ValueError, TypeError):
            return jsonify({
                "error": "Invalid time_scale",
                "details": f"time_scale must be numeric"
            }), 400
        
        # Validate max_time
        if 'max_time' not in simulation_settings:
            return jsonify({
                "error": "Missing required parameter",
                "details": "simulation_settings must include 'max_time'"
            }), 400
        
        try:
            max_time = float(simulation_settings['max_time'])
            if max_time <= 0:
                return jsonify({
                    "error": "Invalid max_time",
                    "details": f"max_time must be positive, got: {max_time}"
                }), 400
        except (ValueError, TypeError):
            return jsonify({
                "error": "Invalid max_time",
                "details": f"max_time must be numeric"
            }), 400
        
        # Export configuration
        config_json = export_configuration(state, noise_params, simulation_settings)
        
        # Build response
        response = {
            "configuration": config_json
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        # Handle unexpected errors
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500


@state_bp.route('/cache/stats', methods=['GET'])
def cache_stats():
    """
    Get cache statistics for performance monitoring.
    
    This endpoint provides information about the state cache performance,
    including hit rates and cache size. Useful for monitoring and debugging.
    
    Response (JSON):
        {
            "hits": int,            // Number of cache hits
            "misses": int,          // Number of cache misses
            "size": int,            // Current cache size
            "max_size": int,        // Maximum cache capacity
            "hit_rate": float       // Cache hit rate (0.0 to 1.0)
        }
    
    Status Codes:
        200: Success
    
    Example:
        >>> GET /api/state/cache/stats
        >>> Response: {
        ...     "hits": 150,
        ...     "misses": 50,
        ...     "size": 25,
        ...     "max_size": 100,
        ...     "hit_rate": 0.75
        ... }
    """
    stats = get_cache_stats()
    return jsonify(stats), 200
