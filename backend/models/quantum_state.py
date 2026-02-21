"""
Quantum State Representation Module

This module provides the core QuantumState class for representing single-qubit
quantum states in the Q-FRAG simulator. The implementation uses a hybrid approach:
state vectors (alpha, beta) for computational efficiency combined with a coherence
metric to track state purity.

Physical Representation:
    |ψ⟩ = α|0⟩ + β|1⟩
    where α, β ∈ ℂ and |α|² + |β|² = 1 (normalization constraint)

Bloch Sphere Mapping:
    x = 2 × Re(α* β)
    y = 2 × Im(α* β)
    z = |α|² - |β|²
    
    Pure states lie on the sphere surface (x² + y² + z² = 1)
    Mixed states lie inside the sphere (x² + y² + z² < 1)
"""

import numpy as np
from typing import Tuple


class QuantumState:
    """
    Represents a single-qubit quantum state with complex amplitudes.
    
    This class maintains the quantum state as a superposition of computational
    basis states |0⟩ and |1⟩, along with a coherence metric that tracks the
    purity of the state. The coherence metric enables visualization of
    decoherence effects as the state moves from the Bloch sphere surface
    toward the center.
    
    Attributes:
        alpha (complex): Amplitude of the |0⟩ component
        beta (complex): Amplitude of the |1⟩ component
        coherence (float): Purity measure in range [0, 1], where 1 indicates
                          a pure quantum state and 0 indicates maximally mixed
        timestamp (float): Simulation time in microseconds
    
    Physical Constraints:
        - Normalization: |α|² + |β|² = 1 (enforced by normalize() method)
        - Coherence bounds: 0 ≤ coherence ≤ 1
        - Timestamp: non-negative, monotonically increasing
    
    Example:
        >>> # Create a |+⟩ state (equal superposition)
        >>> state = QuantumState(
        ...     alpha=1/np.sqrt(2),
        ...     beta=1/np.sqrt(2),
        ...     coherence=1.0,
        ...     timestamp=0.0
        ... )
        >>> state.normalize()
        >>> x, y, z = state.to_bloch_vector()
        >>> print(f"Bloch coordinates: ({x:.3f}, {y:.3f}, {z:.3f})")
        Bloch coordinates: (1.000, 0.000, 0.000)
    """
    
    def __init__(
        self,
        alpha: complex,
        beta: complex,
        coherence: float = 1.0,
        timestamp: float = 0.0
    ):
        """
        Initialize a quantum state with specified amplitudes.
        
        Args:
            alpha: Complex amplitude of the |0⟩ basis state
            beta: Complex amplitude of the |1⟩ basis state
            coherence: Purity measure [0, 1], defaults to 1.0 (pure state)
            timestamp: Simulation time in microseconds, defaults to 0.0
        
        Note:
            The state is NOT automatically normalized upon initialization.
            Call normalize() after construction to enforce the normalization
            constraint |α|² + |β|² = 1.
        """
        self.alpha = complex(alpha)
        self.beta = complex(beta)
        self.coherence = float(coherence)
        self.timestamp = float(timestamp)
    
    def normalize(self) -> None:
        """
        Enforce the quantum normalization constraint |α|² + |β|² = 1.
        
        This method rescales the amplitudes alpha and beta to ensure the
        state vector has unit norm, which is a fundamental requirement of
        quantum mechanics. The normalization preserves the relative phases
        and amplitudes while ensuring probability conservation.
        
        Mathematical Operation:
            norm = √(|α|² + |β|²)
            α' = α / norm
            β' = β / norm
        
        Edge Cases:
            - If both amplitudes are zero (or very close to zero), the state
              is set to |0⟩ by default to avoid division by zero
            - Numerical precision: uses tolerance of 1e-10 for zero detection
        
        Example:
            >>> state = QuantumState(alpha=3+4j, beta=5+12j, coherence=1.0)
            >>> state.normalize()
            >>> norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
            >>> print(f"Norm squared: {norm_squared:.10f}")
            Norm squared: 1.0000000000
        """
        norm = np.sqrt(abs(self.alpha)**2 + abs(self.beta)**2)
        
        # Handle degenerate case: zero or near-zero state vector
        if norm < 1e-10:
            # Default to ground state |0⟩
            self.alpha = 1.0 + 0.0j
            self.beta = 0.0 + 0.0j
        else:
            # Rescale amplitudes to unit norm
            self.alpha = self.alpha / norm
            self.beta = self.beta / norm
    
    def to_bloch_vector(self) -> Tuple[float, float, float]:
        """
        Convert the quantum state to Bloch sphere coordinates.
        
        The Bloch sphere is a geometric representation of single-qubit quantum
        states as points on or within a unit sphere. Pure states lie on the
        surface, while mixed states lie in the interior. The coherence metric
        determines the radial distance from the origin.
        
        Coordinate Formulas:
            x = 2 × Re(α* β) × coherence
            y = 2 × Im(α* β) × coherence
            z = (|α|² - |β|²) × coherence
        
        Returns:
            Tuple[float, float, float]: The (x, y, z) coordinates on the
                Bloch sphere. For pure states (coherence=1), these satisfy
                x² + y² + z² = 1. For mixed states, x² + y² + z² < 1.
        
        Geometric Interpretation:
            - North pole (0, 0, 1): Ground state |0⟩
            - South pole (0, 0, -1): Excited state |1⟩
            - Equator (x, y, 0): Equal superposition states
            - Interior points: Mixed (partially decohered) states
        
        Example:
            >>> # |+⟩ state: equal superposition with zero phase
            >>> state = QuantumState(
            ...     alpha=1/np.sqrt(2),
            ...     beta=1/np.sqrt(2),
            ...     coherence=1.0
            ... )
            >>> x, y, z = state.to_bloch_vector()
            >>> print(f"x={x:.3f}, y={y:.3f}, z={z:.3f}")
            x=1.000, y=0.000, z=0.000
            
            >>> # |0⟩ state: ground state
            >>> state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
            >>> x, y, z = state.to_bloch_vector()
            >>> print(f"x={x:.3f}, y={y:.3f}, z={z:.3f}")
            x=0.000, y=0.000, z=1.000
        """
        # Compute the complex conjugate of alpha
        alpha_conj = np.conj(self.alpha)
        
        # Compute Bloch sphere coordinates
        # x and y come from the off-diagonal density matrix elements
        x = 2.0 * np.real(alpha_conj * self.beta) * self.coherence
        y = 2.0 * np.imag(alpha_conj * self.beta) * self.coherence
        
        # z comes from the population difference
        z = (abs(self.alpha)**2 - abs(self.beta)**2) * self.coherence
        
        return (float(x), float(y), float(z))
    
    def measure(self, readout_error: float = 0.0) -> int:
        """
        Perform a computational basis measurement with optional readout error.
        
        This method simulates a projective measurement in the computational
        basis {|0⟩, |1⟩}. The measurement outcome is probabilistic, determined
        by the Born rule: P(0) = |α|² and P(1) = |β|². Readout error models
        the imperfection of real quantum measurement devices, which can
        incorrectly report the measurement outcome.
        
        Measurement Process:
            1. Compute ideal probabilities: P(0) = |α|², P(1) = |β|²
            2. Sample outcome from probability distribution
            3. With probability readout_error, flip the outcome
        
        Args:
            readout_error: Probability of measurement outcome flip, in range
                          [0, 1]. A value of 0.0 means perfect measurement,
                          while 0.1 means 10% chance of incorrect readout.
        
        Returns:
            int: Measurement outcome, either 0 or 1
        
        Physical Interpretation:
            - Outcome 0: State collapsed to |0⟩ (ground state)
            - Outcome 1: State collapsed to |1⟩ (excited state)
        
        Note:
            This method does NOT modify the quantum state. In a real quantum
            system, measurement causes wavefunction collapse, but for the
            Q-FRAG simulator we keep the state intact to allow continuous
            evolution visualization.
        
        Example:
            >>> # |+⟩ state: 50/50 probability
            >>> state = QuantumState(
            ...     alpha=1/np.sqrt(2),
            ...     beta=1/np.sqrt(2),
            ...     coherence=1.0
            ... )
            >>> # Run many measurements to verify statistics
            >>> outcomes = [state.measure(readout_error=0.0) for _ in range(1000)]
            >>> prob_zero = sum(1 for x in outcomes if x == 0) / 1000
            >>> print(f"P(0) ≈ {prob_zero:.2f}")  # Should be close to 0.50
            P(0) ≈ 0.50
        """
        # Compute measurement probabilities using Born rule
        prob_zero = abs(self.alpha)**2
        prob_one = abs(self.beta)**2
        
        # Sample measurement outcome from probability distribution
        # np.random.choice returns 0 or 1 based on the probabilities
        ideal_outcome = np.random.choice(
            [0, 1],
            p=[prob_zero, prob_one]
        )
        
        # Apply readout error: flip outcome with specified probability
        if np.random.random() < readout_error:
            # Flip: 0 → 1, 1 → 0
            return 1 - ideal_outcome
        else:
            return ideal_outcome
    
    def copy(self) -> 'QuantumState':
        """
        Create a deep copy of the quantum state.
        
        This method creates an independent copy of the state with all
        attributes duplicated. Modifications to the copy will not affect
        the original state, and vice versa. This is essential for noise
        model implementations that need to preserve the original state
        while computing evolved states.
        
        Returns:
            QuantumState: A new QuantumState object with identical attributes
        
        Example:
            >>> original = QuantumState(
            ...     alpha=0.6,
            ...     beta=0.8,
            ...     coherence=1.0,
            ...     timestamp=5.0
            ... )
            >>> duplicate = original.copy()
            >>> duplicate.alpha = 0.0  # Modify the copy
            >>> print(original.alpha)  # Original unchanged
            (0.6+0j)
        """
        return QuantumState(
            alpha=self.alpha,
            beta=self.beta,
            coherence=self.coherence,
            timestamp=self.timestamp
        )
    
    def __repr__(self) -> str:
        """
        Return a string representation of the quantum state.
        
        Returns:
            str: A detailed string showing all state attributes
        """
        return (
            f"QuantumState(alpha={self.alpha}, beta={self.beta}, "
            f"coherence={self.coherence:.4f}, timestamp={self.timestamp:.2f}μs)"
        )
    
    def __eq__(self, other: object) -> bool:
        """
        Check equality between two quantum states.
        
        Two states are considered equal if all their attributes match within
        numerical precision (tolerance of 1e-10 for floating point comparison).
        
        Args:
            other: Another object to compare with
        
        Returns:
            bool: True if states are equal, False otherwise
        """
        if not isinstance(other, QuantumState):
            return False
        
        return (
            np.allclose(self.alpha, other.alpha, atol=1e-10) and
            np.allclose(self.beta, other.beta, atol=1e-10) and
            np.allclose(self.coherence, other.coherence, atol=1e-10) and
            np.allclose(self.timestamp, other.timestamp, atol=1e-10)
        )
