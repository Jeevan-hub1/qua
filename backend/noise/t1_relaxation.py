"""
T1 Relaxation Noise Model

This module implements the T1 (energy relaxation) noise model for single-qubit
quantum states. T1 relaxation represents the physical process by which an excited
quantum state |1⟩ loses energy and decays to the ground state |0⟩.

Physical Background:
-------------------
In real quantum systems, excited states are unstable and spontaneously emit energy
to the environment, causing the qubit to relax from |1⟩ toward |0⟩. This process
is characterized by the T1 time constant, which measures how long it takes for the
excited state population to decay to 1/e (≈37%) of its initial value.

The T1 relaxation process is also known as:
- Amplitude damping (in quantum information theory)
- Spontaneous emission (in quantum optics)
- Energy relaxation (in superconducting qubits)
- Longitudinal relaxation (in NMR/MRI)

Mathematical Model:
------------------
The exact quantum mechanical description uses the amplitude damping channel:

    ρ(t) = E₀ ρ(0) E₀† + E₁ ρ(0) E₁†

where the Kraus operators are:
    E₀ = |0⟩⟨0| + √(1-γ) |1⟩⟨1|
    E₁ = √γ |1⟩⟨0|
    γ = 1 - exp(-t/T1)

For computational efficiency, Q-FRAG uses a simplified stochastic model:
- Compute decay probability: p = 1 - exp(-dt/T1)
- With probability p, apply the transition |1⟩ → |0⟩
- Update coherence to reflect the mixing of populations

This approximation is valid in the weak noise regime (dt << T1) and provides
qualitatively correct behavior while maintaining real-time performance.

Typical T1 Values:
-----------------
- Superconducting qubits: 10-100 μs
- Trapped ions: 1-10 seconds
- NV centers in diamond: 1-10 ms
- Quantum dots: 1-100 μs

For Q-FRAG educational purposes, we use the range 1-1000 μs to enable
observable decay on human timescales.
"""

import numpy as np
from noise.noise_model import NoiseModel
from models.quantum_state import QuantumState


class T1Relaxation(NoiseModel):
    """
    T1 energy relaxation noise model for single-qubit quantum states.
    
    This class implements amplitude damping noise, which models the physical
    process of energy decay from the excited state |1⟩ to the ground state |0⟩.
    The implementation uses a simplified stochastic model optimized for real-time
    performance while maintaining qualitatively correct physics.
    
    Physical Process:
    ----------------
    T1 relaxation represents the loss of energy from a quantum system to its
    environment. When a qubit is in the excited state |1⟩, it can spontaneously
    emit a photon (or phonon) and transition to the ground state |0⟩. This is
    an irreversible process that reduces the excited state population over time.
    
    The decay follows an exponential law:
        P₁(t) = P₁(0) × exp(-t/T1)
    
    where P₁(t) is the probability of being in state |1⟩ at time t, and T1 is
    the characteristic relaxation time.
    
    Simplified Model:
    ----------------
    For each time step dt, the model:
    1. Computes the decay probability: p = 1 - exp(-dt/T1)
    2. With probability p, applies the stochastic transition |1⟩ → |0⟩
    3. Updates the coherence metric to reflect population mixing
    
    This approach approximates the continuous amplitude damping channel using
    discrete probabilistic events. The approximation is accurate when dt << T1
    (weak noise regime) and provides computational efficiency for real-time
    simulation.
    
    Coherence Update:
    ----------------
    T1 relaxation affects coherence in two ways:
    1. Direct coherence decay: coherence *= exp(-dt/(2*T1))
    2. Population mixing: as |1⟩ decays to |0⟩, the state becomes less pure
    
    The coherence metric tracks how "pure" the quantum state remains. Pure states
    have coherence = 1 and lie on the Bloch sphere surface. As T1 relaxation
    occurs, the state moves toward the north pole (|0⟩) while also moving inward
    toward the sphere center, reflecting the loss of quantum information.
    
    Attributes:
    ----------
    None (stateless noise model)
    
    Methods:
    -------
    apply(state, dt, params) -> QuantumState
        Apply T1 relaxation to a quantum state for time step dt.
    
    Example Usage:
    -------------
    >>> from models.quantum_state import QuantumState
    >>> from noise.t1_relaxation import T1Relaxation
    >>> 
    >>> # Create an excited state |1⟩
    >>> state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0, timestamp=0.0)
    >>> state.normalize()
    >>> 
    >>> # Apply T1 relaxation
    >>> t1_model = T1Relaxation()
    >>> params = {'T1': 50.0}  # 50 microseconds
    >>> dt = 0.1  # 0.1 microsecond time step
    >>> 
    >>> # Evolve for many time steps
    >>> for _ in range(100):
    ...     state = t1_model.apply(state, dt, params)
    >>> 
    >>> # After 10 μs, excited state population should have decayed
    >>> print(f"|beta|^2 = {abs(state.beta)**2:.4f}")  # Should be < 1.0
    
    See Also:
    --------
    - T2Dephasing: Phase coherence loss without energy exchange
    - DepolarizingNoise: Random Pauli errors
    - NoiseModel: Abstract base class for all noise models
    
    References:
    ----------
    - Nielsen & Chuang, "Quantum Computation and Quantum Information", Chapter 8
    - Preskill, "Quantum Information and Computation", Lecture Notes Chapter 3
    - Krantz et al., "A Quantum Engineer's Guide to Superconducting Qubits"
    """
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """
        Apply T1 relaxation to a quantum state for a given time step.
        
        This method implements the stochastic amplitude damping process that
        models energy decay from |1⟩ to |0⟩. The implementation uses a
        simplified probabilistic model optimized for real-time performance.
        
        Algorithm:
        ---------
        1. Extract T1 parameter from params dictionary
        2. Compute decay probability: p = 1 - exp(-dt/T1)
        3. Generate random number to determine if decay occurs
        4. If decay occurs (with probability p):
           a. Transfer amplitude from |1⟩ to |0⟩
           b. Specifically: α' = α + β, β' = 0
           c. Renormalize the state
        5. Update coherence metric: coherence *= exp(-dt/(2*T1))
        6. Return the modified state
        
        The coherence decay factor of exp(-dt/(2*T1)) comes from the fact that
        T1 relaxation causes both energy decay and dephasing. The relationship
        between T1 and pure dephasing time T_φ is: 1/T2 = 1/(2*T1) + 1/T_φ.
        
        Parameters:
        ----------
        state : QuantumState
            The current quantum state before T1 relaxation.
            Contains complex amplitudes alpha (|0⟩) and beta (|1⟩),
            coherence metric, and simulation timestamp.
            
        dt : float
            Time step duration in microseconds.
            Typical values: 0.01 to 1.0 μs.
            Must be positive and much smaller than T1 for accuracy.
            
        params : dict
            Noise parameters dictionary. Must contain:
            - 'T1' (float): T1 relaxation time in microseconds.
                           Typical range: 1 to 1000 μs.
                           Larger T1 means slower decay (better qubit).
        
        Returns:
        -------
        QuantumState
            A new quantum state after T1 relaxation has been applied.
            The returned state has:
            - Reduced excited state population |beta|²
            - Increased ground state population |alpha|²
            - Reduced coherence metric
            - Proper normalization: |alpha|² + |beta|² = 1
            - Same timestamp (time evolution handled by TimeEvolutionEngine)
        
        Raises:
        ------
        KeyError
            If 'T1' parameter is missing from params dictionary.
        ValueError
            If T1 <= 0 or dt < 0 (unphysical parameters).
        
        Notes:
        -----
        Physical Validity:
        - The method preserves state normalization
        - Excited state population |beta|² decreases monotonically
        - Ground state population |alpha|² increases monotonically
        - Coherence decreases monotonically (never increases)
        - The transformation is completely positive and trace-preserving (CPTP)
        
        Computational Approximations:
        - Uses discrete stochastic transitions instead of continuous evolution
        - Valid in weak noise regime: dt << T1
        - Sequential application with other noise models is approximate
        - Random sampling introduces statistical variation
        
        Performance:
        - Executes in O(1) time (constant complexity)
        - Uses only basic arithmetic and one random number generation
        - Typical execution time: <1 ms on standard hardware
        
        Edge Cases:
        - If beta ≈ 0 (already in ground state), no decay occurs
        - If T1 → ∞, decay probability → 0 (no relaxation)
        - If T1 → 0, decay probability → 1 (immediate collapse to |0⟩)
        - If dt → 0, decay probability → 0 (no time for relaxation)
        
        Example:
        -------
        >>> # Start with excited state |1⟩
        >>> state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        >>> state.normalize()
        >>> 
        >>> # Apply T1 relaxation with T1 = 50 μs, dt = 0.1 μs
        >>> t1_model = T1Relaxation()
        >>> new_state = t1_model.apply(state, dt=0.1, params={'T1': 50.0})
        >>> 
        >>> # Check that excited state population decreased
        >>> initial_pop = abs(state.beta)**2
        >>> final_pop = abs(new_state.beta)**2
        >>> assert final_pop <= initial_pop
        >>> 
        >>> # Check that coherence decreased
        >>> assert new_state.coherence <= state.coherence
        """
        # Validate and extract T1 parameter
        if 'T1' not in params:
            raise KeyError(
                "T1 parameter is required for T1Relaxation noise model. "
                "Expected params={'T1': relaxation_time_in_microseconds}"
            )
        
        T1 = params['T1']
        
        # Validate physical parameters
        if T1 <= 0:
            raise ValueError(
                f"T1 must be positive, got T1={T1}. "
                f"T1 represents the relaxation time constant in microseconds."
            )
        
        if dt < 0:
            raise ValueError(
                f"Time step dt must be non-negative, got dt={dt}"
            )
        
        # Create a copy of the state to avoid modifying the input
        new_state = state.copy()
        
        # Handle edge case: zero time step means no evolution
        if dt == 0:
            return new_state
        
        # Compute the decay probability for this time step
        # p = 1 - exp(-dt/T1) is the probability that a |1⟩ state decays to |0⟩
        # This comes from the exponential decay law: P₁(t) = P₁(0) × exp(-t/T1)
        decay_probability = 1.0 - np.exp(-dt / T1)
        
        # Stochastic transition: with probability p, apply |1⟩ → |0⟩
        # Generate a random number in [0, 1) and compare to decay probability
        if np.random.random() < decay_probability:
            # Apply the amplitude damping transition
            # The |1⟩ amplitude is transferred to |0⟩
            # Physically: the qubit emits energy and collapses to ground state
            new_state.alpha = new_state.alpha + new_state.beta
            new_state.beta = 0.0 + 0.0j
            
            # Renormalize to ensure |alpha|² + |beta|² = 1
            # This is necessary because we're using a simplified stochastic model
            new_state.normalize()
        
        # Update coherence metric
        # T1 relaxation causes coherence decay with time constant 2*T1
        # This reflects the fact that T1 contributes to both energy decay
        # and dephasing: 1/T2 = 1/(2*T1) + 1/T_φ
        coherence_decay_factor = np.exp(-dt / (2.0 * T1))
        new_state.coherence *= coherence_decay_factor
        
        # Ensure coherence stays in valid range [0, 1]
        # This handles potential numerical precision issues
        new_state.coherence = np.clip(new_state.coherence, 0.0, 1.0)
        
        # Return the evolved state
        # Note: timestamp is NOT updated here - that's handled by TimeEvolutionEngine
        return new_state
