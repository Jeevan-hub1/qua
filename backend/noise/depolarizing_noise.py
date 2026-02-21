"""
Depolarizing Noise Model

This module implements the depolarizing noise model for single-qubit quantum states.
Depolarizing noise represents random quantum errors modeled as probabilistic
applications of Pauli operators (X, Y, Z). This is one of the most important
noise models in quantum computing as it captures the effect of random bit flips,
phase flips, and combined bit-phase flips.

Physical Background:
-------------------
In real quantum systems, interactions with the environment can cause random
errors that transform the quantum state in unpredictable ways. Depolarizing
noise models these errors as a uniform mixture of the three Pauli operators:
- Pauli X: Bit flip (|0⟩ ↔ |1⟩)
- Pauli Y: Bit-phase flip (combined X and Z with phase)
- Pauli Z: Phase flip (|1⟩ → -|1⟩)

The depolarizing channel is also known as:
- White noise (in quantum information theory)
- Isotropic noise (due to its symmetry properties)
- Pauli channel (when generalized to arbitrary Pauli probabilities)

Mathematical Model:
------------------
The exact quantum mechanical description uses the depolarizing channel:

    ρ(t) = (1-p) ρ(0) + (p/3)[X ρ(0) X + Y ρ(0) Y + Z ρ(0) Z]

where p is the depolarizing probability per time step, and X, Y, Z are the
Pauli matrices:
    X = [[0, 1], [1, 0]]    (bit flip)
    Y = [[0, -i], [i, 0]]   (bit-phase flip)
    Z = [[1, 0], [0, -1]]   (phase flip)

For computational efficiency, Q-FRAG uses a simplified stochastic model:
- With probability p, an error occurs
- If error occurs, randomly select one of X, Y, or Z with equal probability
- Apply the selected Pauli operator to the state vector
- Update coherence to reflect the error

This approximation is valid in the weak noise regime (p << 1) and provides
qualitatively correct behavior while maintaining real-time performance.

Pauli Operator Effects on State Vector:
---------------------------------------
For a state |ψ⟩ = α|0⟩ + β|1⟩:

Pauli X (bit flip):
    X|ψ⟩ = β|0⟩ + α|1⟩
    Effect: Swap α and β

Pauli Y (bit-phase flip):
    Y|ψ⟩ = iβ|0⟩ - iα|1⟩
    Effect: Swap α and β with phase factor i

Pauli Z (phase flip):
    Z|ψ⟩ = α|0⟩ - β|1⟩
    Effect: Negate β

Typical Depolarizing Rates:
---------------------------
- Superconducting qubits: 0.1-1% per gate operation
- Trapped ions: 0.01-0.1% per gate operation
- Quantum dots: 1-10% per operation
- NV centers: 0.1-1% per operation

For Q-FRAG educational purposes, we use the range 0-10% per time step to enable
observable errors on human timescales while remaining in the weak noise regime.

Physical Intuition:
------------------
Imagine a quantum state as a delicate configuration that can be randomly
perturbed by environmental interactions. Depolarizing noise is like randomly
shaking the system, causing it to jump to different configurations. Over time,
these random jumps cause the state to "forget" its initial configuration and
approach a maximally mixed state (the center of the Bloch sphere).
"""

import numpy as np
from noise.noise_model import NoiseModel
from models.quantum_state import QuantumState


class DepolarizingNoise(NoiseModel):
    """
    Depolarizing noise model for single-qubit quantum states.
    
    This class implements random Pauli error noise, which models the physical
    process of random quantum errors caused by environmental interactions. The
    implementation uses a simplified stochastic model that randomly applies one
    of the three Pauli operators (X, Y, Z) with equal probability when an error
    occurs.
    
    Physical Process:
    ----------------
    Depolarizing noise represents the effect of random environmental interactions
    that cause unpredictable transformations of the quantum state. Unlike T1 and
    T2 noise (which have specific directional effects), depolarizing noise is
    isotropic - it affects all directions on the Bloch sphere equally. This makes
    it a useful model for generic quantum errors.
    
    The error process is characterized by a single parameter: the depolarizing
    rate p, which is the probability that an error occurs in a given time step.
    When an error occurs, one of the three Pauli operators is applied with equal
    probability (1/3 each).
    
    Simplified Model:
    ----------------
    For each time step dt, the model:
    1. With probability p (depolarizing_rate), an error occurs
    2. If error occurs, randomly select X, Y, or Z with equal probability
    3. Apply the selected Pauli operator to the state vector:
       - Pauli X: Swap α and β (bit flip)
       - Pauli Y: Swap α and β with phase factor i (bit-phase flip)
       - Pauli Z: Negate β (phase flip)
    4. Update coherence to reflect the error
    
    This approach approximates the continuous depolarizing channel using discrete
    stochastic events. The approximation is accurate when p << 1 (weak noise
    regime) and provides computational efficiency for real-time simulation.
    
    Coherence Update:
    ----------------
    Depolarizing noise reduces coherence because it introduces randomness into
    the state evolution. Each error event causes the state to become less pure,
    moving it toward the center of the Bloch sphere. The coherence decay depends
    on the error rate and the number of errors that have occurred.
    
    Attributes:
    ----------
    None (stateless noise model)
    
    Methods:
    -------
    apply(state, dt, params) -> QuantumState
        Apply depolarizing noise to a quantum state for time step dt.
    
    Example Usage:
    -------------
    >>> from models.quantum_state import QuantumState
    >>> from noise.depolarizing_noise import DepolarizingNoise
    >>> import numpy as np
    >>> 
    >>> # Create a |+⟩ state (equal superposition)
    >>> state = QuantumState(
    ...     alpha=1/np.sqrt(2),
    ...     beta=1/np.sqrt(2),
    ...     coherence=1.0,
    ...     timestamp=0.0
    ... )
    >>> state.normalize()
    >>> 
    >>> # Apply depolarizing noise
    >>> depol_model = DepolarizingNoise()
    >>> params = {'depolarizing_rate': 0.01}  # 1% error rate per time step
    >>> dt = 0.1  # 0.1 microsecond time step
    >>> 
    >>> # Evolve for many time steps
    >>> for _ in range(100):
    ...     state = depol_model.apply(state, dt, params)
    >>> 
    >>> # After many steps, state should have experienced some errors
    >>> print(f"coherence = {state.coherence:.4f}")  # Should be < 1.0
    
    See Also:
    --------
    - T1Relaxation: Energy decay from |1⟩ to |0⟩
    - T2Dephasing: Phase coherence loss without energy exchange
    - NoiseModel: Abstract base class for all noise models
    
    References:
    ----------
    - Nielsen & Chuang, "Quantum Computation and Quantum Information", Chapter 8
    - Preskill, "Quantum Information and Computation", Lecture Notes Chapter 3
    - Lidar & Brun, "Quantum Error Correction", Chapter 2
    """
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """
        Apply depolarizing noise to a quantum state for a given time step.
        
        This method implements the stochastic Pauli error process that models
        random quantum errors. The implementation uses a simplified probabilistic
        model optimized for real-time performance.
        
        Algorithm:
        ---------
        1. Extract depolarizing_rate parameter from params dictionary
        2. Generate random number to determine if an error occurs
        3. If error occurs (with probability depolarizing_rate):
           a. Randomly select one of three Pauli operators (X, Y, Z)
           b. Apply the selected operator to the state vector:
              - Pauli X: α' = β, β' = α (swap amplitudes)
              - Pauli Y: α' = iβ, β' = -iα (swap with phase factor)
              - Pauli Z: α' = α, β' = -β (negate β)
           c. Update coherence to reflect the error
        4. Return the modified state
        
        The random selection of Pauli operators models the isotropic nature of
        depolarizing noise - all error types are equally likely. This is a key
        characteristic that distinguishes depolarizing noise from biased error
        models.
        
        Parameters:
        ----------
        state : QuantumState
            The current quantum state before depolarizing noise.
            Contains complex amplitudes alpha (|0⟩) and beta (|1⟩),
            coherence metric, and simulation timestamp.
            
        dt : float
            Time step duration in microseconds.
            Note: For depolarizing noise, dt is not directly used in the
            calculation since the depolarizing_rate parameter already
            represents the probability per time step. However, it's included
            for consistency with the NoiseModel interface.
            
        params : dict
            Noise parameters dictionary. Must contain:
            - 'depolarizing_rate' (float): Probability of error per time step.
                                           Typical range: 0.0 to 0.1 (0% to 10%).
                                           Values > 0.1 enter unphysical regime.
        
        Returns:
        -------
        QuantumState
            A new quantum state after depolarizing noise has been applied.
            The returned state has:
            - Possibly transformed amplitudes (if error occurred)
            - Reduced coherence metric (if error occurred)
            - Proper normalization: |alpha|² + |beta|² = 1
            - Same timestamp (time evolution handled by TimeEvolutionEngine)
        
        Raises:
        ------
        KeyError
            If 'depolarizing_rate' parameter is missing from params dictionary.
        ValueError
            If depolarizing_rate < 0 or > 1 (invalid probability).
        
        Notes:
        -----
        Physical Validity:
        - The method preserves state normalization
        - Each Pauli operator is unitary (preserves norm)
        - Coherence decreases or stays constant (never increases)
        - The transformation is completely positive and trace-preserving (CPTP)
        
        Computational Approximations:
        - Uses discrete stochastic Pauli applications instead of continuous channel
        - Valid in weak noise regime: depolarizing_rate << 1
        - Sequential application with other noise models is approximate
        - Random sampling introduces statistical variation
        
        Performance:
        - Executes in O(1) time (constant complexity)
        - Uses only basic arithmetic and random number generation
        - Typical execution time: <1 ms on standard hardware
        
        Edge Cases:
        - If depolarizing_rate = 0, no errors occur (identity operation)
        - If depolarizing_rate = 1, error always occurs (maximum noise)
        - If state is |0⟩ or |1⟩, Pauli X swaps to the other basis state
        - If state is on equator, Pauli Z only affects phase
        
        Example:
        -------
        >>> # Start with |0⟩ state
        >>> state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
        >>> state.normalize()
        >>> 
        >>> # Apply depolarizing noise with 100% error rate
        >>> depol_model = DepolarizingNoise()
        >>> new_state = depol_model.apply(
        ...     state,
        ...     dt=0.1,
        ...     params={'depolarizing_rate': 1.0}
        ... )
        >>> 
        >>> # State should have been transformed by one of X, Y, or Z
        >>> # If X was applied: new_state should be |1⟩
        >>> # If Y was applied: new_state should be i|1⟩
        >>> # If Z was applied: new_state should be |0⟩ (unchanged)
        """
        # Validate and extract depolarizing_rate parameter
        if 'depolarizing_rate' not in params:
            raise KeyError(
                "depolarizing_rate parameter is required for DepolarizingNoise model. "
                "Expected params={'depolarizing_rate': probability_per_timestep}"
            )
        
        depolarizing_rate = params['depolarizing_rate']
        
        # Validate physical parameters
        if depolarizing_rate < 0 or depolarizing_rate > 1:
            raise ValueError(
                f"depolarizing_rate must be in range [0, 1], got {depolarizing_rate}. "
                f"It represents the probability of error per time step."
            )
        
        # Create a copy of the state to avoid modifying the input
        new_state = state.copy()
        
        # Handle edge case: zero error rate means no noise
        if depolarizing_rate == 0:
            return new_state
        
        # Determine if an error occurs in this time step
        # Generate a random number in [0, 1) and compare to error probability
        if np.random.random() < depolarizing_rate:
            # An error occurs - randomly select one of the three Pauli operators
            # Each operator has equal probability (1/3)
            pauli_choice = np.random.choice(['X', 'Y', 'Z'])
            
            if pauli_choice == 'X':
                # Pauli X: Bit flip operator
                # X|ψ⟩ = X(α|0⟩ + β|1⟩) = α|1⟩ + β|0⟩ = β|0⟩ + α|1⟩
                # Effect: Swap the amplitudes of |0⟩ and |1⟩
                new_state.alpha, new_state.beta = new_state.beta, new_state.alpha
                
            elif pauli_choice == 'Y':
                # Pauli Y: Bit-phase flip operator
                # Y|ψ⟩ = Y(α|0⟩ + β|1⟩) = iα|1⟩ - iβ|0⟩ = -iβ|0⟩ + iα|1⟩
                # Effect: Swap amplitudes with phase factor i
                # Note: Y = iXZ, so it combines bit flip with phase flip
                new_state.alpha, new_state.beta = (
                    1j * new_state.beta,
                    -1j * new_state.alpha
                )
                
            else:  # pauli_choice == 'Z'
                # Pauli Z: Phase flip operator
                # Z|ψ⟩ = Z(α|0⟩ + β|1⟩) = α|0⟩ - β|1⟩
                # Effect: Negate the amplitude of |1⟩
                new_state.beta = -new_state.beta
            
            # Update coherence to reflect the error
            # Each error event reduces coherence by mixing the state
            # The coherence reduction factor depends on the error rate
            # For simplicity, we use a factor that reflects the discrete error
            coherence_reduction = 1.0 - depolarizing_rate
            new_state.coherence *= coherence_reduction
            
            # Ensure coherence stays in valid range [0, 1]
            new_state.coherence = np.clip(new_state.coherence, 0.0, 1.0)
        
        # Return the evolved state
        # Note: timestamp is NOT updated here - that's handled by TimeEvolutionEngine
        return new_state
