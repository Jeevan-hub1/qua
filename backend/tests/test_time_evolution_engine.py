"""
Unit tests for TimeEvolutionEngine class.

This module tests the time evolution engine's ability to orchestrate noise
model application, enforce physical constraints, and manage simulation time.
"""

import pytest
import numpy as np
from app.time_evolution_engine import TimeEvolutionEngine
from models.quantum_state import QuantumState
from noise.noise_model import NoiseModel
from noise.t1_relaxation import T1Relaxation
from noise.t2_dephasing import T2Dephasing
from noise.depolarizing_noise import DepolarizingNoise


class MockNoiseModel(NoiseModel):
    """Mock noise model for testing purposes."""
    
    def __init__(self, coherence_factor=0.9):
        """Initialize with a coherence reduction factor."""
        self.coherence_factor = coherence_factor
        self.apply_count = 0
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """Apply mock noise that reduces coherence by a fixed factor."""
        self.apply_count += 1
        new_state = state.copy()
        new_state.coherence *= self.coherence_factor
        return new_state


class TestTimeEvolutionEngineInitialization:
    """Test TimeEvolutionEngine initialization."""
    
    def test_default_initialization(self):
        """Test engine initializes with default time step."""
        engine = TimeEvolutionEngine()
        assert engine.dt == 0.1
        assert len(engine.noise_models) == 0
    
    def test_custom_time_step(self):
        """Test engine initializes with custom time step."""
        engine = TimeEvolutionEngine(dt=0.5)
        assert engine.dt == 0.5
        assert len(engine.noise_models) == 0
    
    def test_invalid_time_step_zero(self):
        """Test that zero time step raises ValueError."""
        with pytest.raises(ValueError, match="Time step dt must be positive"):
            TimeEvolutionEngine(dt=0.0)
    
    def test_invalid_time_step_negative(self):
        """Test that negative time step raises ValueError."""
        with pytest.raises(ValueError, match="Time step dt must be positive"):
            TimeEvolutionEngine(dt=-0.1)


class TestNoiseModelRegistration:
    """Test noise model registration functionality."""
    
    def test_register_single_noise_model(self):
        """Test registering a single noise model."""
        engine = TimeEvolutionEngine()
        noise = MockNoiseModel()
        
        engine.register_noise(noise)
        
        assert len(engine.noise_models) == 1
        assert engine.noise_models[0] is noise
    
    def test_register_multiple_noise_models(self):
        """Test registering multiple noise models."""
        engine = TimeEvolutionEngine()
        noise1 = MockNoiseModel(coherence_factor=0.9)
        noise2 = MockNoiseModel(coherence_factor=0.8)
        
        engine.register_noise(noise1)
        engine.register_noise(noise2)
        
        assert len(engine.noise_models) == 2
        assert engine.noise_models[0] is noise1
        assert engine.noise_models[1] is noise2
    
    def test_register_real_noise_models(self):
        """Test registering actual noise model implementations."""
        engine = TimeEvolutionEngine()
        
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        engine.register_noise(DepolarizingNoise())
        
        assert len(engine.noise_models) == 3
        assert isinstance(engine.noise_models[0], T1Relaxation)
        assert isinstance(engine.noise_models[1], T2Dephasing)
        assert isinstance(engine.noise_models[2], DepolarizingNoise)
    
    def test_register_invalid_type(self):
        """Test that registering non-NoiseModel raises TypeError."""
        engine = TimeEvolutionEngine()
        
        with pytest.raises(TypeError, match="Expected NoiseModel instance"):
            engine.register_noise("not a noise model")
        
        with pytest.raises(TypeError, match="Expected NoiseModel instance"):
            engine.register_noise(42)


class TestStateEvolution:
    """Test quantum state evolution functionality."""
    
    def test_evolve_with_no_noise_models(self):
        """Test evolution with no registered noise models."""
        engine = TimeEvolutionEngine(dt=0.1)
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        new_state = engine.evolve(state, {})
        
        # State should be unchanged except for timestamp
        assert np.allclose(new_state.alpha, state.alpha)
        assert np.allclose(new_state.beta, state.beta)
        assert np.allclose(new_state.coherence, state.coherence)
        assert new_state.timestamp == state.timestamp + engine.dt
    
    def test_evolve_with_single_noise_model(self):
        """Test evolution with a single noise model."""
        engine = TimeEvolutionEngine(dt=0.1)
        noise = MockNoiseModel(coherence_factor=0.9)
        engine.register_noise(noise)
        
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        new_state = engine.evolve(state, {})
        
        # Coherence should be reduced by the mock noise
        assert new_state.coherence == pytest.approx(0.9)
        assert new_state.timestamp == 0.1
        assert noise.apply_count == 1
    
    def test_evolve_with_multiple_noise_models(self):
        """Test evolution with multiple noise models applied sequentially."""
        engine = TimeEvolutionEngine(dt=0.1)
        noise1 = MockNoiseModel(coherence_factor=0.9)
        noise2 = MockNoiseModel(coherence_factor=0.8)
        engine.register_noise(noise1)
        engine.register_noise(noise2)
        
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        new_state = engine.evolve(state, {})
        
        # Coherence should be reduced by both noise models: 1.0 * 0.9 * 0.8 = 0.72
        assert new_state.coherence == pytest.approx(0.72)
        assert new_state.timestamp == 0.1
        assert noise1.apply_count == 1
        assert noise2.apply_count == 1
    
    def test_evolve_preserves_normalization(self):
        """Test that evolution maintains state normalization."""
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        
        state = QuantumState(
            alpha=0.6,
            beta=0.8,
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        params = {'T1': 50.0}
        new_state = engine.evolve(state, params)
        
        # Check normalization: |alpha|^2 + |beta|^2 = 1
        norm_squared = abs(new_state.alpha)**2 + abs(new_state.beta)**2
        assert norm_squared == pytest.approx(1.0, abs=1e-10)
    
    def test_evolve_increments_timestamp(self):
        """Test that evolution correctly increments timestamp."""
        engine = TimeEvolutionEngine(dt=0.25)
        state = QuantumState(
            alpha=1.0,
            beta=0.0,
            coherence=1.0,
            timestamp=5.0
        )
        
        new_state = engine.evolve(state, {})
        
        assert new_state.timestamp == 5.25
    
    def test_evolve_multiple_steps(self):
        """Test evolution over multiple time steps."""
        engine = TimeEvolutionEngine(dt=0.1)
        noise = MockNoiseModel(coherence_factor=0.9)
        engine.register_noise(noise)
        
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        # Evolve for 10 steps
        for _ in range(10):
            state = engine.evolve(state, {})
        
        # Coherence should be 0.9^10
        expected_coherence = 0.9 ** 10
        assert state.coherence == pytest.approx(expected_coherence)
        assert state.timestamp == pytest.approx(1.0)
        assert noise.apply_count == 10


class TestT2T1Constraint:
    """Test T2 <= 2*T1 constraint enforcement."""
    
    def test_valid_t2_t1_relationship(self):
        """Test that valid T2 <= 2*T1 is accepted."""
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        # T2 = 30 < 2*T1 = 100, should be valid
        params = {'T1': 50.0, 'T2': 30.0}
        
        # Should not raise any warnings or errors
        new_state = engine.evolve(state, params)
        assert new_state is not None
    
    def test_t2_equals_2t1_boundary(self):
        """Test that T2 = 2*T1 boundary case is accepted."""
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        # T2 = 2*T1, should be valid
        params = {'T1': 50.0, 'T2': 100.0}
        
        new_state = engine.evolve(state, params)
        assert new_state is not None
    
    def test_invalid_t2_greater_than_2t1(self):
        """Test that T2 > 2*T1 triggers automatic correction."""
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        # T2 = 150 > 2*T1 = 100, should trigger warning and correction
        params = {'T1': 50.0, 'T2': 150.0}
        
        # Should issue a warning but still work
        with pytest.warns(UserWarning, match="T2.*exceeds 2×T1"):
            new_state = engine.evolve(state, params)
        
        assert new_state is not None
    
    def test_constraint_only_checked_when_both_present(self):
        """Test that constraint is only checked when both T1 and T2 are present."""
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        
        state = QuantumState(
            alpha=1.0,
            beta=0.0,
            coherence=1.0,
            timestamp=0.0
        )
        
        # Only T1 present, no constraint check
        params = {'T1': 50.0}
        new_state = engine.evolve(state, params)
        assert new_state is not None


class TestStateRenormalization:
    """Test state renormalization after noise application."""
    
    def test_renormalization_after_t1_relaxation(self):
        """Test that state is renormalized after T1 relaxation."""
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        
        state = QuantumState(
            alpha=0.0,
            beta=1.0,
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        params = {'T1': 50.0}
        
        # Evolve multiple steps
        for _ in range(10):
            state = engine.evolve(state, params)
            
            # Check normalization after each step
            norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
            assert norm_squared == pytest.approx(1.0, abs=1e-10)
    
    def test_coherence_bounded_to_valid_range(self):
        """Test that coherence is clipped to [0, 1] range."""
        engine = TimeEvolutionEngine(dt=0.1)
        
        # Create a mock noise that might push coherence out of bounds
        class BadNoiseModel(NoiseModel):
            def apply(self, state, dt, params):
                new_state = state.copy()
                new_state.coherence = 1.5  # Invalid value > 1
                return new_state
        
        engine.register_noise(BadNoiseModel())
        
        state = QuantumState(
            alpha=1.0,
            beta=0.0,
            coherence=1.0,
            timestamp=0.0
        )
        
        new_state = engine.evolve(state, {})
        
        # Coherence should be clipped to 1.0
        assert new_state.coherence == 1.0


class TestRealNoiseModels:
    """Test evolution with real noise model implementations."""
    
    def test_t1_relaxation_evolution(self):
        """Test evolution with T1 relaxation."""
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        
        # Start with excited state |1⟩
        state = QuantumState(
            alpha=0.0,
            beta=1.0,
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        params = {'T1': 50.0}
        initial_excited_pop = abs(state.beta)**2
        
        # Evolve for many steps to ensure decay occurs
        # With T1=50 and dt=0.1, after 500 steps (50 μs = 1*T1), 
        # population should decay to ~37% (1/e)
        for _ in range(500):
            state = engine.evolve(state, params)
        
        final_excited_pop = abs(state.beta)**2
        
        # Excited state population should decrease significantly
        # After 1*T1 time, should be around 0.37 or less
        assert final_excited_pop < initial_excited_pop
        assert final_excited_pop < 0.5  # Should be well below initial value
        # Timestamp should have advanced
        assert state.timestamp == pytest.approx(50.0)
    
    def test_t2_dephasing_evolution(self):
        """Test evolution with T2 dephasing."""
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T2Dephasing())
        
        # Start with superposition state |+⟩
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        params = {'T2': 30.0}
        initial_coherence = state.coherence
        
        # Evolve for several steps
        for _ in range(50):
            state = engine.evolve(state, params)
        
        # Coherence should decrease
        assert state.coherence < initial_coherence
        # Timestamp should have advanced
        assert state.timestamp == pytest.approx(5.0)
    
    def test_combined_t1_t2_evolution(self):
        """Test evolution with both T1 and T2 noise."""
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        
        # Start with superposition state
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        params = {'T1': 50.0, 'T2': 30.0}
        initial_coherence = state.coherence
        
        # Evolve for several steps
        for _ in range(100):
            state = engine.evolve(state, params)
        
        # Both coherence should decrease and state should evolve
        assert state.coherence < initial_coherence
        assert state.timestamp == pytest.approx(10.0)
        
        # State should still be normalized
        norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
        assert norm_squared == pytest.approx(1.0, abs=1e-10)


class TestEngineRepresentation:
    """Test string representation of the engine."""
    
    def test_repr_no_noise_models(self):
        """Test __repr__ with no registered noise models."""
        engine = TimeEvolutionEngine(dt=0.1)
        repr_str = repr(engine)
        
        assert "TimeEvolutionEngine" in repr_str
        assert "dt=0.1" in repr_str
        assert "noise_models=0" in repr_str
    
    def test_repr_with_noise_models(self):
        """Test __repr__ with registered noise models."""
        engine = TimeEvolutionEngine(dt=0.5)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        
        repr_str = repr(engine)
        
        assert "TimeEvolutionEngine" in repr_str
        assert "dt=0.5" in repr_str
        assert "noise_models=2" in repr_str
