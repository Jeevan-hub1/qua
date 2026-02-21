"""
Readout Error Noise Model

This module implements the readout error noise model for quantum measurements.
Readout error represents the imperfection of real quantum measurement devices,
which can incorrectly report the measurement outcome even when the quantum state
is correctly prepared.

Physical Background:
-------------------
In real quantum systems, measurement is not perfect. When we measure a qubit in
state |0⟩, the measurement apparatus might incorrectly report |1⟩, and vice versa.
This error occurs due to:
- Thermal noise in the measurement electronics
- Finite signal-to-noise ratio in the readout amplifier
- State preparation errors before measurement
- Crosstalk from neighboring qubits
- Imperfect discrimination between |0⟩ and |1⟩ signals

Readout error is characterized by two probabilities:
- P(report 1 | actual 0): Probability of false positive
- P(report 0 | actual 1): Probability of false negative

For simplicity, Q-FRAG uses a symmetric readout error model where both
probabilities are equal, characterized by a single parameter: readout_error.

Mathematical Model:
------------------
The readout error channel can be represented as a classical bit-flip channel
applied after the quantum measurement:

    Measured outcome = {
        ideal_outcome           with probability (1 - p)
        1 - ideal_outcome       with probability p
    }

where p is the readout error probability.

This is distinct from quantum bit-flip noise (Pauli X errors) because readout
error occurs AFTER the quantum state has collapsed to a classical bit. It's a
classical error on classical information, not a quantum error on quantum states.

Typical Readout Error Values:
-----------------------------
- Superconducting qubits: 1-5% (state-of-the-art: <0.1%)
- Trapped ions: 0.1-1%
- NV centers in diamond: 1-10%
- Quantum dots: 5-20%

For Q-FRAG educational purposes, we use the range 0-20% to make the effect
clearly visible in demonstrations.

Implementation Note:
-------------------
Unlike other noise models (T1, T2, depolarizing), readout error does NOT modify
the quantum state during time evolution. Instead, it affects the measurement
outcome. However, to maintain consistency with the NoiseModel interface, this
class provides an `apply()` method that returns the state unchanged, and a
separate `apply_to_measurement()` method that flips measurement outcomes.

The `apply()` method is a no-op because readout error is a measurement-time
effect, not a state evolution effect. The actual error is applied in the
QuantumState.measure() method or in measurement endpoints.
"""

import numpy as np
from noise.noise_model import NoiseModel
from models.quantum_state import QuantumState


class ReadoutError(NoiseModel):
    """
    Readout error noise model for quantum measurements.
    
    This class implements measurement errors that occur when reading out the
    quantum state. Unlike other noise models that modify the quantum state
    during evolution, readout error affects the classical measurement outcome
    after the quantum state has collapsed.
    
    Physical Process:
    ----------------
    Readout error represents the imperfection of measurement devices. When a
    qubit is measured, the measurement apparatus must distinguish between the
    |0⟩ and |1⟩ states based on physical signals (e.g., microwave reflections,
    fluorescence photons, charge states). Due to noise and finite signal-to-noise
    ratio, the apparatus can misidentify the state.
    
    The error model is symmetric: both 0→1 and 1→0 errors occur with the same
    probability p (the readout_error parameter). This is a simplification of
    real systems where the two error rates may differ, but it captures the
    essential physics for educational purposes.
    
    Simplified Model:
    ----------------
    For each measurement outcome:
    1. Obtain the ideal measurement result (0 or 1) from the quantum state
    2. With probability p, flip the outcome: 0→1 or 1→0
    3. Return the possibly-flipped outcome
    
    This is a classical error channel applied to classical bits, not a quantum
    channel applied to quantum states. The quantum state itself is not affected
    by readout error - only our knowledge of the measurement outcome is corrupted.
    
    Distinction from Quantum Errors:
    -------------------------------
    It's important to distinguish readout error from quantum bit-flip errors:
    
    - Quantum bit-flip (Pauli X): Occurs during state evolution, flips the
      quantum state |0⟩ ↔ |1⟩ before measurement. This is a real physical
      error that changes the quantum information.
    
    - Readout error: Occurs during measurement, flips the classical outcome
      after the quantum state has collapsed. The quantum state was correct,
      but we recorded the wrong answer.
    
    Both types of errors produce the same observable effect (wrong measurement
    outcome), but they have different physical origins and require different
    error correction strategies.
    
    Attributes:
    ----------
    None (stateless noise model)
    
    Methods:
    -------
    apply(state, dt, params) -> QuantumState
        No-op method for interface compatibility. Returns state unchanged.
        
    apply_to_measurement(measured_value, params) -> int
        Apply readout error to a measurement outcome.
    
    Example Usage:
    -------------
    >>> from models.quantum_state import QuantumState
    >>> from noise.readout_error import ReadoutError
    >>> 
    >>> # Create a ground state |0⟩
    >>> state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0, timestamp=0.0)
    >>> 
    >>> # Perform ideal measurement (should always return 0)
    >>> ideal_outcome = state.measure(readout_error=0.0)
    >>> print(f"Ideal outcome: {ideal_outcome}")  # Always 0
    >>> 
    >>> # Apply readout error
    >>> readout_model = ReadoutError()
    >>> params = {'readout_error': 0.1}  # 10% error rate
    >>> 
    >>> # Simulate many measurements with readout error
    >>> outcomes = []
    >>> for _ in range(1000):
    ...     ideal = state.measure(readout_error=0.0)
    ...     noisy = readout_model.apply_to_measurement(ideal, params)
    ...     outcomes.append(noisy)
    >>> 
    >>> # About 10% should be flipped from 0 to 1
    >>> error_rate = sum(outcomes) / len(outcomes)
    >>> print(f"Observed error rate: {error_rate:.2%}")  # Should be ~10%
    
    See Also:
    --------
    - T1Relaxation: Energy decay noise (quantum error)
    - T2Dephasing: Phase coherence loss (quantum error)
    - DepolarizingNoise: Random Pauli errors (quantum error)
    - NoiseModel: Abstract base class for all noise models
    
    References:
    ----------
    - Nielsen & Chuang, "Quantum Computation and Quantum Information", Chapter 8
    - Magesan et al., "Modeling quantum noise for efficient testing of fault-tolerant circuits"
    - Macklin et al., "A near-quantum-limited Josephson traveling-wave parametric amplifier"
    """
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """
        No-op method for interface compatibility with NoiseModel.
        
        Readout error does not modify the quantum state during time evolution.
        It only affects measurement outcomes. This method is provided to satisfy
        the NoiseModel interface contract, but it simply returns the input state
        unchanged.
        
        The actual readout error is applied via the `apply_to_measurement()`
        method, which operates on classical measurement outcomes rather than
        quantum states.
        
        Parameters:
        ----------
        state : QuantumState
            The current quantum state (returned unchanged).
            
        dt : float
            Time step duration in microseconds (ignored).
            
        params : dict
            Noise parameters dictionary (ignored).
            May contain 'readout_error' key, but it's not used here.
        
        Returns:
        -------
        QuantumState
            The input state, completely unchanged.
        
        Notes:
        -----
        Design Rationale:
        - Readout error is fundamentally different from other noise types
        - T1, T2, and depolarizing noise modify quantum states during evolution
        - Readout error modifies classical outcomes during measurement
        - This method exists only for architectural consistency
        
        If you want to apply readout error, use `apply_to_measurement()` instead.
        
        Example:
        -------
        >>> state = QuantumState(alpha=0.6, beta=0.8, coherence=1.0)
        >>> readout_model = ReadoutError()
        >>> new_state = readout_model.apply(state, dt=0.1, params={'readout_error': 0.1})
        >>> assert new_state == state  # State is unchanged
        """
        # Readout error does not affect the quantum state during evolution.
        # It only affects measurement outcomes, which are handled separately.
        # Return the state unchanged.
        return state.copy()
    
    def apply_to_measurement(self, measured_value: int, params: dict) -> int:
        """
        Apply readout error to a measurement outcome.
        
        This method simulates the imperfection of real quantum measurement
        devices by probabilistically flipping the measurement outcome. The
        flip occurs with probability specified by the readout_error parameter.
        
        Algorithm:
        ---------
        1. Extract readout_error probability from params dictionary
        2. Generate a random number in [0, 1)
        3. If random number < readout_error:
           a. Flip the outcome: 0→1 or 1→0
        4. Otherwise, return the original outcome
        
        This implements a symmetric binary symmetric channel (BSC) where both
        0→1 and 1→0 errors occur with equal probability.
        
        Parameters:
        ----------
        measured_value : int
            The ideal measurement outcome before readout error.
            Must be either 0 or 1.
            Typically obtained from QuantumState.measure() with readout_error=0.0.
            
        params : dict
            Noise parameters dictionary. Must contain:
            - 'readout_error' (float): Probability of flipping the outcome.
                                      Range: [0, 1]
                                      Typical values: 0.01 to 0.2
                                      0.0 = perfect readout
                                      0.5 = completely random readout
        
        Returns:
        -------
        int
            The measurement outcome after applying readout error.
            Either 0 or 1, possibly flipped from the input.
        
        Raises:
        ------
        KeyError
            If 'readout_error' parameter is missing from params dictionary.
        ValueError
            If measured_value is not 0 or 1.
            If readout_error is not in range [0, 1].
        
        Notes:
        -----
        Physical Interpretation:
        - readout_error = 0.0: Perfect measurement, no errors
        - readout_error = 0.05: 5% chance of misreading the state
        - readout_error = 0.5: Completely random, no information
        - readout_error > 0.5: Worse than random (can be corrected by flipping)
        
        Statistical Properties:
        - Expected error rate equals readout_error parameter
        - Errors are independent across measurements
        - Symmetric: P(0→1) = P(1→0) = readout_error
        
        Performance:
        - Executes in O(1) time (constant complexity)
        - Uses only one random number generation
        - Typical execution time: <0.1 ms
        
        Edge Cases:
        - readout_error = 0: Always returns measured_value unchanged
        - readout_error = 1: Always flips the outcome
        - measured_value must be 0 or 1 (validated)
        
        Example:
        -------
        >>> readout_model = ReadoutError()
        >>> params = {'readout_error': 0.1}  # 10% error rate
        >>> 
        >>> # Simulate many measurements of |0⟩ state
        >>> outcomes = []
        >>> for _ in range(1000):
        ...     ideal_outcome = 0  # We know the state is |0⟩
        ...     noisy_outcome = readout_model.apply_to_measurement(ideal_outcome, params)
        ...     outcomes.append(noisy_outcome)
        >>> 
        >>> # Count how many were flipped to 1
        >>> error_count = sum(outcomes)
        >>> error_rate = error_count / len(outcomes)
        >>> print(f"Observed error rate: {error_rate:.2%}")
        >>> # Should be close to 10%
        
        >>> # Test with |1⟩ state
        >>> outcomes = []
        >>> for _ in range(1000):
        ...     ideal_outcome = 1  # We know the state is |1⟩
        ...     noisy_outcome = readout_model.apply_to_measurement(ideal_outcome, params)
        ...     outcomes.append(noisy_outcome)
        >>> 
        >>> # Count how many were flipped to 0
        >>> error_count = sum(1 for x in outcomes if x == 0)
        >>> error_rate = error_count / len(outcomes)
        >>> print(f"Observed error rate: {error_rate:.2%}")
        >>> # Should also be close to 10%
        """
        # Validate measured_value
        if measured_value not in [0, 1]:
            raise ValueError(
                f"measured_value must be 0 or 1, got {measured_value}. "
                f"Readout error applies to binary measurement outcomes only."
            )
        
        # Validate and extract readout_error parameter
        if 'readout_error' not in params:
            raise KeyError(
                "readout_error parameter is required for ReadoutError noise model. "
                "Expected params={'readout_error': flip_probability}"
            )
        
        readout_error = params['readout_error']
        
        # Validate readout_error is in valid range
        if not (0.0 <= readout_error <= 1.0):
            raise ValueError(
                f"readout_error must be in range [0, 1], got {readout_error}. "
                f"This represents the probability of flipping the measurement outcome."
            )
        
        # Apply readout error: flip outcome with probability readout_error
        # Generate a random number in [0, 1) and compare to error probability
        if np.random.random() < readout_error:
            # Flip the outcome: 0→1 or 1→0
            # This is equivalent to XOR with 1, or (1 - measured_value)
            return 1 - measured_value
        else:
            # No error: return the original outcome
            return measured_value
