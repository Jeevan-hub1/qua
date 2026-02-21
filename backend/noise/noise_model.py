"""
Abstract base class for quantum noise models.

This module defines the NoiseModel interface that all concrete noise implementations
must follow. The plugin architecture allows new noise types to be added independently
without modifying the core simulation engine.
"""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.quantum_state import QuantumState


class NoiseModel(ABC):
    """
    Abstract base class for all quantum noise models.
    
    This class defines the contract that all noise model implementations must follow.
    Each noise model represents a specific physical process that degrades quantum
    information, such as energy relaxation (T1), phase decoherence (T2), or random
    errors (depolarizing noise).
    
    The plugin architecture enables:
    - Independent development of new noise models
    - Modular composition of multiple noise sources
    - Clear separation between noise physics and simulation engine
    - Easy testing of individual noise mechanisms
    
    Noise Model Contract:
    ---------------------
    All concrete noise models must implement the `apply()` method, which takes a
    quantum state and returns a modified state after applying the noise process
    for a given time step.
    
    The noise application should:
    1. Preserve state vector normalization (|α|² + |β|² = 1)
    2. Update the coherence metric to reflect information loss
    3. Apply physically realistic transformations based on noise parameters
    4. Use probabilistic sampling for computational efficiency
    
    Implementation Guidelines:
    -------------------------
    - Use simplified physics models optimized for real-time performance
    - Employ probability-driven approximations rather than exact quantum channels
    - Document all simplifications and their validity regimes
    - Ensure deterministic behavior for testing (use seeded random generators)
    - Handle edge cases gracefully (e.g., zero time step, extreme parameters)
    
    Example Usage:
    -------------
    >>> class T1Relaxation(NoiseModel):
    ...     def apply(self, state, dt, params):
    ...         # Apply energy decay from |1⟩ to |0⟩
    ...         T1 = params['T1']
    ...         decay_prob = 1 - np.exp(-dt / T1)
    ...         # ... implement stochastic transition
    ...         return modified_state
    
    See Also:
    --------
    - T1Relaxation: Energy decay noise model
    - T2Dephasing: Phase coherence loss noise model
    - DepolarizingNoise: Random Pauli error noise model
    - ReadoutError: Measurement error noise model
    """
    
    @abstractmethod
    def apply(self, state: "QuantumState", dt: float, params: dict) -> "QuantumState":
        """
        Apply noise to a quantum state for a given time step.
        
        This method must be implemented by all concrete noise models. It takes the
        current quantum state and returns a new state after applying the noise
        process for time duration dt.
        
        The implementation should:
        - Create a copy of the input state (do not modify in place)
        - Apply the noise transformation according to the model's physics
        - Update both the state vector (alpha, beta) and coherence metric
        - Ensure the output state remains properly normalized
        - Use parameters from the params dictionary for noise strength
        
        Parameters
        ----------
        state : QuantumState
            The current quantum state before noise application.
            Contains complex amplitudes alpha (|0⟩) and beta (|1⟩),
            coherence metric, and simulation timestamp.
            
        dt : float
            Time step duration in microseconds.
            Determines how long the noise acts on the state.
            Typical values: 0.01 to 1.0 μs.
            
        params : dict
            Noise-specific parameters controlling the strength and behavior
            of the noise process. The required keys depend on the specific
            noise model:
            
            - T1Relaxation: {'T1': relaxation_time_in_microseconds}
            - T2Dephasing: {'T2': dephasing_time_in_microseconds}
            - DepolarizingNoise: {'depolarizing_rate': probability_per_timestep}
            - ReadoutError: {'readout_error': flip_probability}
            
        Returns
        -------
        QuantumState
            A new quantum state after noise application.
            The returned state should have:
            - Updated alpha and beta amplitudes reflecting the noise effect
            - Updated coherence metric (typically decreased)
            - Same timestamp as input (time evolution handled separately)
            - Proper normalization: |alpha|² + |beta|² = 1
            
        Notes
        -----
        Computational Approximations:
        - This method uses simplified physics models for real-time performance
        - Noise is applied via probabilistic sampling, not exact quantum channels
        - Sequential application of multiple noise sources is an approximation
        - Valid in the weak noise regime where noise channels don't interfere
        
        Physical Validity:
        - The method should preserve quantum mechanical constraints
        - State normalization must be maintained
        - Coherence should decrease or stay constant (never increase)
        - For pure noise models, the transformation should be trace-preserving
        
        Performance Requirements:
        - Must execute in <10ms for single-qubit operations
        - Should use NumPy vectorized operations where possible
        - Avoid expensive operations like matrix exponentiation
        
        Examples
        --------
        Implementing a simple amplitude damping noise model:
        
        >>> def apply(self, state, dt, params):
        ...     T1 = params['T1']
        ...     gamma = 1 - np.exp(-dt / T1)
        ...     
        ...     # Copy state to avoid modifying input
        ...     new_state = state.copy()
        ...     
        ...     # Apply amplitude damping with probability gamma
        ...     if np.random.random() < gamma:
        ...         # Transition |1⟩ → |0⟩
        ...         new_state.alpha += new_state.beta
        ...         new_state.beta = 0
        ...         new_state.normalize()
        ...     
        ...     # Update coherence
        ...     new_state.coherence *= np.exp(-dt / T1)
        ...     
        ...     return new_state
        """
        pass
