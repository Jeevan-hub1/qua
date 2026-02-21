"""
Time Evolution Engine Module

This module provides the TimeEvolutionEngine class that orchestrates the application
of noise models over discrete time steps. The engine manages the sequential application
of multiple noise sources and ensures physical constraints are maintained throughout
the evolution process.

Physical Background:
-------------------
In real quantum systems, noise processes occur simultaneously and continuously.
However, for computational efficiency, Q-FRAG uses discrete time stepping with
sequential noise application. This is a valid approximation in the weak noise
regime where noise channels do not significantly interfere with each other.

The exact quantum evolution would require solving the Lindblad master equation:
    dρ/dt = -i[H, ρ] + Σᵢ (LᵢρLᵢ† - ½{Lᵢ†Lᵢ, ρ})

where Lᵢ are the Lindblad operators for each noise channel. Q-FRAG approximates
this by applying each noise channel independently in sequence, which is
computationally efficient and qualitatively correct for educational purposes.

Design Rationale:
----------------
The TimeEvolutionEngine serves as the central coordinator for quantum state
evolution. It provides:
- Plugin architecture for registering multiple noise models
- Sequential application of noise transformations
- Enforcement of quantum mechanical constraints (T2 ≤ 2×T1)
- State renormalization after noise application
- Timestamp management for simulation time tracking

This separation of concerns allows noise models to be developed independently
while the engine handles the orchestration logic.
"""

import numpy as np
from typing import List, Dict
from models.quantum_state import QuantumState
from noise.noise_model import NoiseModel


class TimeEvolutionEngine:
    """
    Manages simulation time progression and noise application.
    
    The TimeEvolutionEngine orchestrates the evolution of quantum states under
    the influence of multiple noise sources. It applies noise models sequentially,
    enforces physical constraints, and maintains simulation time.
    
    Architecture:
    ------------
    The engine uses a plugin architecture where noise models can be registered
    dynamically. Each registered noise model is applied in sequence during each
    time step. This modular design enables:
    - Independent development of noise models
    - Easy addition of new noise types
    - Flexible composition of multiple noise sources
    - Clear separation between noise physics and evolution logic
    
    Time Stepping:
    -------------
    The engine uses discrete time steps of duration dt (default 0.1 μs). Each
    call to evolve() advances the simulation by one time step:
    
    1. Apply each registered noise model sequentially
    2. Renormalize the state vector to maintain |α|² + |β|² = 1
    3. Increment the simulation timestamp by dt
    
    The discrete time stepping is an approximation to continuous evolution.
    Accuracy improves with smaller dt, but computational cost increases.
    The default dt = 0.1 μs provides a good balance for typical T1/T2 values
    in the range 1-1000 μs.
    
    Physical Constraints:
    --------------------
    The engine enforces the quantum mechanical constraint T2 ≤ 2×T1. This
    constraint arises from the relationship between different decoherence
    mechanisms:
    
        1/T2 = 1/(2×T1) + 1/T_φ
    
    where T_φ is the pure dephasing time. Since T_φ must be positive, we have
    T2 ≤ 2×T1. If the user provides parameters violating this constraint, the
    engine can either reject the configuration or automatically correct T2.
    
    Attributes:
    ----------
    dt : float
        Time step size in microseconds. Determines the temporal resolution
        of the simulation. Smaller values provide better accuracy but require
        more computation. Typical range: 0.01 to 1.0 μs.
        
    noise_models : List[NoiseModel]
        List of registered noise models that will be applied during evolution.
        Models are applied in the order they were registered. Each model must
        implement the NoiseModel interface with an apply() method.
    
    Methods:
    -------
    register_noise(noise: NoiseModel) -> None
        Add a noise model to the simulation.
        
    evolve(state: QuantumState, noise_params: dict) -> QuantumState
        Evolve state forward by one time step with all registered noise.
    
    Example Usage:
    -------------
    >>> from app.time_evolution_engine import TimeEvolutionEngine
    >>> from models.quantum_state import QuantumState
    >>> from noise.t1_relaxation import T1Relaxation
    >>> from noise.t2_dephasing import T2Dephasing
    >>> 
    >>> # Create evolution engine with 0.1 μs time steps
    >>> engine = TimeEvolutionEngine(dt=0.1)
    >>> 
    >>> # Register noise models
    >>> engine.register_noise(T1Relaxation())
    >>> engine.register_noise(T2Dephasing())
    >>> 
    >>> # Create initial state |+⟩
    >>> state = QuantumState(
    ...     alpha=1/np.sqrt(2),
    ...     beta=1/np.sqrt(2),
    ...     coherence=1.0,
    ...     timestamp=0.0
    ... )
    >>> state.normalize()
    >>> 
    >>> # Define noise parameters
    >>> params = {
    ...     'T1': 50.0,  # 50 μs
    ...     'T2': 30.0   # 30 μs (satisfies T2 ≤ 2×T1)
    ... }
    >>> 
    >>> # Evolve for 100 time steps (10 μs total)
    >>> for _ in range(100):
    ...     state = engine.evolve(state, params)
    >>> 
    >>> print(f"Final coherence: {state.coherence:.4f}")
    >>> print(f"Final timestamp: {state.timestamp:.2f} μs")
    
    See Also:
    --------
    - NoiseModel: Abstract base class for all noise models
    - T1Relaxation: Energy decay noise model
    - T2Dephasing: Phase coherence loss noise model
    - DepolarizingNoise: Random Pauli error noise model
    
    References:
    ----------
    - Nielsen & Chuang, "Quantum Computation and Quantum Information", Chapter 8
    - Preskill, "Quantum Information and Computation", Lecture Notes Chapter 3
    - Breuer & Petruccione, "The Theory of Open Quantum Systems"
    """
    
    def __init__(self, dt: float = 0.1):
        """
        Initialize the time evolution engine.
        
        Creates a new TimeEvolutionEngine with the specified time step size.
        The engine starts with no registered noise models; use register_noise()
        to add noise sources.
        
        Parameters:
        ----------
        dt : float, optional
            Time step size in microseconds. Default is 0.1 μs.
            
            Smaller values provide better accuracy but require more computation:
            - dt = 0.01 μs: High accuracy, 10× more computation
            - dt = 0.1 μs: Good balance (default)
            - dt = 1.0 μs: Fast computation, lower accuracy
            
            The time step should be much smaller than the shortest decoherence
            time in the system. A good rule of thumb is dt < min(T1, T2) / 10.
        
        Raises:
        ------
        ValueError
            If dt is not positive.
        
        Example:
        -------
        >>> # Create engine with default time step
        >>> engine = TimeEvolutionEngine()
        >>> print(f"Time step: {engine.dt} μs")
        Time step: 0.1 μs
        
        >>> # Create engine with custom time step
        >>> fast_engine = TimeEvolutionEngine(dt=1.0)
        >>> print(f"Time step: {fast_engine.dt} μs")
        Time step: 1.0 μs
        """
        if dt <= 0:
            raise ValueError(
                f"Time step dt must be positive, got dt={dt}. "
                f"Typical values are in the range 0.01 to 1.0 microseconds."
            )
        
        self.dt = float(dt)
        self.noise_models: List[NoiseModel] = []
    
    def register_noise(self, noise: NoiseModel) -> None:
        """
        Add a noise model to the simulation.
        
        Registers a noise model that will be applied during each time step.
        Multiple noise models can be registered and will be applied in the
        order they were registered.
        
        The order of noise application can affect the results, especially for
        strong noise. In the weak noise regime (typical for Q-FRAG), the order
        has minimal impact. The recommended order is:
        1. T1 Relaxation (energy decay)
        2. T2 Dephasing (phase coherence loss)
        3. Depolarizing Noise (random errors)
        
        Parameters:
        ----------
        noise : NoiseModel
            A noise model instance implementing the NoiseModel interface.
            Must have an apply(state, dt, params) method that returns a
            modified QuantumState.
        
        Raises:
        ------
        TypeError
            If noise is not an instance of NoiseModel.
        
        Example:
        -------
        >>> from noise.t1_relaxation import T1Relaxation
        >>> from noise.t2_dephasing import T2Dephasing
        >>> 
        >>> engine = TimeEvolutionEngine()
        >>> 
        >>> # Register multiple noise models
        >>> engine.register_noise(T1Relaxation())
        >>> engine.register_noise(T2Dephasing())
        >>> 
        >>> print(f"Registered {len(engine.noise_models)} noise models")
        Registered 2 noise models
        """
        if not isinstance(noise, NoiseModel):
            raise TypeError(
                f"Expected NoiseModel instance, got {type(noise).__name__}. "
                f"All noise models must inherit from the NoiseModel base class."
            )
        
        self.noise_models.append(noise)
    
    def evolve(self, state: QuantumState, noise_params: Dict) -> QuantumState:
        """
        Evolve state forward by one time step.
        
        Applies all registered noise models sequentially to evolve the quantum
        state forward by one time step dt. The method also enforces physical
        constraints, renormalizes the state, and increments the timestamp.
        
        Evolution Algorithm:
        -------------------
        1. Validate T2 ≤ 2×T1 constraint (if both parameters present)
        2. Create a copy of the input state
        3. Apply each registered noise model in sequence
        4. Renormalize the state vector to ensure |α|² + |β|² = 1
        5. Increment timestamp by dt
        6. Return the evolved state
        
        The sequential application of noise models is an approximation to the
        true quantum evolution, which would require solving the Lindblad master
        equation with all noise channels simultaneously. This approximation is
        valid in the weak noise regime where:
        - dt << T1, T2 (time step much smaller than decoherence times)
        - Noise rates << 1 per time step
        - Noise channels are approximately independent
        
        T2 ≤ 2×T1 Constraint:
        --------------------
        The quantum mechanical relationship between T1 and T2 is:
            1/T2 = 1/(2×T1) + 1/T_φ
        
        where T_φ is the pure dephasing time. Since T_φ must be positive (or
        infinite), we have T2 ≤ 2×T1. If the provided parameters violate this
        constraint, the method automatically corrects T2 to equal 2×T1 and
        logs a warning.
        
        Parameters:
        ----------
        state : QuantumState
            The current quantum state before evolution.
            Contains complex amplitudes alpha (|0⟩) and beta (|1⟩),
            coherence metric, and simulation timestamp.
            
        noise_params : dict
            Dictionary of all noise parameters needed by the registered noise
            models. Common parameters include:
            
            - 'T1' (float): T1 relaxation time in microseconds
            - 'T2' (float): T2 dephasing time in microseconds
            - 'depolarizing_rate' (float): Depolarizing error probability per step
            - 'readout_error' (float): Measurement error probability
            
            Each registered noise model will extract the parameters it needs
            from this dictionary. Missing parameters will cause the noise model
            to raise a KeyError.
        
        Returns:
        -------
        QuantumState
            A new quantum state after evolution by one time step dt.
            The returned state has:
            - Updated amplitudes reflecting all noise effects
            - Updated coherence metric
            - Timestamp incremented by dt
            - Proper normalization: |alpha|² + |beta|² = 1
        
        Raises:
        ------
        ValueError
            If T2 > 2×T1 and automatic correction is not possible.
        KeyError
            If a registered noise model requires a parameter that is not
            present in noise_params.
        
        Notes:
        -----
        Physical Validity:
        - State normalization is enforced after all noise applications
        - Coherence is bounded to [0, 1] range
        - Timestamp increases monotonically
        - T2 ≤ 2×T1 constraint is enforced
        
        Computational Approximations:
        - Sequential noise application (not simultaneous)
        - Discrete time stepping (not continuous evolution)
        - Probabilistic sampling (not exact quantum channels)
        - Valid in weak noise regime
        
        Performance:
        - Executes in O(n) time where n is the number of registered noise models
        - Typical execution time: <10 ms for 3-4 noise models
        - Suitable for real-time interactive simulation
        
        Example:
        -------
        >>> # Set up engine with noise models
        >>> engine = TimeEvolutionEngine(dt=0.1)
        >>> engine.register_noise(T1Relaxation())
        >>> engine.register_noise(T2Dephasing())
        >>> 
        >>> # Create initial state
        >>> state = QuantumState(
        ...     alpha=1/np.sqrt(2),
        ...     beta=1/np.sqrt(2),
        ...     coherence=1.0,
        ...     timestamp=0.0
        ... )
        >>> state.normalize()
        >>> 
        >>> # Define noise parameters
        >>> params = {'T1': 50.0, 'T2': 30.0}
        >>> 
        >>> # Evolve one time step
        >>> new_state = engine.evolve(state, params)
        >>> 
        >>> print(f"Time: {state.timestamp} → {new_state.timestamp} μs")
        >>> print(f"Coherence: {state.coherence:.4f} → {new_state.coherence:.4f}")
        Time: 0.0 → 0.1 μs
        Coherence: 1.0000 → 0.9990
        """
        # Validate T2 ≤ 2×T1 constraint if both parameters are present
        if 'T1' in noise_params and 'T2' in noise_params:
            T1 = noise_params['T1']
            T2 = noise_params['T2']
            
            # Check if constraint is violated
            if T2 > 2.0 * T1:
                # Automatically correct T2 to satisfy the constraint
                corrected_T2 = 2.0 * T1
                
                # Log warning (in production, use proper logging)
                import warnings
                warnings.warn(
                    f"T2 ({T2:.2f} μs) exceeds 2×T1 ({2*T1:.2f} μs). "
                    f"Automatically correcting T2 to {corrected_T2:.2f} μs. "
                    f"This constraint arises from quantum mechanics: 1/T2 = 1/(2×T1) + 1/T_φ, "
                    f"where T_φ (pure dephasing time) must be positive.",
                    UserWarning
                )
                
                # Create a modified params dictionary with corrected T2
                noise_params = noise_params.copy()
                noise_params['T2'] = corrected_T2
        
        # Create a copy of the state to avoid modifying the input
        new_state = state.copy()
        
        # Apply each registered noise model in sequence
        for noise_model in self.noise_models:
            new_state = noise_model.apply(new_state, self.dt, noise_params)
        
        # Renormalize the state vector to maintain quantum normalization
        # This is necessary because sequential noise application can introduce
        # small numerical errors that accumulate over many time steps
        new_state.normalize()
        
        # Ensure coherence stays in valid range [0, 1]
        # This handles potential numerical precision issues
        new_state.coherence = np.clip(new_state.coherence, 0.0, 1.0)
        
        # Increment the simulation timestamp by one time step
        new_state.timestamp += self.dt
        
        # Return the evolved state
        return new_state
    
    def __repr__(self) -> str:
        """
        Return a string representation of the time evolution engine.
        
        Returns:
        -------
        str
            A string showing the time step and number of registered noise models.
        """
        return (
            f"TimeEvolutionEngine(dt={self.dt} μs, "
            f"noise_models={len(self.noise_models)})"
        )
