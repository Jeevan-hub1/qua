"""
Optimized State Evolution Module

This module provides optimized versions of state evolution operations using
vectorized NumPy operations and pre-computed values to minimize computation time.

Optimizations include:
- Pre-computing exponential decay factors
- Vectorized Bloch coordinate calculations
- In-place array operations where possible
- Reduced function call overhead
"""

import numpy as np
from typing import Dict, List, Tuple
from models.quantum_state import QuantumState


class OptimizedEvolutionCache:
    """
    Cache for pre-computed evolution parameters.
    
    This class caches frequently used exponential decay factors and other
    computed values to avoid redundant calculations during state evolution.
    """
    
    def __init__(self):
        """Initialize the optimization cache."""
        self._exp_cache: Dict[Tuple[float, float], float] = {}
        self._max_cache_size = 1000
    
    def get_exp_factor(self, dt: float, time_constant: float) -> float:
        """
        Get cached exponential decay factor or compute and cache it.
        
        Args:
            dt: Time step
            time_constant: Decay time constant (T1 or T2)
        
        Returns:
            exp(-dt / time_constant)
        """
        # Round to reduce cache size
        key = (round(dt, 6), round(time_constant, 2))
        
        if key not in self._exp_cache:
            if len(self._exp_cache) >= self._max_cache_size:
                # Simple eviction: clear half the cache
                keys_to_remove = list(self._exp_cache.keys())[:self._max_cache_size // 2]
                for k in keys_to_remove:
                    del self._exp_cache[k]
            
            self._exp_cache[key] = np.exp(-dt / time_constant)
        
        return self._exp_cache[key]
    
    def clear(self):
        """Clear the cache."""
        self._exp_cache.clear()


# Global optimization cache
_opt_cache = OptimizedEvolutionCache()


def optimized_t1_apply(
    state: QuantumState,
    dt: float,
    T1: float
) -> QuantumState:
    """
    Optimized T1 relaxation application.
    
    Args:
        state: Current quantum state
        dt: Time step
        T1: T1 relaxation time
    
    Returns:
        New state after T1 relaxation
    """
    if dt == 0 or T1 <= 0:
        return state.copy()
    
    new_state = state.copy()
    
    # Use cached exponential factor
    decay_prob = 1.0 - _opt_cache.get_exp_factor(dt, T1)
    
    # Stochastic transition
    if np.random.random() < decay_prob:
        # In-place update
        new_state.alpha += new_state.beta
        new_state.beta = 0.0 + 0.0j
        new_state.normalize()
    
    # Clamp coherence
    if new_state.coherence < 0.0:
        new_state.coherence = 0.0
    elif new_state.coherence > 1.0:
        new_state.coherence = 1.0
    
    return new_state


def optimized_t2_apply(
    state: QuantumState,
    dt: float,
    T2: float
) -> QuantumState:
    """
    Optimized T2 dephasing application.
    
    Args:
        state: Current quantum state
        dt: Time step
        T2: T2 dephasing time
    
    Returns:
        New state after T2 dephasing
    """
    if dt == 0 or T2 <= 0:
        return state.copy()
    
    new_state = state.copy()
    
    # Generate phase perturbation
    sigma = np.sqrt(dt / T2)
    phase = np.random.normal(0, sigma)
    
    # Apply phase in-place
    new_state.beta *= np.exp(1j * phase)
    
    # Update coherence using cached exponential
    coherence_factor = _opt_cache.get_exp_factor(dt, T2)
    new_state.coherence *= coherence_factor
    
    # Clamp coherence
    if new_state.coherence < 0.0:
        new_state.coherence = 0.0
    elif new_state.coherence > 1.0:
        new_state.coherence = 1.0
    
    return new_state


def optimized_depolarizing_apply(
    state: QuantumState,
    depolarizing_rate: float
) -> QuantumState:
    """
    Optimized depolarizing noise application.
    
    Args:
        state: Current quantum state
        depolarizing_rate: Error probability per time step
    
    Returns:
        New state after depolarizing noise
    """
    if depolarizing_rate == 0:
        return state.copy()
    
    new_state = state.copy()
    
    # Check if error occurs
    if np.random.random() < depolarizing_rate:
        # Random Pauli selection (0=X, 1=Y, 2=Z)
        pauli = np.random.randint(0, 3)
        
        if pauli == 0:  # Pauli X
            new_state.alpha, new_state.beta = new_state.beta, new_state.alpha
        elif pauli == 1:  # Pauli Y
            new_state.alpha, new_state.beta = 1j * new_state.beta, -1j * new_state.alpha
        else:  # Pauli Z
            new_state.beta = -new_state.beta
        
        # Update coherence
        new_state.coherence *= (1.0 - depolarizing_rate)
        
        # Clamp coherence
        if new_state.coherence < 0.0:
            new_state.coherence = 0.0
        elif new_state.coherence > 1.0:
            new_state.coherence = 1.0
    
    return new_state


def batch_bloch_coordinates(states: List[QuantumState]) -> np.ndarray:
    """
    Compute Bloch coordinates for multiple states in a vectorized manner.
    
    Args:
        states: List of quantum states
    
    Returns:
        NumPy array of shape (N, 3) with Bloch coordinates
    """
    n = len(states)
    coords = np.zeros((n, 3), dtype=np.float64)
    
    for i, state in enumerate(states):
        alpha_conj = np.conj(state.alpha)
        coherence = state.coherence
        
        coords[i, 0] = 2.0 * np.real(alpha_conj * state.beta) * coherence
        coords[i, 1] = 2.0 * np.imag(alpha_conj * state.beta) * coherence
        coords[i, 2] = (abs(state.alpha)**2 - abs(state.beta)**2) * coherence
    
    return coords


def clear_optimization_cache():
    """Clear the global optimization cache."""
    _opt_cache.clear()
