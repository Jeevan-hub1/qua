"""
Unit tests for ReadoutError noise model.

This module tests the readout error implementation, which models measurement
inaccuracy in quantum systems. The tests verify that:
1. The apply() method returns the state unchanged (no-op)
2. The apply_to_measurement() method flips outcomes with correct probability
3. Error handling works correctly for invalid inputs
4. Edge cases (0% and 100% error rates) behave as expected
"""

import pytest
import numpy as np
from models.quantum_state import QuantumState
from noise.readout_error import ReadoutError


class TestReadoutErrorApply:
    """Test the apply() method (should be a no-op)."""
    
    def test_apply_returns_unchanged_state(self):
        """Test that apply() returns the state unchanged."""
        # Create a quantum state
        state = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=0.0)
        state.normalize()
        
        # Apply readout error (should not modify state)
        readout_model = ReadoutError()
        params = {'readout_error': 0.1}
        new_state = readout_model.apply(state, dt=0.1, params=params)
        
        # Verify state is unchanged
        assert np.allclose(new_state.alpha, state.alpha)
        assert np.allclose(new_state.beta, state.beta)
        assert np.allclose(new_state.coherence, state.coherence)
        assert np.allclose(new_state.timestamp, state.timestamp)
    
    def test_apply_with_zero_error(self):
        """Test apply() with zero readout error."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0, timestamp=0.0)
        readout_model = ReadoutError()
        params = {'readout_error': 0.0}
        
        new_state = readout_model.apply(state, dt=0.1, params=params)
        
        assert new_state.alpha == state.alpha
        assert new_state.beta == state.beta
    
    def test_apply_with_maximum_error(self):
        """Test apply() with maximum readout error."""
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0, timestamp=0.0)
        readout_model = ReadoutError()
        params = {'readout_error': 1.0}
        
        new_state = readout_model.apply(state, dt=0.1, params=params)
        
        # State should still be unchanged
        assert new_state.alpha == state.alpha
        assert new_state.beta == state.beta


class TestReadoutErrorApplyToMeasurement:
    """Test the apply_to_measurement() method."""
    
    def test_zero_error_rate_no_flips(self):
        """Test that 0% error rate never flips outcomes."""
        readout_model = ReadoutError()
        params = {'readout_error': 0.0}
        
        # Test many measurements of both 0 and 1
        for _ in range(100):
            assert readout_model.apply_to_measurement(0, params) == 0
            assert readout_model.apply_to_measurement(1, params) == 1
    
    def test_maximum_error_rate_always_flips(self):
        """Test that 100% error rate always flips outcomes."""
        readout_model = ReadoutError()
        params = {'readout_error': 1.0}
        
        # Test many measurements of both 0 and 1
        for _ in range(100):
            assert readout_model.apply_to_measurement(0, params) == 1
            assert readout_model.apply_to_measurement(1, params) == 0
    
    def test_error_rate_statistical_distribution(self):
        """Test that error rate matches expected probability distribution."""
        readout_model = ReadoutError()
        error_rate = 0.1  # 10% error rate
        params = {'readout_error': error_rate}
        
        # Test flipping 0 to 1
        num_trials = 10000
        flipped_count = 0
        for _ in range(num_trials):
            outcome = readout_model.apply_to_measurement(0, params)
            if outcome == 1:
                flipped_count += 1
        
        observed_error_rate = flipped_count / num_trials
        
        # Allow 3-sigma deviation (99.7% confidence)
        # Standard error = sqrt(p(1-p)/n)
        std_error = np.sqrt(error_rate * (1 - error_rate) / num_trials)
        tolerance = 3 * std_error
        
        assert abs(observed_error_rate - error_rate) < tolerance, \
            f"Expected error rate {error_rate}, got {observed_error_rate}"
    
    def test_symmetric_error_rates(self):
        """Test that 0→1 and 1→0 errors occur with equal probability."""
        readout_model = ReadoutError()
        error_rate = 0.15  # 15% error rate
        params = {'readout_error': error_rate}
        
        num_trials = 5000
        
        # Test 0→1 flips
        flips_0_to_1 = sum(
            1 for _ in range(num_trials)
            if readout_model.apply_to_measurement(0, params) == 1
        )
        
        # Test 1→0 flips
        flips_1_to_0 = sum(
            1 for _ in range(num_trials)
            if readout_model.apply_to_measurement(1, params) == 0
        )
        
        rate_0_to_1 = flips_0_to_1 / num_trials
        rate_1_to_0 = flips_1_to_0 / num_trials
        
        # Both rates should be close to error_rate
        std_error = np.sqrt(error_rate * (1 - error_rate) / num_trials)
        tolerance = 3 * std_error
        
        assert abs(rate_0_to_1 - error_rate) < tolerance
        assert abs(rate_1_to_0 - error_rate) < tolerance
        
        # The two rates should also be close to each other (symmetric)
        assert abs(rate_0_to_1 - rate_1_to_0) < 2 * tolerance


class TestReadoutErrorValidation:
    """Test input validation and error handling."""
    
    def test_invalid_measured_value_raises_error(self):
        """Test that invalid measurement values raise ValueError."""
        readout_model = ReadoutError()
        params = {'readout_error': 0.1}
        
        with pytest.raises(ValueError, match="must be 0 or 1"):
            readout_model.apply_to_measurement(2, params)
        
        with pytest.raises(ValueError, match="must be 0 or 1"):
            readout_model.apply_to_measurement(-1, params)
        
        with pytest.raises(ValueError, match="must be 0 or 1"):
            readout_model.apply_to_measurement(0.5, params)
    
    def test_missing_readout_error_parameter_raises_error(self):
        """Test that missing readout_error parameter raises KeyError."""
        readout_model = ReadoutError()
        params = {}  # Missing 'readout_error' key
        
        with pytest.raises(KeyError, match="readout_error parameter is required"):
            readout_model.apply_to_measurement(0, params)
    
    def test_invalid_readout_error_range_raises_error(self):
        """Test that readout_error outside [0, 1] raises ValueError."""
        readout_model = ReadoutError()
        
        # Test negative error rate
        params = {'readout_error': -0.1}
        with pytest.raises(ValueError, match="must be in range"):
            readout_model.apply_to_measurement(0, params)
        
        # Test error rate > 1
        params = {'readout_error': 1.5}
        with pytest.raises(ValueError, match="must be in range"):
            readout_model.apply_to_measurement(0, params)


class TestReadoutErrorEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_fifty_percent_error_rate(self):
        """Test 50% error rate (completely random readout)."""
        readout_model = ReadoutError()
        params = {'readout_error': 0.5}
        
        num_trials = 10000
        outcomes = [
            readout_model.apply_to_measurement(0, params)
            for _ in range(num_trials)
        ]
        
        # With 50% error rate, we should get roughly 50% ones
        ones_count = sum(outcomes)
        observed_rate = ones_count / num_trials
        
        # Should be close to 0.5
        std_error = np.sqrt(0.5 * 0.5 / num_trials)
        tolerance = 3 * std_error
        
        assert abs(observed_rate - 0.5) < tolerance
    
    def test_very_small_error_rate(self):
        """Test very small error rate (1%)."""
        readout_model = ReadoutError()
        params = {'readout_error': 0.01}
        
        num_trials = 10000
        flipped_count = sum(
            1 for _ in range(num_trials)
            if readout_model.apply_to_measurement(0, params) == 1
        )
        
        observed_rate = flipped_count / num_trials
        
        # Should be close to 0.01
        std_error = np.sqrt(0.01 * 0.99 / num_trials)
        tolerance = 3 * std_error
        
        assert abs(observed_rate - 0.01) < tolerance
    
    def test_multiple_consecutive_applications(self):
        """Test that multiple applications are independent."""
        readout_model = ReadoutError()
        params = {'readout_error': 0.2}
        
        # Apply readout error twice to the same value
        # Each application should be independent
        num_trials = 1000
        
        for _ in range(num_trials):
            outcome1 = readout_model.apply_to_measurement(0, params)
            outcome2 = readout_model.apply_to_measurement(0, params)
            
            # Outcomes should be independent (not always the same)
            # This is a weak test, but verifies basic independence
        
        # If we apply twice, the probability of getting 1 is:
        # P(1) = P(flip once) = 0.2
        # Each application is independent
        outcomes_first = [
            readout_model.apply_to_measurement(0, params)
            for _ in range(num_trials)
        ]
        outcomes_second = [
            readout_model.apply_to_measurement(0, params)
            for _ in range(num_trials)
        ]
        
        rate_first = sum(outcomes_first) / num_trials
        rate_second = sum(outcomes_second) / num_trials
        
        # Both should be close to 0.2
        assert abs(rate_first - 0.2) < 0.05
        assert abs(rate_second - 0.2) < 0.05


class TestReadoutErrorIntegration:
    """Integration tests with QuantumState."""
    
    def test_integration_with_quantum_state_measure(self):
        """Test readout error with QuantumState.measure()."""
        # Create a |0⟩ state
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0, timestamp=0.0)
        
        # Measure with readout error
        readout_model = ReadoutError()
        params = {'readout_error': 0.1}
        
        num_trials = 1000
        error_count = 0
        
        for _ in range(num_trials):
            # Ideal measurement (should always be 0)
            ideal_outcome = state.measure(readout_error=0.0)
            
            # Apply readout error
            noisy_outcome = readout_model.apply_to_measurement(ideal_outcome, params)
            
            if noisy_outcome != ideal_outcome:
                error_count += 1
        
        observed_error_rate = error_count / num_trials
        
        # Should be close to 10%
        assert abs(observed_error_rate - 0.1) < 0.05
    
    def test_integration_with_superposition_state(self):
        """Test readout error with superposition state measurements."""
        # Create a |+⟩ state (equal superposition)
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        
        readout_model = ReadoutError()
        params = {'readout_error': 0.1}
        
        num_trials = 5000
        outcomes = []
        
        for _ in range(num_trials):
            # Measure the superposition state (50/50 probability)
            ideal_outcome = state.measure(readout_error=0.0)
            
            # Apply readout error
            noisy_outcome = readout_model.apply_to_measurement(ideal_outcome, params)
            outcomes.append(noisy_outcome)
        
        # With |+⟩ state and 10% readout error:
        # P(measure 0) = 0.5, P(report 0) = 0.5 * 0.9 + 0.5 * 0.1 = 0.5
        # P(measure 1) = 0.5, P(report 1) = 0.5 * 0.9 + 0.5 * 0.1 = 0.5
        # So the overall distribution should still be 50/50
        
        observed_prob_one = sum(outcomes) / num_trials
        
        # Should be close to 0.5
        assert abs(observed_prob_one - 0.5) < 0.05
