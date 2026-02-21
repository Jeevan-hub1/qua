"""
Unit tests for the QuantumState class.

This test module verifies the core functionality of the QuantumState class,
including initialization, normalization, Bloch sphere conversion, measurement,
and state copying operations.
"""

import pytest
import numpy as np
from models.quantum_state import QuantumState


class TestQuantumStateInitialization:
    """Test quantum state initialization and basic properties."""
    
    def test_init_with_real_amplitudes(self):
        """Test initialization with real-valued amplitudes."""
        state = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=0.0)
        
        assert state.alpha == 0.6 + 0.0j
        assert state.beta == 0.8 + 0.0j
        assert state.coherence == 1.0
        assert state.timestamp == 0.0
    
    def test_init_with_complex_amplitudes(self):
        """Test initialization with complex-valued amplitudes."""
        state = QuantumState(
            alpha=0.6 + 0.8j,
            beta=0.3 - 0.4j,
            coherence=0.9,
            timestamp=5.0
        )
        
        assert state.alpha == 0.6 + 0.8j
        assert state.beta == 0.3 - 0.4j
        assert state.coherence == 0.9
        assert state.timestamp == 5.0
    
    def test_init_default_values(self):
        """Test initialization with default coherence and timestamp."""
        state = QuantumState(alpha=1.0, beta=0.0)
        
        assert state.coherence == 1.0
        assert state.timestamp == 0.0


class TestQuantumStateNormalization:
    """Test state vector normalization."""
    
    def test_normalize_unnormalized_state(self):
        """Test normalization of an unnormalized state."""
        state = QuantumState(alpha=3.0, beta=4.0, coherence=1.0)
        state.normalize()
        
        # Check normalization: |α|² + |β|² = 1
        norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
        assert np.isclose(norm_squared, 1.0, atol=1e-10)
        
        # Check that relative amplitudes are preserved
        assert np.isclose(abs(state.alpha) / abs(state.beta), 3.0 / 4.0, atol=1e-10)
    
    def test_normalize_complex_amplitudes(self):
        """Test normalization with complex amplitudes."""
        state = QuantumState(alpha=1+1j, beta=1-1j, coherence=1.0)
        state.normalize()
        
        norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
        assert np.isclose(norm_squared, 1.0, atol=1e-10)
    
    def test_normalize_already_normalized(self):
        """Test that normalizing an already normalized state doesn't change it significantly."""
        state = QuantumState(alpha=0.6, beta=0.8, coherence=1.0)
        state.normalize()
        
        original_alpha = state.alpha
        original_beta = state.beta
        
        state.normalize()  # Normalize again
        
        assert np.isclose(state.alpha, original_alpha, atol=1e-10)
        assert np.isclose(state.beta, original_beta, atol=1e-10)
    
    def test_normalize_zero_state(self):
        """Test normalization of zero state (edge case)."""
        state = QuantumState(alpha=0.0, beta=0.0, coherence=1.0)
        state.normalize()
        
        # Should default to |0⟩ state
        assert state.alpha == 1.0 + 0.0j
        assert state.beta == 0.0 + 0.0j
    
    def test_normalize_near_zero_state(self):
        """Test normalization of near-zero state."""
        state = QuantumState(alpha=1e-12, beta=1e-12, coherence=1.0)
        state.normalize()
        
        # Should default to |0⟩ state
        assert state.alpha == 1.0 + 0.0j
        assert state.beta == 0.0 + 0.0j


class TestBlochSphereConversion:
    """Test conversion to Bloch sphere coordinates."""
    
    def test_ground_state_bloch_vector(self):
        """Test |0⟩ state maps to north pole (0, 0, 1)."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
        x, y, z = state.to_bloch_vector()
        
        assert np.isclose(x, 0.0, atol=1e-10)
        assert np.isclose(y, 0.0, atol=1e-10)
        assert np.isclose(z, 1.0, atol=1e-10)
    
    def test_excited_state_bloch_vector(self):
        """Test |1⟩ state maps to south pole (0, 0, -1)."""
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        x, y, z = state.to_bloch_vector()
        
        assert np.isclose(x, 0.0, atol=1e-10)
        assert np.isclose(y, 0.0, atol=1e-10)
        assert np.isclose(z, -1.0, atol=1e-10)
    
    def test_plus_state_bloch_vector(self):
        """Test |+⟩ state maps to (1, 0, 0)."""
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0
        )
        x, y, z = state.to_bloch_vector()
        
        assert np.isclose(x, 1.0, atol=1e-10)
        assert np.isclose(y, 0.0, atol=1e-10)
        assert np.isclose(z, 0.0, atol=1e-10)
    
    def test_minus_state_bloch_vector(self):
        """Test |−⟩ state maps to (-1, 0, 0)."""
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=-1/np.sqrt(2),
            coherence=1.0
        )
        x, y, z = state.to_bloch_vector()
        
        assert np.isclose(x, -1.0, atol=1e-10)
        assert np.isclose(y, 0.0, atol=1e-10)
        assert np.isclose(z, 0.0, atol=1e-10)
    
    def test_bloch_vector_on_sphere_surface(self):
        """Test that pure states (coherence=1) lie on sphere surface."""
        state = QuantumState(
            alpha=0.6,
            beta=0.8,
            coherence=1.0
        )
        state.normalize()
        x, y, z = state.to_bloch_vector()
        
        # For pure states: x² + y² + z² = 1
        radius_squared = x**2 + y**2 + z**2
        assert np.isclose(radius_squared, 1.0, atol=1e-10)
    
    def test_bloch_vector_inside_sphere(self):
        """Test that mixed states (coherence<1) lie inside sphere."""
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=0.5
        )
        x, y, z = state.to_bloch_vector()
        
        # For mixed states: x² + y² + z² < 1
        radius_squared = x**2 + y**2 + z**2
        assert radius_squared < 1.0
        assert np.isclose(radius_squared, 0.25, atol=1e-10)  # 0.5² = 0.25
    
    def test_bloch_vector_maximally_mixed(self):
        """Test maximally mixed state (coherence=0) at origin."""
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=0.0
        )
        x, y, z = state.to_bloch_vector()
        
        assert np.isclose(x, 0.0, atol=1e-10)
        assert np.isclose(y, 0.0, atol=1e-10)
        assert np.isclose(z, 0.0, atol=1e-10)
    
    def test_bloch_vector_with_phase(self):
        """Test state with complex phase maps correctly."""
        # |ψ⟩ = (|0⟩ + i|1⟩)/√2 should map to (0, 1, 0)
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1j/np.sqrt(2),
            coherence=1.0
        )
        x, y, z = state.to_bloch_vector()
        
        assert np.isclose(x, 0.0, atol=1e-10)
        assert np.isclose(y, 1.0, atol=1e-10)
        assert np.isclose(z, 0.0, atol=1e-10)


class TestMeasurement:
    """Test quantum measurement with and without readout error."""
    
    def test_measure_ground_state(self):
        """Test measurement of |0⟩ always returns 0."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
        
        # Measure multiple times
        outcomes = [state.measure(readout_error=0.0) for _ in range(100)]
        
        # All outcomes should be 0
        assert all(outcome == 0 for outcome in outcomes)
    
    def test_measure_excited_state(self):
        """Test measurement of |1⟩ always returns 1."""
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        
        # Measure multiple times
        outcomes = [state.measure(readout_error=0.0) for _ in range(100)]
        
        # All outcomes should be 1
        assert all(outcome == 1 for outcome in outcomes)
    
    def test_measure_superposition_statistics(self):
        """Test measurement statistics for |+⟩ state."""
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0
        )
        
        # Measure many times to get statistics
        num_measurements = 10000
        outcomes = [state.measure(readout_error=0.0) for _ in range(num_measurements)]
        
        # Count outcomes
        count_zero = sum(1 for x in outcomes if x == 0)
        prob_zero = count_zero / num_measurements
        
        # Should be approximately 0.5 (within 3 standard deviations)
        # Standard deviation for binomial: sqrt(p(1-p)/n) ≈ 0.005
        assert 0.47 < prob_zero < 0.53
    
    def test_measure_with_readout_error(self):
        """Test measurement with readout error flips outcomes."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
        
        # With 100% readout error, |0⟩ should always measure as 1
        outcomes = [state.measure(readout_error=1.0) for _ in range(100)]
        
        # All outcomes should be flipped to 1
        assert all(outcome == 1 for outcome in outcomes)
    
    def test_measure_readout_error_statistics(self):
        """Test readout error probability distribution."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
        readout_error = 0.1  # 10% error rate
        
        # Measure many times
        num_measurements = 10000
        outcomes = [state.measure(readout_error=readout_error) for _ in range(num_measurements)]
        
        # Count flipped outcomes (should be 1 instead of 0)
        count_one = sum(1 for x in outcomes if x == 1)
        flip_rate = count_one / num_measurements
        
        # Should be approximately 0.1 (within 3 standard deviations)
        assert 0.07 < flip_rate < 0.13
    
    def test_measure_does_not_modify_state(self):
        """Test that measurement doesn't modify the state."""
        state = QuantumState(
            alpha=0.6,
            beta=0.8,
            coherence=1.0,
            timestamp=5.0
        )
        
        original_alpha = state.alpha
        original_beta = state.beta
        original_coherence = state.coherence
        original_timestamp = state.timestamp
        
        # Perform measurement
        state.measure(readout_error=0.0)
        
        # State should be unchanged
        assert state.alpha == original_alpha
        assert state.beta == original_beta
        assert state.coherence == original_coherence
        assert state.timestamp == original_timestamp


class TestStateCopy:
    """Test state copying functionality."""
    
    def test_copy_creates_independent_state(self):
        """Test that copy creates an independent state."""
        original = QuantumState(
            alpha=0.6,
            beta=0.8,
            coherence=0.9,
            timestamp=5.0
        )
        
        duplicate = original.copy()
        
        # Modify the duplicate
        duplicate.alpha = 0.0
        duplicate.beta = 1.0
        duplicate.coherence = 0.5
        duplicate.timestamp = 10.0
        
        # Original should be unchanged
        assert original.alpha == 0.6 + 0.0j
        assert original.beta == 0.8 + 0.0j
        assert original.coherence == 0.9
        assert original.timestamp == 5.0
    
    def test_copy_preserves_all_attributes(self):
        """Test that copy preserves all state attributes."""
        original = QuantumState(
            alpha=0.3 + 0.4j,
            beta=0.5 - 0.6j,
            coherence=0.7,
            timestamp=12.5
        )
        
        duplicate = original.copy()
        
        assert duplicate.alpha == original.alpha
        assert duplicate.beta == original.beta
        assert duplicate.coherence == original.coherence
        assert duplicate.timestamp == original.timestamp


class TestStateEquality:
    """Test state equality comparison."""
    
    def test_equal_states(self):
        """Test that identical states are equal."""
        state1 = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=0.0)
        state2 = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=0.0)
        
        assert state1 == state2
    
    def test_unequal_alpha(self):
        """Test that states with different alpha are not equal."""
        state1 = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=0.0)
        state2 = QuantumState(alpha=0.7, beta=0.8, coherence=1.0, timestamp=0.0)
        
        assert state1 != state2
    
    def test_unequal_beta(self):
        """Test that states with different beta are not equal."""
        state1 = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=0.0)
        state2 = QuantumState(alpha=0.6, beta=0.7, coherence=1.0, timestamp=0.0)
        
        assert state1 != state2
    
    def test_unequal_coherence(self):
        """Test that states with different coherence are not equal."""
        state1 = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=0.0)
        state2 = QuantumState(alpha=0.6, beta=0.8, coherence=0.9, timestamp=0.0)
        
        assert state1 != state2
    
    def test_unequal_timestamp(self):
        """Test that states with different timestamp are not equal."""
        state1 = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=0.0)
        state2 = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=5.0)
        
        assert state1 != state2
    
    def test_equality_with_non_state(self):
        """Test that state is not equal to non-QuantumState objects."""
        state = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=0.0)
        
        assert state != "not a state"
        assert state != 42
        assert state != None


class TestStateRepresentation:
    """Test string representation of quantum states."""
    
    def test_repr(self):
        """Test __repr__ method."""
        state = QuantumState(
            alpha=0.6 + 0.8j,
            beta=0.3 - 0.4j,
            coherence=0.9,
            timestamp=5.0
        )
        
        repr_str = repr(state)
        
        # Check that repr contains key information
        assert "QuantumState" in repr_str
        assert "alpha=" in repr_str
        assert "beta=" in repr_str
        assert "coherence=" in repr_str
        assert "timestamp=" in repr_str
