"""
T2 Dephasing Noise Model

This module implements the T2 (phase coherence) noise model for single-qubit
quantum states. T2 dephasing represents the physical process by which a quantum
superposition loses its phase coherence without exchanging energy with the
environment.

Physical Background:
-------------------
In real quantum systems, quantum superpositions are fragile and lose their
phase relationships over time due to interactions with environmental fluctuations.
Unlike T1 relaxation (which involves energy exchange), T2 dephasing is a pure
phase randomization process that destroys quantum coherence while preserving
energy populations.

The T2 dephasing process is also known as:
- Pure dephasing or transverse relaxation (in NMR/MRI)
- Phase damping (in quantum information theory)
- Elastic scattering (in quantum optics)
- Phase noise (in superconducting qubits)

Mathematical Model:
------------------
The exact quantum mechanical description uses the phase damping channel:

    ρ(t) = E₀ ρ(0) E₀† + E₁ ρ(0) E₁†

where the Kraus operators are:
    E₀ = |0⟩⟨0| + √(1-λ) |1⟩⟨1|
    E₁ = √λ |1⟩⟨1|
    λ = 1 - exp(-t/T2)

For computational efficiency, Q-FRAG uses a simplified stochastic model:
- Generate random phase perturbation: φ ~ N(0, dt/T2)
- Apply phase to β: β *= exp(iφ)
- Update coherence: coherence *= exp(-dt/T2)

This approximation is valid in the weak noise regime (dt << T2) and provides
qualitatively correct behavior while maintaining real-time performance.

Relationship Between T1 and T2:
------------------------------
In quantum systems, T2 is always constrained by T1:
    1/T2 = 1/(2*T1) + 1/T_φ

where T_φ is the pure dephasing time. This means:
    T2 ≤ 2*T1 (always)

The T1 process contributes to dephasing because energy relaxation randomizes
the phase. Pure dephasing (T_φ) adds additional phase noise without energy loss.

Typical T2 Values:
-----------------
- Superconducting qubits: 1-100 μs (often T2 ≈ T1)
- Trapped ions: 0.1-1 seconds (T2 < T1 due to magnetic field noise)
- NV centers in diamond: 0.1-1 ms
- Quantum dots: 0.1-10 μs

For Q-FRAG educational purposes, we use the range 0.5-1000 μs to enable
observable dephasing on human timescales.

Physical Intuition:
------------------
Imagine a quantum superposition as a spinning arrow on the Bloch sphere equator.
T2 dephasing causes the arrow to "blur" as its phase becomes uncertain, like
a spinning top that wobbles. The state remains on the equator (no energy change)
but the phase relationship between |0⟩ and |1⟩ becomes randomized. Eventually,
the state appears to be at the center of the sphere (maximally mixed) even though
the energy hasn't changed.
"""

import numpy as np
from noise.noise_model import NoiseModel
from models.quantum_state import QuantumState


class T2Dephasing(NoiseModel):
    """
    T2 phase coherence loss noise model for single-qubit quantum states.
    
    This class implements phase damping noise, which models the physical
    process of phase coherence loss without energy exchange. The implementation
    uses a simplified stochastic phase perturbation model optimized for real-time
    performance while maintaining qualitatively correct physics.
    
    Physical Process:
    ----------------
    T2 dephasing represents the loss of phase coherence in a quantum superposition
    due to environmental fluctuations. Unlike T1 relaxation, dephasing does not
    change the populations |α|² and |β|², but it randomizes the relative phase
    between the |0⟩ and |1⟩ components. This destroys quantum interference effects
    and causes superposition states to behave more like classical mixtures.
    
    The coherence decay follows an exponential law:
        coherence(t) = coherence(0) × exp(-t/T2)
    
    where T2 is the characteristic dephasing time.
    
    Simplified Model:
    ----------------
    For each time step dt, the model:
    1. Generates a random phase perturbation: φ ~ N(0, dt/T2)
    2. Applies the phase to β: β *= exp(iφ)
    3. Updates coherence: coherence *= exp(-dt/T2)
    
    This approach approximates the continuous phase damping channel using
    discrete stochastic phase kicks. The approximation is accurate when dt << T2
    (weak noise regime) and provides computational efficiency for real-time
    simulation.
    
    Coherence Update:
    ----------------
    T2 dephasing directly reduces the coherence metric, which tracks how "pure"
    the quantum state remains. Pure states have coherence = 1 and lie on the
    Bloch sphere surface. As T2 dephasing occurs, the state moves inward toward
    the sphere center while maintaining its angular position (no energy change).
    
    The coherence decay is exponential:
        coherence(t + dt) = coherence(t) × exp(-dt/T2)
    
    This reflects the fact that phase information is being lost to the environment
    in an irreversible manner.
    
    Attributes:
    ----------
    None (stateless noise model)
    
    Methods:
    -------
    apply(state, dt, params) -> QuantumState
        Apply T2 dephasing to a quantum state for time step dt.
    
    Example Usage:
    -------------
    >>> from models.quantum_state import QuantumState
    >>> from noise.t2_dephasing import T2Dephasing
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
    >>> # Apply T2 dephasing
    >>> t2_model = T2Dephasing()
    >>> params = {'T2': 30.0}  # 30 microseconds
    >>> dt = 0.1  # 0.1 microsecond time step
    >>> 
    >>> # Evolve for many time steps
    >>> for _ in range(100):
    ...     state = t2_model.apply(state, dt, params)
    >>> 
    >>> # After 10 μs, coherence should have decayed
    >>> print(f"coherence = {state.coherence:.4f}")  # Should be < 1.0
    
    See Also:
    --------
    - T1Relaxation: Energy decay from |1⟩ to |0⟩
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
        Apply T2 dephasing to a quantum state for a given time step.
        
        This method implements the stochastic phase damping process that
        models phase coherence loss without energy exchange. The implementation
        uses a simplified probabilistic model optimized for real-time performance.
        
        Algorithm:
        ---------
        1. Extract T2 parameter from params dictionary
        2. Generate random phase perturbation: φ ~ N(0, σ²) where σ² = dt/T2
        3. Apply phase to β: β' = β × exp(iφ)
        4. Update coherence metric: coherence *= exp(-dt/T2)
        5. Ensure coherence stays in valid range [0, 1]
        6. Return the modified state
        
        The random phase perturbation models the stochastic nature of environmental
        fluctuations. Over many time steps, these random phases accumulate and
        cause the off-diagonal density matrix elements to decay exponentially.
        
        Parameters:
        ----------
        state : QuantumState
            The current quantum state before T2 dephasing.
            Contains complex amplitudes alpha (|0⟩) and beta (|1⟩),
            coherence metric, and simulation timestamp.
            
        dt : float
            Time step duration in microseconds.
            Typical values: 0.01 to 1.0 μs.
            Must be positive and much smaller than T2 for accuracy.
            
        params : dict
            Noise parameters dictionary. Must contain:
            - 'T2' (float): T2 dephasing time in microseconds.
                           Typical range: 0.5 to 1000 μs.
                           Larger T2 means slower dephasing (better qubit).
        
        Returns:
        -------
        QuantumState
            A new quantum state after T2 dephasing has been applied.
            The returned state has:
            - Same populations |alpha|² and |beta|² (no energy change)
            - Modified phase relationship between α and β
            - Reduced coherence metric
            - Proper normalization: |alpha|² + |beta|² = 1
            - Same timestamp (time evolution handled by TimeEvolutionEngine)
        
        Raises:
        ------
        KeyError
            If 'T2' parameter is missing from params dictionary.
        ValueError
            If T2 <= 0 or dt < 0 (unphysical parameters).
        
        Notes:
        -----
        Physical Validity:
        - The method preserves state normalization
        - Populations |alpha|² and |beta|² remain unchanged
        - Only the relative phase between α and β is affected
        - Coherence decreases monotonically (never increases)
        - The transformation is completely positive and trace-preserving (CPTP)
        
        Computational Approximations:
        - Uses discrete stochastic phase kicks instead of continuous evolution
        - Valid in weak noise regime: dt << T2
        - Sequential application with other noise models is approximate
        - Random sampling introduces statistical variation
        
        Performance:
        - Executes in O(1) time (constant complexity)
        - Uses only basic arithmetic and one random number generation
        - Typical execution time: <1 ms on standard hardware
        
        Edge Cases:
        - If beta ≈ 0 (basis state), phase has no observable effect
        - If T2 → ∞, no dephasing occurs
        - If T2 → 0, immediate dephasing (coherence → 0)
        - If dt → 0, no time for dephasing
        
        Example:
        -------
        >>> # Start with |+⟩ state (equal superposition)
        >>> import numpy as np
        >>> state = QuantumState(
        ...     alpha=1/np.sqrt(2),
        ...     beta=1/np.sqrt(2),
        ...     coherence=1.0
        ... )
        >>> state.normalize()
        >>> 
        >>> # Apply T2 dephasing with T2 = 30 μs, dt = 0.1 μs
        >>> t2_model = T2Dephasing()
        >>> new_state = t2_model.apply(state, dt=0.1, params={'T2': 30.0})
        >>> 
        >>> # Check that populations are unchanged
        >>> initial_pop_0 = abs(state.alpha)**2
        >>> final_pop_0 = abs(new_state.alpha)**2
        >>> assert np.isclose(initial_pop_0, final_pop_0, atol=1e-10)
        >>> 
        >>> # Check that coherence decreased
        >>> assert new_state.coherence <= state.coherence
        """
        # Validate and extract T2 parameter
        if 'T2' not in params:
            raise KeyError(
                "T2 parameter is required for T2Dephasing noise model. "
                "Expected params={'T2': dephasing_time_in_microseconds}"
            )
        
        T2 = params['T2']
        
        # Validate physical parameters
        if T2 <= 0:
            raise ValueError(
                f"T2 must be positive, got T2={T2}. "
                f"T2 represents the dephasing time constant in microseconds."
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
        
        # Generate random phase perturbation from normal distribution
        # The variance σ² = dt/T2 comes from the diffusion approximation
        # of the phase damping process
        sigma = np.sqrt(dt / T2)
        phase_perturbation = np.random.normal(0, sigma)
        
        # Apply the phase perturbation to beta
        # This randomizes the relative phase between |0⟩ and |1⟩
        # Physically: environmental fluctuations cause random phase shifts
        new_state.beta = new_state.beta * np.exp(1j * phase_perturbation)
        
        # Update coherence metric
        # T2 dephasing causes exponential coherence decay
        coherence_decay_factor = np.exp(-dt / T2)
        new_state.coherence *= coherence_decay_factor
        
        # Ensure coherence stays in valid range [0, 1]
        # This handles potential numerical precision issues
        new_state.coherence = np.clip(new_state.coherence, 0.0, 1.0)
        
        # Return the evolved state
        # Note: timestamp is NOT updated here - that's handled by TimeEvolutionEngine
        return new_state
