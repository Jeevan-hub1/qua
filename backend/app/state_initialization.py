"""
State Initialization Module

This module provides functions for initializing quantum states in various
configurations: computational basis states, superposition states, and custom
states with user-defined parameters.

The module supports:
- Computational basis states: |0⟩, |1⟩
- Superposition states: |+⟩, |−⟩
- Custom states: parameterized by spherical coordinates (theta, phi)
- Bra-ket notation formatting for display

Physical Parameterization:
    For custom states, we use the standard Bloch sphere parameterization:
    |ψ⟩ = cos(θ/2)|0⟩ + e^(iφ) sin(θ/2)|1⟩
    
    where:
    - θ (theta): polar angle in range [0, π]
    - φ (phi): azimuthal angle in range [0, 2π]
"""

import numpy as np
from typing import Dict, Optional
from models.quantum_state import QuantumState
from app.state_cache import get_cached_state, cache_state


def initialize_state(
    state_type: str,
    custom_params: Optional[Dict[str, float]] = None
) -> QuantumState:
    """
    Create an initial quantum state based on the specified type.
    
    This function provides a unified interface for initializing quantum states
    in various standard configurations. It supports predefined basis and
    superposition states, as well as custom states with user-specified
    parameters.
    
    Args:
        state_type: Type of state to initialize. Valid options:
            - '|0>' or '0': Ground state (computational basis)
            - '|1>' or '1': Excited state (computational basis)
            - '|+>' or '+': Plus state (equal superposition, zero phase)
            - '|->' or '-': Minus state (equal superposition, π phase)
            - 'custom': Custom state with theta and phi parameters
        
        custom_params: Dictionary with parameters for custom states.
            Required keys for state_type='custom':
            - 'theta': Polar angle in radians (will be clamped to [0, π])
            - 'phi': Azimuthal angle in radians (will be clamped to [0, 2π])
            Optional for all states:
            - 'coherence': Initial coherence value (default: 1.0)
            - 'timestamp': Initial timestamp in microseconds (default: 0.0)
    
    Returns:
        QuantumState: Initialized quantum state with specified configuration
    
    Raises:
        ValueError: If state_type is not recognized or if custom_params
                   are missing required keys for custom states
    
    State Definitions:
        |0⟩ = (1, 0)           - Ground state, north pole of Bloch sphere
        |1⟩ = (0, 1)           - Excited state, south pole of Bloch sphere
        |+⟩ = (1/√2, 1/√2)     - Plus state, positive x-axis of Bloch sphere
        |−⟩ = (1/√2, -1/√2)    - Minus state, negative x-axis of Bloch sphere
        custom: (cos(θ/2), e^(iφ) sin(θ/2)) - Arbitrary point on Bloch sphere
    
    Examples:
        >>> # Initialize ground state
        >>> state = initialize_state('|0>')
        >>> print(state.alpha, state.beta)
        (1+0j) 0j
        
        >>> # Initialize plus state
        >>> state = initialize_state('|+>')
        >>> x, y, z = state.to_bloch_vector()
        >>> print(f"Bloch: ({x:.3f}, {y:.3f}, {z:.3f})")
        Bloch: (1.000, 0.000, 0.000)
        
        >>> # Initialize custom state on equator
        >>> state = initialize_state('custom', {'theta': np.pi/2, 'phi': 0})
        >>> print(format_braket_notation(state))
        0.707|0⟩ + 0.707|1⟩
    """
    # Normalize state_type to handle various input formats
    state_type = state_type.strip().lower()
    
    # Extract optional parameters
    coherence = 1.0
    timestamp = 0.0
    theta = None
    phi = None
    
    if custom_params:
        coherence = custom_params.get('coherence', 1.0)
        timestamp = custom_params.get('timestamp', 0.0)
        if state_type == 'custom':
            theta = custom_params.get('theta')
            phi = custom_params.get('phi')
    
    # For custom states, validate params before checking cache
    if state_type == 'custom':
        if not custom_params:
            raise ValueError(
                "custom_params required for custom state initialization. "
                "Must include 'theta' and 'phi' keys."
            )
        
        if theta is None or phi is None:
            raise ValueError(
                "custom_params must include both 'theta' and 'phi' for "
                "custom state initialization."
            )
    
    # Try to get from cache first
    cached_state = get_cached_state(state_type, theta, phi, coherence, timestamp)
    if cached_state is not None:
        return cached_state
    
    # Initialize based on state type
    if state_type in ['|0>', '0', 'zero']:
        # Ground state: |0⟩ = (1, 0)
        alpha = 1.0 + 0.0j
        beta = 0.0 + 0.0j
    
    elif state_type in ['|1>', '1', 'one']:
        # Excited state: |1⟩ = (0, 1)
        alpha = 0.0 + 0.0j
        beta = 1.0 + 0.0j
    
    elif state_type in ['|+>', '+', 'plus']:
        # Plus state: |+⟩ = (1/√2)(|0⟩ + |1⟩)
        alpha = 1.0 / np.sqrt(2)
        beta = 1.0 / np.sqrt(2)
    
    elif state_type in ['|->', '-', 'minus']:
        # Minus state: |−⟩ = (1/√2)(|0⟩ - |1⟩)
        alpha = 1.0 / np.sqrt(2)
        beta = -1.0 / np.sqrt(2)
    
    elif state_type == 'custom':
        # Custom state with theta and phi parameters
        # (params already validated above)
        
        # Clamp theta to [0, π]
        theta = np.clip(theta, 0.0, np.pi)
        
        # Clamp phi to [0, 2π] by wrapping
        phi = phi % (2 * np.pi)
        
        # Compute state amplitudes using Bloch sphere parameterization
        # |ψ⟩ = cos(θ/2)|0⟩ + e^(iφ) sin(θ/2)|1⟩
        alpha = np.cos(theta / 2.0)
        beta = np.exp(1j * phi) * np.sin(theta / 2.0)
    
    else:
        raise ValueError(
            f"Unknown state_type: '{state_type}'. "
            f"Valid options: '|0>', '|1>', '|+>', '|->', 'custom'"
        )
    
    # Create and normalize the quantum state
    state = QuantumState(
        alpha=alpha,
        beta=beta,
        coherence=coherence,
        timestamp=timestamp
    )
    state.normalize()
    
    # Cache the state for future use
    cache_state(state, state_type, theta, phi)
    
    return state


def format_braket_notation(state: QuantumState, precision: int = 3) -> str:
    """
    Format a quantum state in standard bra-ket notation.
    
    This function converts a quantum state into a human-readable string
    using Dirac bra-ket notation, which is the standard mathematical
    notation for quantum states in physics.
    
    Args:
        state: The quantum state to format
        precision: Number of decimal places for displaying coefficients
                  (default: 3)
    
    Returns:
        str: Formatted string in bra-ket notation
    
    Notation Format:
        α|0⟩ + β|1⟩
        
        Where:
        - Complex coefficients are displayed as a+bi or a-bi
        - Real-only coefficients are displayed as just the real part
        - Imaginary-only coefficients are displayed as bi
        - Signs are handled automatically (+ or -)
        - Very small values (< 10^-precision) are treated as zero
    
    Examples:
        >>> # Real superposition
        >>> state = QuantumState(alpha=0.707, beta=0.707, coherence=1.0)
        >>> print(format_braket_notation(state))
        0.707|0⟩ + 0.707|1⟩
        
        >>> # Complex superposition
        >>> state = QuantumState(alpha=0.707, beta=0.707j, coherence=1.0)
        >>> print(format_braket_notation(state))
        0.707|0⟩ + 0.707i|1⟩
        
        >>> # Ground state
        >>> state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
        >>> print(format_braket_notation(state))
        |0⟩
        
        >>> # Excited state
        >>> state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        >>> print(format_braket_notation(state))
        |1⟩
    """
    # Helper function to format a complex coefficient
    def format_coefficient(coeff: complex, is_first: bool = False) -> str:
        """Format a complex coefficient for display."""
        threshold = 10 ** (-precision)
        
        real_part = np.real(coeff)
        imag_part = np.imag(coeff)
        
        # Check if coefficient is effectively zero
        if abs(coeff) < threshold:
            return ""
        
        # Check if coefficient is effectively 1 or -1
        is_one = abs(abs(coeff) - 1.0) < threshold
        
        # Format based on real and imaginary components
        if abs(imag_part) < threshold:
            # Pure real coefficient
            if is_one:
                if real_part > 0:
                    return "" if is_first else "+"
                else:
                    return "-"
            else:
                val = round(real_part, precision)
                if is_first:
                    return f"{val}"
                else:
                    return f"+ {val}" if val >= 0 else f"- {abs(val)}"
        
        elif abs(real_part) < threshold:
            # Pure imaginary coefficient
            if is_one:
                if imag_part > 0:
                    return "i" if is_first else "+ i"
                else:
                    return "-i"
            else:
                val = round(imag_part, precision)
                if is_first:
                    return f"{val}i"
                else:
                    return f"+ {val}i" if val >= 0 else f"- {abs(val)}i"
        
        else:
            # Complex coefficient with both real and imaginary parts
            real_val = round(real_part, precision)
            imag_val = round(imag_part, precision)
            
            if is_first:
                if imag_val >= 0:
                    return f"({real_val}+{imag_val}i)"
                else:
                    return f"({real_val}{imag_val}i)"
            else:
                if real_val >= 0:
                    if imag_val >= 0:
                        return f"+ ({real_val}+{imag_val}i)"
                    else:
                        return f"+ ({real_val}{imag_val}i)"
                else:
                    if imag_val >= 0:
                        return f"- ({abs(real_val)}+{imag_val}i)"
                    else:
                        return f"- ({abs(real_val)}{imag_val}i)"
    
    # Format alpha coefficient
    alpha_str = format_coefficient(state.alpha, is_first=True)
    threshold = 10 ** (-precision)
    
    # Check if alpha is effectively zero
    if abs(state.alpha) < threshold:
        # State is just |1⟩
        beta_str = format_coefficient(state.beta, is_first=True)
        if beta_str == "" or beta_str == "+":
            return "|1⟩"
        elif beta_str == "-":
            return "-|1⟩"
        else:
            return f"{beta_str}|1⟩"
    
    # Check if beta is effectively zero
    if abs(state.beta) < threshold:
        # State is just |0⟩
        if alpha_str == "" or alpha_str == "+":
            return "|0⟩"
        elif alpha_str == "-":
            return "-|0⟩"
        else:
            return f"{alpha_str}|0⟩"
    
    # Both components present - full superposition
    beta_str = format_coefficient(state.beta, is_first=False)
    
    # Build the full notation
    if alpha_str == "" or alpha_str == "+":
        result = f"|0⟩ {beta_str}|1⟩"
    elif alpha_str == "-":
        result = f"-|0⟩ {beta_str}|1⟩"
    else:
        result = f"{alpha_str}|0⟩ {beta_str}|1⟩"
    
    # Clean up extra spaces
    result = result.replace("  ", " ").strip()
    
    return result
