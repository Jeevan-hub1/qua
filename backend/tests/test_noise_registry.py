"""
Unit tests for the NoiseRegistry class.

Tests cover:
- Registration and unregistration of noise models
- Model instantiation via create()
- Configuration file loading
- Error handling for invalid inputs
- Global registry singleton behavior
"""

import pytest
import json
import tempfile
from pathlib import Path

from noise.noise_registry import NoiseRegistry, get_global_registry
from noise.noise_model import NoiseModel
from models.quantum_state import QuantumState


# Mock noise model classes for testing
class MockNoiseModel(NoiseModel):
    """Simple mock noise model for testing."""
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """Mock implementation that returns a copy of the state."""
        return state.copy()


class AnotherMockNoiseModel(NoiseModel):
    """Another mock noise model for testing multiple registrations."""
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """Mock implementation that returns a copy of the state."""
        return state.copy()


class TestNoiseRegistryBasics:
    """Test basic registration and lookup functionality."""
    
    def test_initialization(self):
        """Test that a new registry starts empty."""
        registry = NoiseRegistry()
        assert registry.list_available() == []
    
    def test_register_single_model(self):
        """Test registering a single noise model."""
        registry = NoiseRegistry()
        registry.register('mock_noise', MockNoiseModel)
        
        assert registry.is_registered('mock_noise')
        assert 'mock_noise' in registry.list_available()
    
    def test_register_multiple_models(self):
        """Test registering multiple noise models."""
        registry = NoiseRegistry()
        registry.register('mock_noise', MockNoiseModel)
        registry.register('another_mock', AnotherMockNoiseModel)
        
        available = registry.list_available()
        assert len(available) == 2
        assert 'mock_noise' in available
        assert 'another_mock' in available
    
    def test_register_case_insensitive(self):
        """Test that registration is case-insensitive."""
        registry = NoiseRegistry()
        registry.register('Mock_Noise', MockNoiseModel)
        
        # Should be stored as lowercase
        assert registry.is_registered('mock_noise')
        assert registry.is_registered('Mock_Noise')
        assert registry.is_registered('MOCK_NOISE')
    
    def test_register_duplicate_replaces(self):
        """Test that registering the same type twice replaces the first."""
        registry = NoiseRegistry()
        registry.register('mock_noise', MockNoiseModel)
        registry.register('mock_noise', AnotherMockNoiseModel)
        
        # Should have only one entry
        assert len(registry.list_available()) == 1
        
        # Should be the second class
        model = registry.create('mock_noise')
        assert isinstance(model, AnotherMockNoiseModel)
    
    def test_unregister_existing_model(self):
        """Test unregistering an existing model."""
        registry = NoiseRegistry()
        registry.register('mock_noise', MockNoiseModel)
        
        result = registry.unregister('mock_noise')
        assert result is True
        assert not registry.is_registered('mock_noise')
        assert registry.list_available() == []
    
    def test_unregister_nonexistent_model(self):
        """Test unregistering a model that doesn't exist."""
        registry = NoiseRegistry()
        result = registry.unregister('nonexistent')
        assert result is False
    
    def test_clear_registry(self):
        """Test clearing all registered models."""
        registry = NoiseRegistry()
        registry.register('mock_noise', MockNoiseModel)
        registry.register('another_mock', AnotherMockNoiseModel)
        
        registry.clear()
        assert registry.list_available() == []


class TestNoiseRegistryValidation:
    """Test input validation and error handling."""
    
    def test_register_invalid_noise_type_empty(self):
        """Test that registering with empty noise_type raises ValueError."""
        registry = NoiseRegistry()
        with pytest.raises(ValueError, match="non-empty string"):
            registry.register('', MockNoiseModel)
    
    def test_register_invalid_noise_type_none(self):
        """Test that registering with None noise_type raises ValueError."""
        registry = NoiseRegistry()
        with pytest.raises(ValueError, match="non-empty string"):
            registry.register(None, MockNoiseModel)
    
    def test_register_invalid_model_class_not_subclass(self):
        """Test that registering a non-NoiseModel class raises TypeError."""
        registry = NoiseRegistry()
        
        class NotANoiseModel:
            pass
        
        with pytest.raises(TypeError, match="subclass of NoiseModel"):
            registry.register('invalid', NotANoiseModel)
    
    def test_register_invalid_model_class_instance(self):
        """Test that registering an instance instead of class raises TypeError."""
        registry = NoiseRegistry()
        instance = MockNoiseModel()
        
        with pytest.raises(TypeError, match="subclass of NoiseModel"):
            registry.register('invalid', instance)
    
    def test_create_nonexistent_model(self):
        """Test that creating a non-registered model raises KeyError."""
        registry = NoiseRegistry()
        
        with pytest.raises(KeyError, match="not registered"):
            registry.create('nonexistent')


class TestNoiseRegistryInstantiation:
    """Test model instantiation via create()."""
    
    def test_create_returns_instance(self):
        """Test that create() returns an instance of the registered class."""
        registry = NoiseRegistry()
        registry.register('mock_noise', MockNoiseModel)
        
        model = registry.create('mock_noise')
        assert isinstance(model, MockNoiseModel)
        assert isinstance(model, NoiseModel)
    
    def test_create_returns_new_instance_each_time(self):
        """Test that create() returns a new instance each time."""
        registry = NoiseRegistry()
        registry.register('mock_noise', MockNoiseModel)
        
        model1 = registry.create('mock_noise')
        model2 = registry.create('mock_noise')
        
        assert model1 is not model2
        assert isinstance(model1, MockNoiseModel)
        assert isinstance(model2, MockNoiseModel)
    
    def test_create_case_insensitive(self):
        """Test that create() is case-insensitive."""
        registry = NoiseRegistry()
        registry.register('Mock_Noise', MockNoiseModel)
        
        model1 = registry.create('mock_noise')
        model2 = registry.create('MOCK_NOISE')
        model3 = registry.create('Mock_Noise')
        
        assert all(isinstance(m, MockNoiseModel) for m in [model1, model2, model3])


class TestNoiseRegistryInfo:
    """Test model information retrieval."""
    
    def test_get_model_info_existing(self):
        """Test getting info for a registered model."""
        registry = NoiseRegistry()
        registry.register('mock_noise', MockNoiseModel)
        
        info = registry.get_model_info('mock_noise')
        assert info is not None
        assert info['type'] == 'mock_noise'
        assert info['class'] == 'MockNoiseModel'
        assert 'test_noise_registry' in info['module']
    
    def test_get_model_info_nonexistent(self):
        """Test getting info for a non-registered model returns None."""
        registry = NoiseRegistry()
        info = registry.get_model_info('nonexistent')
        assert info is None
    
    def test_list_available_sorted(self):
        """Test that list_available() returns sorted list."""
        registry = NoiseRegistry()
        registry.register('zebra', MockNoiseModel)
        registry.register('alpha', AnotherMockNoiseModel)
        registry.register('middle', MockNoiseModel)
        
        available = registry.list_available()
        assert available == ['alpha', 'middle', 'zebra']


class TestNoiseRegistryConfigLoading:
    """Test configuration file loading functionality."""
    
    def test_load_from_config_valid(self):
        """Test loading noise models from a valid configuration file."""
        # Create a temporary config file
        config = {
            "noise_models": [
                {
                    "type": "mock_noise",
                    "class": "tests.test_noise_registry.MockNoiseModel",
                    "enabled": True,
                    "description": "Test noise model"
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f)
            config_path = f.name
        
        try:
            registry = NoiseRegistry()
            registry.load_from_config(config_path)
            
            assert registry.is_registered('mock_noise')
            model = registry.create('mock_noise')
            assert isinstance(model, MockNoiseModel)
        finally:
            Path(config_path).unlink()
    
    def test_load_from_config_multiple_models(self):
        """Test loading multiple noise models from configuration."""
        config = {
            "noise_models": [
                {
                    "type": "mock_noise",
                    "class": "tests.test_noise_registry.MockNoiseModel",
                    "enabled": True
                },
                {
                    "type": "another_mock",
                    "class": "tests.test_noise_registry.AnotherMockNoiseModel",
                    "enabled": True
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f)
            config_path = f.name
        
        try:
            registry = NoiseRegistry()
            registry.load_from_config(config_path)
            
            assert len(registry.list_available()) == 2
            assert registry.is_registered('mock_noise')
            assert registry.is_registered('another_mock')
        finally:
            Path(config_path).unlink()
    
    def test_load_from_config_disabled_model(self):
        """Test that disabled models are not registered."""
        config = {
            "noise_models": [
                {
                    "type": "enabled_model",
                    "class": "tests.test_noise_registry.MockNoiseModel",
                    "enabled": True
                },
                {
                    "type": "disabled_model",
                    "class": "tests.test_noise_registry.AnotherMockNoiseModel",
                    "enabled": False
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f)
            config_path = f.name
        
        try:
            registry = NoiseRegistry()
            registry.load_from_config(config_path)
            
            assert registry.is_registered('enabled_model')
            assert not registry.is_registered('disabled_model')
        finally:
            Path(config_path).unlink()
    
    def test_load_from_config_file_not_found(self):
        """Test that loading from non-existent file raises FileNotFoundError."""
        registry = NoiseRegistry()
        with pytest.raises(FileNotFoundError):
            registry.load_from_config('nonexistent_config.json')
    
    def test_load_from_config_invalid_json(self):
        """Test that loading invalid JSON raises JSONDecodeError."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("{ invalid json }")
            config_path = f.name
        
        try:
            registry = NoiseRegistry()
            with pytest.raises(json.JSONDecodeError):
                registry.load_from_config(config_path)
        finally:
            Path(config_path).unlink()
    
    def test_load_from_config_missing_noise_models_key(self):
        """Test that config without 'noise_models' key raises ValueError."""
        config = {"other_key": "value"}
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f)
            config_path = f.name
        
        try:
            registry = NoiseRegistry()
            with pytest.raises(ValueError, match="noise_models"):
                registry.load_from_config(config_path)
        finally:
            Path(config_path).unlink()
    
    def test_load_from_config_invalid_class_path(self):
        """Test that invalid class path is handled gracefully."""
        config = {
            "noise_models": [
                {
                    "type": "invalid_model",
                    "class": "nonexistent.module.NonexistentClass",
                    "enabled": True
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f)
            config_path = f.name
        
        try:
            registry = NoiseRegistry()
            # Should not raise, but should log error and skip the model
            registry.load_from_config(config_path)
            assert not registry.is_registered('invalid_model')
        finally:
            Path(config_path).unlink()
    
    def test_load_from_config_missing_required_fields(self):
        """Test that models with missing required fields are skipped."""
        config = {
            "noise_models": [
                {
                    "type": "valid_model",
                    "class": "tests.test_noise_registry.MockNoiseModel",
                    "enabled": True
                },
                {
                    # Missing 'class' field
                    "type": "invalid_model",
                    "enabled": True
                },
                {
                    # Missing 'type' field
                    "class": "tests.test_noise_registry.AnotherMockNoiseModel",
                    "enabled": True
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f)
            config_path = f.name
        
        try:
            registry = NoiseRegistry()
            registry.load_from_config(config_path)
            
            # Only the valid model should be registered
            assert len(registry.list_available()) == 1
            assert registry.is_registered('valid_model')
        finally:
            Path(config_path).unlink()


class TestGlobalRegistry:
    """Test global registry singleton functionality."""
    
    def test_get_global_registry_returns_instance(self):
        """Test that get_global_registry() returns a NoiseRegistry instance."""
        registry = get_global_registry()
        assert isinstance(registry, NoiseRegistry)
    
    def test_get_global_registry_returns_same_instance(self):
        """Test that get_global_registry() returns the same instance each time."""
        registry1 = get_global_registry()
        registry2 = get_global_registry()
        assert registry1 is registry2
    
    def test_global_registry_persists_registrations(self):
        """Test that registrations persist across get_global_registry() calls."""
        registry1 = get_global_registry()
        registry1.register('test_model', MockNoiseModel)
        
        registry2 = get_global_registry()
        assert registry2.is_registered('test_model')
        
        # Clean up for other tests
        registry2.unregister('test_model')


class TestNoiseRegistryEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_register_with_special_characters_in_name(self):
        """Test registering with special characters (should work after normalization)."""
        registry = NoiseRegistry()
        # Underscores and lowercase letters should work
        registry.register('t1_relaxation', MockNoiseModel)
        assert registry.is_registered('t1_relaxation')
    
    def test_empty_registry_operations(self):
        """Test operations on an empty registry."""
        registry = NoiseRegistry()
        
        assert registry.list_available() == []
        assert not registry.is_registered('anything')
        assert registry.get_model_info('anything') is None
        assert registry.unregister('anything') is False
    
    def test_import_class_invalid_format(self):
        """Test _import_class with invalid format."""
        registry = NoiseRegistry()
        
        with pytest.raises(ValueError, match="Invalid class path format"):
            registry._import_class('InvalidFormat')
    
    def test_import_class_nonexistent_module(self):
        """Test _import_class with non-existent module."""
        registry = NoiseRegistry()
        
        with pytest.raises(ImportError):
            registry._import_class('nonexistent.module.Class')
    
    def test_import_class_nonexistent_class(self):
        """Test _import_class with non-existent class in valid module."""
        registry = NoiseRegistry()
        
        with pytest.raises(AttributeError):
            registry._import_class('tests.test_noise_registry.NonexistentClass')
