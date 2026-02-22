"""
State Caching Module

This module provides caching functionality for common quantum states to improve
response times for frequently requested state initializations.

The cache stores pre-computed states for common configurations:
- Computational basis states: |0⟩, |1⟩
- Superposition states: |+⟩, |−⟩, |i+⟩, |i−⟩
- Custom states with common angles

This optimization is particularly useful for the /api/state/initialize endpoint
and can reduce response time by avoiding redundant state vector computations.
"""

from typing import Dict, Tuple, Optional
import numpy as np
from models.quantum_state import QuantumState


class StateCache:
    """
    Cache for commonly used quantum states.
    
    This class maintains a dictionary of pre-computed quantum states indexed
    by their initialization parameters. The cache is populated on first access
    and persists for the lifetime of the application.
    
    Attributes:
        _cache: Dictionary mapping state keys to QuantumState objects
        _max_size: Maximum number of cached states (default: 100)
        _hits: Number of cache hits (for monitoring)
        _misses: Number of cache misses (for monitoring)
    """
    
    def __init__(self, max_size: int = 100):
        """
        Initialize the state cache.
        
        Args:
            max_size: Maximum number of states to cache
        """
        self._cache: Dict[str, QuantumState] = {}
        self._max_size = max_size
        self._hits = 0
        self._misses = 0
        
        # Pre-populate cache with common states
        self._populate_common_states()
    
    def _populate_common_states(self) -> None:
        """Pre-populate the cache with common quantum states."""
        
        # Computational basis states
        self._cache['|0>'] = QuantumState(
            alpha=1.0 + 0.0j,
            beta=0.0 + 0.0j,
            coherence=1.0,
            timestamp=0.0
        )
        
        self._cache['|1>'] = QuantumState(
            alpha=0.0 + 0.0j,
            beta=1.0 + 0.0j,
            coherence=1.0,
            timestamp=0.0
        )
        
        # Superposition states
        # |+⟩ = (|0⟩ + |1⟩) / √2
        self._cache['|+>'] = QuantumState(
            alpha=1.0/np.sqrt(2) + 0.0j,
            beta=1.0/np.sqrt(2) + 0.0j,
            coherence=1.0,
            timestamp=0.0
        )
        
        # |−⟩ = (|0⟩ - |1⟩) / √2
        self._cache['|->'] = QuantumState(
            alpha=1.0/np.sqrt(2) + 0.0j,
            beta=-1.0/np.sqrt(2) + 0.0j,
            coherence=1.0,
            timestamp=0.0
        )
        
        # |i+⟩ = (|0⟩ + i|1⟩) / √2
        self._cache['|i+>'] = QuantumState(
            alpha=1.0/np.sqrt(2) + 0.0j,
            beta=0.0 + 1.0j/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        
        # |i−⟩ = (|0⟩ - i|1⟩) / √2
        self._cache['|i->'] = QuantumState(
            alpha=1.0/np.sqrt(2) + 0.0j,
            beta=0.0 - 1.0j/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
    
    def _make_key(
        self,
        state_type: str,
        theta: Optional[float] = None,
        phi: Optional[float] = None,
        coherence: float = 1.0,
        timestamp: float = 0.0
    ) -> str:
        """
        Create a cache key from state parameters.
        
        Args:
            state_type: Type of state ('|0>', '|1>', '|+>', '|->', 'custom')
            theta: Polar angle for custom states
            phi: Azimuthal angle for custom states
            coherence: Initial coherence value
            timestamp: Initial timestamp
        
        Returns:
            String key for cache lookup
        """
        if state_type != 'custom':
            # For predefined states, use simple key
            return f"{state_type}_{coherence:.6f}_{timestamp:.6f}"
        else:
            # For custom states, include angles (rounded to reduce cache size)
            theta_rounded = round(theta, 4) if theta is not None else 0.0
            phi_rounded = round(phi, 4) if phi is not None else 0.0
            return f"custom_{theta_rounded}_{phi_rounded}_{coherence:.6f}_{timestamp:.6f}"
    
    def get(
        self,
        state_type: str,
        theta: Optional[float] = None,
        phi: Optional[float] = None,
        coherence: float = 1.0,
        timestamp: float = 0.0
    ) -> Optional[QuantumState]:
        """
        Retrieve a state from the cache.
        
        Args:
            state_type: Type of state to retrieve
            theta: Polar angle for custom states
            phi: Azimuthal angle for custom states
            coherence: Initial coherence value
            timestamp: Initial timestamp
        
        Returns:
            Cached QuantumState if found, None otherwise
        """
        key = self._make_key(state_type, theta, phi, coherence, timestamp)
        
        if key in self._cache:
            self._hits += 1
            # Return a copy to avoid modifying cached state
            return self._cache[key].copy()
        else:
            self._misses += 1
            return None
    
    def put(
        self,
        state: QuantumState,
        state_type: str,
        theta: Optional[float] = None,
        phi: Optional[float] = None
    ) -> None:
        """
        Store a state in the cache.
        
        Args:
            state: QuantumState to cache
            state_type: Type of state
            theta: Polar angle for custom states
            phi: Azimuthal angle for custom states
        """
        # Check cache size limit
        if len(self._cache) >= self._max_size:
            # Simple eviction: remove oldest entry (first in dict)
            # In Python 3.7+, dicts maintain insertion order
            first_key = next(iter(self._cache))
            del self._cache[first_key]
        
        key = self._make_key(state_type, theta, phi, state.coherence, state.timestamp)
        # Store a copy to avoid external modifications
        self._cache[key] = state.copy()
    
    def get_stats(self) -> Dict[str, int]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache hits, misses, and size
        """
        return {
            'hits': self._hits,
            'misses': self._misses,
            'size': len(self._cache),
            'max_size': self._max_size,
            'hit_rate': self._hits / (self._hits + self._misses) if (self._hits + self._misses) > 0 else 0.0
        }
    
    def clear(self) -> None:
        """Clear the cache and reset statistics."""
        self._cache.clear()
        self._hits = 0
        self._misses = 0
        # Re-populate common states
        self._populate_common_states()


# Global cache instance
_state_cache = StateCache(max_size=100)


def get_cached_state(
    state_type: str,
    theta: Optional[float] = None,
    phi: Optional[float] = None,
    coherence: float = 1.0,
    timestamp: float = 0.0
) -> Optional[QuantumState]:
    """
    Get a state from the global cache.
    
    Args:
        state_type: Type of state to retrieve
        theta: Polar angle for custom states
        phi: Azimuthal angle for custom states
        coherence: Initial coherence value
        timestamp: Initial timestamp
    
    Returns:
        Cached QuantumState if found, None otherwise
    """
    return _state_cache.get(state_type, theta, phi, coherence, timestamp)


def cache_state(
    state: QuantumState,
    state_type: str,
    theta: Optional[float] = None,
    phi: Optional[float] = None
) -> None:
    """
    Store a state in the global cache.
    
    Args:
        state: QuantumState to cache
        state_type: Type of state
        theta: Polar angle for custom states
        phi: Azimuthal angle for custom states
    """
    _state_cache.put(state, state_type, theta, phi)


def get_cache_stats() -> Dict[str, int]:
    """
    Get statistics from the global cache.
    
    Returns:
        Dictionary with cache hits, misses, and size
    """
    return _state_cache.get_stats()


def clear_cache() -> None:
    """Clear the global cache."""
    _state_cache.clear()
