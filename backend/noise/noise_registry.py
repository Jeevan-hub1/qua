"""
Noise Model Registry for Plugin Management

This module provides a centralized registry for managing noise model plugins.
It enables dynamic registration, discovery, and instantiation of noise models,
supporting the extensibility architecture outlined in Requirement 15.1.

The registry pattern provides:
- Centralized management of available noise models
- Dynamic plugin registration without modifying core code
- Configuration-driven noise model loading
- Type-safe access to registered noise models
- Clear extension points for future noise implementations

Architecture:
------------
The registry maintains a mapping from noise type names (strings) to noise model
classes. Noise models can be registered programmatically or loaded from
configuration files. This decouples the simulation engine from specific noise
implementations, enabling independent development and testing of new noise models.

Usage Example:
-------------
>>> from noise.noise_registry import NoiseRegistry
>>> from noise.t1_relaxation import T1Relaxation
>>> 
>>> # Register a noise model
>>> registry = NoiseRegistry()
>>> registry.register('t1_relaxation', T1Relaxation)
>>> 
>>> # Instantiate from registry
>>> noise_model = registry.create('t1_relaxation')
>>> 
>>> # Load from configuration
>>> registry.load_from_config('noise_config.json')
>>> available = registry.list_available()
>>> print(available)  # ['t1_relaxation', 't2_dephasing', ...]
"""

import json
from pathlib import Path
from typing import Dict, List, Type, Optional
import logging

from noise.noise_model import NoiseModel

# Configure logging
logger = logging.getLogger(__name__)


class NoiseRegistry:
    """
    Registry for managing quantum noise model plugins.
    
    This class provides a centralized mechanism for registering, discovering,
    and instantiating noise models. It supports both programmatic registration
    and configuration-file-based loading, enabling flexible plugin management.
    
    The registry maintains a mapping from noise type identifiers (strings) to
    noise model classes. This enables the simulation engine to dynamically
    instantiate noise models based on user configuration without hard-coding
    dependencies on specific noise implementations.
    
    Attributes:
        _models (Dict[str, Type[NoiseModel]]): Internal mapping from noise type
            names to noise model classes. Keys are lowercase identifiers like
            't1_relaxation', 't2_dephasing', etc.
    
    Thread Safety:
        This implementation is NOT thread-safe. If used in a multi-threaded
        environment, external synchronization is required.
    
    Example:
        >>> registry = NoiseRegistry()
        >>> registry.register('t1_relaxation', T1Relaxation)
        >>> registry.register('t2_dephasing', T2Dephasing)
        >>> 
        >>> # Check what's available
        >>> print(registry.list_available())
        ['t1_relaxation', 't2_dephasing']
        >>> 
        >>> # Create an instance
        >>> t1_model = registry.create('t1_relaxation')
        >>> isinstance(t1_model, NoiseModel)
        True
    """
    
    def __init__(self):
        """
        Initialize an empty noise model registry.
        
        Creates a new registry with no registered noise models. Models must be
        added via register() or load_from_config() before they can be used.
        """
        self._models: Dict[str, Type[NoiseModel]] = {}
        logger.info("Initialized NoiseRegistry")
    
    def register(self, noise_type: str, model_class: Type[NoiseModel]) -> None:
        """
        Register a noise model class with the registry.
        
        This method adds a noise model class to the registry, making it available
        for instantiation via create(). The noise_type identifier should be a
        descriptive lowercase string with underscores (e.g., 't1_relaxation').
        
        If a model with the same noise_type is already registered, it will be
        replaced with a warning logged.
        
        Parameters:
            noise_type (str): Unique identifier for the noise model.
                Should be lowercase with underscores (e.g., 't1_relaxation',
                't2_dephasing', 'depolarizing_noise').
                
            model_class (Type[NoiseModel]): The noise model class to register.
                Must be a subclass of NoiseModel (not an instance).
        
        Raises:
            TypeError: If model_class is not a subclass of NoiseModel.
            ValueError: If noise_type is empty or contains invalid characters.
        
        Example:
            >>> from noise.t1_relaxation import T1Relaxation
            >>> registry = NoiseRegistry()
            >>> registry.register('t1_relaxation', T1Relaxation)
            >>> 
            >>> # Verify registration
            >>> assert registry.is_registered('t1_relaxation')
        """
        # Validate noise_type
        if not noise_type or not isinstance(noise_type, str):
            raise ValueError(
                f"noise_type must be a non-empty string, got: {noise_type}"
            )
        
        # Normalize to lowercase for case-insensitive lookup
        noise_type = noise_type.lower()
        
        # Validate model_class is a NoiseModel subclass
        if not isinstance(model_class, type) or not issubclass(model_class, NoiseModel):
            raise TypeError(
                f"model_class must be a subclass of NoiseModel, "
                f"got: {model_class}"
            )
        
        # Check for duplicate registration
        if noise_type in self._models:
            logger.warning(
                f"Replacing existing noise model '{noise_type}' "
                f"(was: {self._models[noise_type].__name__}, "
                f"now: {model_class.__name__})"
            )
        
        # Register the model
        self._models[noise_type] = model_class
        logger.info(
            f"Registered noise model '{noise_type}' -> {model_class.__name__}"
        )
    
    def unregister(self, noise_type: str) -> bool:
        """
        Remove a noise model from the registry.
        
        Parameters:
            noise_type (str): Identifier of the noise model to remove.
        
        Returns:
            bool: True if the model was removed, False if it wasn't registered.
        
        Example:
            >>> registry.register('t1_relaxation', T1Relaxation)
            >>> registry.unregister('t1_relaxation')
            True
            >>> registry.unregister('t1_relaxation')  # Already removed
            False
        """
        noise_type = noise_type.lower()
        if noise_type in self._models:
            del self._models[noise_type]
            logger.info(f"Unregistered noise model '{noise_type}'")
            return True
        return False
    
    def is_registered(self, noise_type: str) -> bool:
        """
        Check if a noise model is registered.
        
        Parameters:
            noise_type (str): Identifier of the noise model to check.
        
        Returns:
            bool: True if the model is registered, False otherwise.
        
        Example:
            >>> registry.register('t1_relaxation', T1Relaxation)
            >>> registry.is_registered('t1_relaxation')
            True
            >>> registry.is_registered('unknown_noise')
            False
        """
        return noise_type.lower() in self._models
    
    def create(self, noise_type: str) -> NoiseModel:
        """
        Create an instance of a registered noise model.
        
        This method instantiates a noise model class that was previously
        registered with the registry. The returned instance can be used
        with the time evolution engine to apply noise to quantum states.
        
        Parameters:
            noise_type (str): Identifier of the noise model to instantiate.
        
        Returns:
            NoiseModel: A new instance of the requested noise model.
        
        Raises:
            KeyError: If the noise_type is not registered.
        
        Example:
            >>> registry.register('t1_relaxation', T1Relaxation)
            >>> model = registry.create('t1_relaxation')
            >>> isinstance(model, T1Relaxation)
            True
            >>> isinstance(model, NoiseModel)
            True
        """
        noise_type = noise_type.lower()
        
        if noise_type not in self._models:
            available = ', '.join(self.list_available())
            raise KeyError(
                f"Noise model '{noise_type}' is not registered. "
                f"Available models: {available}"
            )
        
        model_class = self._models[noise_type]
        instance = model_class()
        
        logger.debug(f"Created instance of noise model '{noise_type}'")
        return instance
    
    def list_available(self) -> List[str]:
        """
        Get a list of all registered noise model identifiers.
        
        Returns:
            List[str]: Sorted list of registered noise type identifiers.
        
        Example:
            >>> registry.register('t1_relaxation', T1Relaxation)
            >>> registry.register('t2_dephasing', T2Dephasing)
            >>> registry.list_available()
            ['t1_relaxation', 't2_dephasing']
        """
        return sorted(self._models.keys())
    
    def load_from_config(self, config_path: str) -> None:
        """
        Load noise model registrations from a JSON configuration file.
        
        This method reads a JSON configuration file that specifies which noise
        models should be available in the simulator. The configuration file
        enables declarative management of noise plugins without modifying code.
        
        Configuration File Format:
        -------------------------
        {
            "noise_models": [
                {
                    "type": "t1_relaxation",
                    "class": "noise.t1_relaxation.T1Relaxation",
                    "enabled": true,
                    "description": "Energy decay from |1⟩ to |0⟩"
                },
                {
                    "type": "t2_dephasing",
                    "class": "noise.t2_dephasing.T2Dephasing",
                    "enabled": true,
                    "description": "Phase coherence loss"
                }
            ]
        }
        
        Each noise model entry must have:
        - type: Unique identifier for the noise model
        - class: Fully qualified Python class name (module.ClassName)
        - enabled: Boolean flag to enable/disable the model
        - description: Human-readable description (optional, for documentation)
        
        Parameters:
            config_path (str): Path to the JSON configuration file.
                Can be absolute or relative to the current working directory.
        
        Raises:
            FileNotFoundError: If the configuration file doesn't exist.
            json.JSONDecodeError: If the file contains invalid JSON.
            ValueError: If the configuration format is invalid.
            ImportError: If a specified noise model class cannot be imported.
        
        Example:
            >>> # Create config file: noise_config.json
            >>> # {
            >>> #   "noise_models": [
            >>> #     {"type": "t1_relaxation", "class": "noise.t1_relaxation.T1Relaxation", "enabled": true}
            >>> #   ]
            >>> # }
            >>> registry = NoiseRegistry()
            >>> registry.load_from_config('noise_config.json')
            >>> registry.is_registered('t1_relaxation')
            True
        """
        config_file = Path(config_path)
        
        if not config_file.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {config_path}"
            )
        
        logger.info(f"Loading noise model configuration from: {config_path}")
        
        # Read and parse JSON configuration
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        # Validate configuration structure
        if 'noise_models' not in config:
            raise ValueError(
                "Configuration file must contain 'noise_models' key"
            )
        
        noise_models = config['noise_models']
        if not isinstance(noise_models, list):
            raise ValueError(
                "'noise_models' must be a list of noise model definitions"
            )
        
        # Register each enabled noise model
        registered_count = 0
        for model_def in noise_models:
            # Validate model definition
            if not isinstance(model_def, dict):
                logger.warning(f"Skipping invalid model definition: {model_def}")
                continue
            
            # Check if model is enabled
            if not model_def.get('enabled', True):
                logger.info(
                    f"Skipping disabled noise model: {model_def.get('type', 'unknown')}"
                )
                continue
            
            # Extract required fields
            noise_type = model_def.get('type')
            class_path = model_def.get('class')
            
            if not noise_type or not class_path:
                logger.warning(
                    f"Skipping model definition missing 'type' or 'class': {model_def}"
                )
                continue
            
            # Dynamically import the noise model class
            try:
                model_class = self._import_class(class_path)
                self.register(noise_type, model_class)
                registered_count += 1
            except (ImportError, AttributeError) as e:
                logger.error(
                    f"Failed to import noise model '{noise_type}' "
                    f"from '{class_path}': {e}"
                )
                continue
        
        logger.info(
            f"Loaded {registered_count} noise models from configuration"
        )
    
    def _import_class(self, class_path: str) -> Type[NoiseModel]:
        """
        Dynamically import a class from a fully qualified module path.
        
        Parameters:
            class_path (str): Fully qualified class name (e.g., 'noise.t1_relaxation.T1Relaxation')
        
        Returns:
            Type[NoiseModel]: The imported class.
        
        Raises:
            ImportError: If the module cannot be imported.
            AttributeError: If the class doesn't exist in the module.
            TypeError: If the imported class is not a NoiseModel subclass.
        """
        # Split into module path and class name
        parts = class_path.rsplit('.', 1)
        if len(parts) != 2:
            raise ValueError(
                f"Invalid class path format: {class_path}. "
                f"Expected 'module.ClassName'"
            )
        
        module_path, class_name = parts
        
        # Import the module
        import importlib
        module = importlib.import_module(module_path)
        
        # Get the class from the module
        if not hasattr(module, class_name):
            raise AttributeError(
                f"Module '{module_path}' has no class '{class_name}'"
            )
        
        model_class = getattr(module, class_name)
        
        # Validate it's a NoiseModel subclass
        if not isinstance(model_class, type) or not issubclass(model_class, NoiseModel):
            raise TypeError(
                f"Class '{class_path}' is not a subclass of NoiseModel"
            )
        
        return model_class
    
    def get_model_info(self, noise_type: str) -> Optional[Dict[str, str]]:
        """
        Get information about a registered noise model.
        
        Parameters:
            noise_type (str): Identifier of the noise model.
        
        Returns:
            Optional[Dict[str, str]]: Dictionary with model information:
                - 'type': The noise type identifier
                - 'class': The class name
                - 'module': The module name
                Returns None if the model is not registered.
        
        Example:
            >>> registry.register('t1_relaxation', T1Relaxation)
            >>> info = registry.get_model_info('t1_relaxation')
            >>> print(info['class'])
            'T1Relaxation'
        """
        noise_type = noise_type.lower()
        
        if noise_type not in self._models:
            return None
        
        model_class = self._models[noise_type]
        return {
            'type': noise_type,
            'class': model_class.__name__,
            'module': model_class.__module__,
        }
    
    def clear(self) -> None:
        """
        Remove all registered noise models from the registry.
        
        This method is primarily useful for testing and cleanup.
        
        Example:
            >>> registry.register('t1_relaxation', T1Relaxation)
            >>> registry.clear()
            >>> registry.list_available()
            []
        """
        count = len(self._models)
        self._models.clear()
        logger.info(f"Cleared {count} noise models from registry")


# Global singleton registry instance
# This provides a convenient default registry for the application
_global_registry: Optional[NoiseRegistry] = None


def get_global_registry() -> NoiseRegistry:
    """
    Get the global singleton noise registry instance.
    
    This function provides access to a shared registry instance that can be
    used throughout the application. The registry is created on first access
    and reused for subsequent calls.
    
    Returns:
        NoiseRegistry: The global registry instance.
    
    Example:
        >>> from noise.noise_registry import get_global_registry
        >>> registry = get_global_registry()
        >>> registry.register('t1_relaxation', T1Relaxation)
        >>> 
        >>> # Later, in another module:
        >>> registry = get_global_registry()  # Same instance
        >>> registry.is_registered('t1_relaxation')
        True
    """
    global _global_registry
    if _global_registry is None:
        _global_registry = NoiseRegistry()
        logger.info("Created global NoiseRegistry instance")
    return _global_registry
