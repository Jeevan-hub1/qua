"""
Unit tests for the T1Relaxation noise model.

This test module verifies the T1 (energy relaxation) noise model implementation,
including basic functionality, edge cases, and physical correctness.
"""

import pytest
import numpy as np
from models.quantum_state import QuantumState
from noise.t1_relaxation import T1Relaxation


class TestT1RelaxationBasics:
    """Test basic T1 relaxation functionality."""
    
    def test_apply_requires_t1_parameter(self):
        """Test that apply() raises KeyError if T1 parameter is missing."""
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        t1_model = T1Relaxation()
        
        with pytest.raises(KeyError, match="T1 parameter is required"):
            t1_model.apply(state, dt=0.1, params={})
    
    def test_apply_rejects_negative_t1(self):
        """Test that apply() raises ValueError for negative T1."""
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        t1_model = T1Relaxation()
        
        with pytest.raises(ValueError, match="T1 must be positive"):
            t1_model.apply(state, dt=0.1, params={'T1': -10.0})
    
    def test_apply_rejects_zero_t1(self):
        """Test that apply() raises ValueError for T1=0."""
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        t1_model = T1Relaxation()
        
        with pytest.raises(ValueError, match="T1 must be positive"):
            t1_model.apply(state, dt=0.1, params={'T1': 0.0})
    
    def test_apply_rejects_negative_dt(self):
        """Test that apply() raises ValueError for negative dt."""
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        t1_model = T1Relaxation()
        
        with pytest.raises(ValueError, match="Time step dt must be non-negative"):
            t1_model.apply(state, dt=-0.1, params={'T1': 50.0})
    
    def test_apply_with_zero_dt_returns_unchanged_state(self):
        """Test that dt=0 returns the state unchanged."""
        state = QuantumState(alpha=0.6, beta=0.8, coherence=1.0)
        state.normalize()
        t1_model = T1Relaxation()
        
        new_state = t1_model.apply(state, dt=0.0, params={'T1': 50.0})
        
        # State should be unchanged
        assert np.isclose(new_state.alpha, state.alpha)
        assert np.isclose(new_state.beta, state.beta)
        assert np.isclose(new_state.coherence, state.coherence)
    
    def test_apply_does_not_modify_input_state(self):
        """Test that apply() doesn't modify the input state."""
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0, timestamp=5.0)
        state.normalize()
        t1_model = T1Relaxation()
        
        original_alpha = state.alpha
        original_beta = state.beta
        original_coherence = state.coherence
        original_timestamp = state.timestamp
        
        # Apply T1 relaxation
        new_state = t1_model.apply(state, dt=0.1, params={'T1': 50.0})
        
        # Original state should be unchanged
        assert state.alpha == original_alpha
        assert state.beta == original_beta
        assert state.coherence == original_coherence
        assert state.timestamp == original_timestamp
        
        # New state should be different (or at least a different object)
        assert new_state is not state


class TestT1RelaxationPhysics:
    """Test physical correctness of T1 relaxation."""
    
    def test_ground_state_unchanged(self):
        """Test that |0⟩ state is unaffected by T1 relaxation."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
        t1_model = T1Relaxation()
        
        # Apply T1 relaxation multiple times
        for _ in range(10):
            state = t1_model.apply(state, dt=0.1, params={'T1': 50.0})
        
        # Ground state should remain unchanged (no excited population to decay)
        assert np.isclose(abs(state.alpha)**2, 1.0, atol=1e-10)
        assert np.isclose(abs(state.beta)**2, 0.0, atol=1e-10)
    
    def test_excited_state_decays(self):
        """Test that |1⟩ state decays toward |0⟩."""
        # Set random seed for reproducibility
        np.random.seed(42)
        
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        state.normalize()
        t1_model = T1Relaxation()
        
        initial_excited_pop = abs(state.beta)**2
        
        # Apply T1 relaxation many times to see statistical decay
        # Use shorter T1 to ensure decay happens
        for _ in range(100):
            state = t1_model.apply(state, dt=1.0, params={'T1': 10.0})
        
        final_excited_pop = abs(state.beta)**2
        
        # Excited state population should decrease significantly
        # With dt=1.0, T1=10.0, after 100 steps (100 μs total), 
        # we expect exp(-100/10) ≈ 0.000045 survival probability
        assert final_excited_pop < 0.5 * initial_excited_pop
    
    def test_normalization_preserved(self):
        """Test that state normalization is preserved after T1 relaxation."""
        np.random.seed(42)
        
        state = QuantumState(alpha=0.6, beta=0.8, coherence=1.0)
        state.normalize()
        t1_model = T1Relaxation()
        
        # Apply T1 relaxation multiple times
        for _ in range(50):
            state = t1_model.apply(state, dt=0.1, params={'T1': 50.0})
            
            # Check normalization after each step
            norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
            assert np.isclose(norm_squared, 1.0, atol=1e-10)
    
    def test_coherence_decreases(self):
        """Test that coherence decreases over time."""
        np.random.seed(42)
        
        state = QuantumState(alpha=0.6, beta=0.8, coherence=1.0)
        state.normalize()
        t1_model = T1Relaxation()
        
        initial_coherence = state.coherence
        
        # Apply T1 relaxation multiple times
        for _ in range(50):
            state = t1_model.apply(state, dt=0.1, params={'T1': 50.0})
        
        # Coherence should decrease
        assert state.coherence < initial_coherence
        
        # Coherence should stay in valid range [0, 1]
        assert 0.0 <= state.coherence <= 1.0
    
    def test_coherence_never_increases(self):
        """Test that coherence never increases (monotonic decay)."""
        np.random.seed(42)
        
        state = QuantumState(alpha=0.6, beta=0.8, coherence=1.0)
        state.normalize()
        t1_model = T1Relaxation()
        
        previous_coherence = state.coherence
        
        # Apply T1 relaxation multiple times and check monotonicity
        for _ in range(50):
            state = t1_model.apply(state, dt=0.1, params={'T1': 50.0})
            
            # Coherence should never increase
            assert state.coherence <= previous_coherence + 1e-10  # Small tolerance for numerical error
            previous_coherence = state.coherence


class TestT1RelaxationEdgeCases:
    """Test edge cases and extreme parameter values."""
    
    def test_very_large_t1_minimal_decay(self):
        """Test that very large T1 results in minimal decay."""
        np.random.seed(42)
        
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        state.normalize()
        t1_model = T1Relaxation()
        
        initial_excited_pop = abs(state.beta)**2
        
        # Apply with very large T1 (slow decay)
        for _ in range(10):
            state = t1_model.apply(state, dt=0.1, params={'T1': 10000.0})
        
        final_excited_pop = abs(state.beta)**2
        
        # Should have minimal decay
        assert final_excited_pop > 0.99 * initial_excited_pop
    
    def test_very_small_t1_rapid_decay(self):
        """Test that very small T1 results in rapid decay."""
        np.random.seed(42)
        
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        state.normalize()
        t1_model = T1Relaxation()
        
        # Apply with very small T1 (fast decay)
        for _ in range(10):
            state = t1_model.apply(state, dt=0.1, params={'T1': 0.1})
        
        final_excited_pop = abs(state.beta)**2
        
        # Should have significant decay
        assert final_excited_pop < 0.5
    
    def test_superposition_state(self):
        """Test T1 relaxation on superposition state |+⟩."""
        np.random.seed(42)
        
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0
        )
        t1_model = T1Relaxation()
        
        # Apply T1 relaxation
        for _ in range(50):
            state = t1_model.apply(state, dt=0.1, params={'T1': 50.0})
        
        # State should remain normalized
        norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
        assert np.isclose(norm_squared, 1.0, atol=1e-10)
        
        # Ground state population should increase (or stay same)
        # Excited state population should decrease (or stay same)
        assert abs(state.alpha)**2 >= 0.5 - 1e-10
        assert abs(state.beta)**2 <= 0.5 + 1e-10


class TestT1RelaxationStatistics:
    """Test statistical properties of T1 relaxation."""
    
    def test_decay_probability_calculation(self):
        """Test that decay probability follows exponential formula."""
        # For small dt/T1, decay probability ≈ dt/T1
        T1 = 50.0
        dt = 0.1
        
        expected_prob = 1.0 - np.exp(-dt / T1)
        
        # This is approximately dt/T1 for small dt/T1
        assert np.isclose(expected_prob, dt / T1, rtol=0.01)
    
    def test_multiple_applications_statistical_decay(self):
        """Test that multiple applications show statistical exponential decay."""
        np.random.seed(42)
        
        # Start with many excited states
        num_trials = 1000
        T1 = 50.0
        dt = 0.1
        num_steps = 100
        
        t1_model = T1Relaxation()
        
        # Count how many states remain excited after evolution
        excited_count = 0
        for _ in range(num_trials):
            state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
            state.normalize()
            
            for _ in range(num_steps):
                state = t1_model.apply(state, dt=dt, params={'T1': T1})
            
            # Check if still significantly excited
            if abs(state.beta)**2 > 0.5:
                excited_count += 1
        
        # Expected survival probability: exp(-num_steps * dt / T1)
        total_time = num_steps * dt
        expected_survival = np.exp(-total_time / T1)
        observed_survival = excited_count / num_trials
        
        # Should be within reasonable statistical bounds
        # (This is a rough check, not a rigorous statistical test)
        assert 0.5 * expected_survival < observed_survival < 2.0 * expected_survival
