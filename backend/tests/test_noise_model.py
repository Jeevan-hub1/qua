"""
Tests for the NoiseModel abstract base class.

These tests verify that the NoiseModel interface is properly defined and that
concrete implementations must follow the contract.
"""

import pytest
from noise.noise_model import NoiseModel


def test_noise_model_is_abstract():
    """NoiseModel cannot be instantiated directly."""
    with pytest.raises(TypeError, match="Can't instantiate abstract class"):
        NoiseModel()


def test_noise_model_requires_apply_method():
    """Concrete noise models must implement the apply() method."""
    
    class IncompleteNoiseModel(NoiseModel):
        """A noise model that doesn't implement apply()."""
        pass
    
    with pytest.raises(TypeError, match="Can't instantiate abstract class"):
        IncompleteNoiseModel()


def test_noise_model_with_apply_method_can_be_instantiated():
    """Concrete noise models that implement apply() can be instantiated."""
    
    class CompleteNoiseModel(NoiseModel):
        """A minimal noise model that implements apply()."""
        
        def apply(self, state, dt, params):
            """Minimal implementation that returns the state unchanged."""
            return state
    
    # Should not raise an error
    model = CompleteNoiseModel()
    assert isinstance(model, NoiseModel)


def test_noise_model_apply_signature():
    """The apply() method should accept state, dt, and params arguments."""
    
    class TestNoiseModel(NoiseModel):
        """A test noise model for signature verification."""
        
        def apply(self, state, dt, params):
            """Store arguments for verification."""
            self.last_state = state
            self.last_dt = dt
            self.last_params = params
            return state
    
    model = TestNoiseModel()
    
    # Create mock state object
    mock_state = type('MockState', (), {})()
    test_dt = 0.1
    test_params = {'T1': 50.0}
    
    result = model.apply(mock_state, test_dt, test_params)
    
    assert model.last_state is mock_state
    assert model.last_dt == test_dt
    assert model.last_params == test_params
    assert result is mock_state
