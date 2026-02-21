# Noise Model Registry

The Noise Model Registry provides a plugin architecture for managing quantum noise models in the Q-FRAG simulator. It enables dynamic registration, discovery, and instantiation of noise models without modifying core simulation code.

## Overview

The registry pattern decouples the simulation engine from specific noise implementations, supporting the extensibility architecture outlined in **Requirement 15.1** and **Requirement 15.4**.

### Key Features

- **Centralized Management**: Single point of control for all noise models
- **Dynamic Registration**: Add new noise models at runtime without code changes
- **Configuration-Driven**: Load noise models from JSON configuration files
- **Type Safety**: Validates that registered classes implement the NoiseModel interface
- **Global Singleton**: Convenient application-wide access via `get_global_registry()`
- **Error Handling**: Clear validation and error messages for invalid inputs

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Simulation Engine                        │
│                                                             │
│  Uses registry to instantiate noise models dynamically     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   NoiseRegistry                             │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Registration Mechanism                              │  │
│  │  - register(type, class)                             │  │
│  │  - unregister(type)                                  │  │
│  │  - is_registered(type)                               │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Configuration Loading                               │  │
│  │  - load_from_config(path)                            │  │
│  │  - Reads JSON configuration                          │  │
│  │  - Dynamically imports classes                       │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Model Instantiation                                 │  │
│  │  - create(type) -> NoiseModel                        │  │
│  │  - Returns new instance each time                    │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                  Noise Model Plugins                        │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ T1Relaxation │  │ T2Dephasing  │  │ Depolarizing │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                             │
│  All implement NoiseModel.apply(state, dt, params)         │
└─────────────────────────────────────────────────────────────┘
```

## Usage

### Programmatic Registration

```python
from noise.noise_registry import NoiseRegistry
from noise.t1_relaxation import T1Relaxation

# Create a registry
registry = NoiseRegistry()

# Register a noise model
registry.register('t1_relaxation', T1Relaxation)

# Check if registered
if registry.is_registered('t1_relaxation'):
    # Create an instance
    model = registry.create('t1_relaxation')
    
    # Use the model
    new_state = model.apply(state, dt=0.1, params={'T1': 50.0})
```

### Configuration File Loading

Create a JSON configuration file (`noise_config.json`):

```json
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
```

Load the configuration:

```python
from noise.noise_registry import NoiseRegistry

registry = NoiseRegistry()
registry.load_from_config('noise/noise_config.json')

# List available models
print(registry.list_available())
# Output: ['t1_relaxation', 't2_dephasing']

# Create instances
t1_model = registry.create('t1_relaxation')
t2_model = registry.create('t2_dephasing')
```

### Global Singleton Registry

For application-wide access, use the global registry:

```python
from noise.noise_registry import get_global_registry

# Get the global registry (same instance everywhere)
registry = get_global_registry()

# Register models
registry.register('t1_relaxation', T1Relaxation)

# Access from anywhere in the application
def some_other_function():
    registry = get_global_registry()
    model = registry.create('t1_relaxation')
```

### Querying Model Information

```python
# List all available models
available = registry.list_available()
print(f"Available models: {available}")

# Get detailed information
info = registry.get_model_info('t1_relaxation')
print(f"Type: {info['type']}")
print(f"Class: {info['class']}")
print(f"Module: {info['module']}")

# Check registration status
if registry.is_registered('t1_relaxation'):
    print("T1 relaxation is available")
```

## Configuration File Format

The configuration file must be valid JSON with the following structure:

```json
{
  "noise_models": [
    {
      "type": "unique_identifier",
      "class": "fully.qualified.ClassName",
      "enabled": true,
      "description": "Human-readable description",
      "parameters": {
        "param_name": {
          "type": "float",
          "unit": "microseconds",
          "range": [min, max],
          "default": value,
          "description": "Parameter description"
        }
      }
    }
  ],
  "metadata": {
    "version": "1.0",
    "description": "Configuration description"
  }
}
```

### Required Fields

- `type`: Unique identifier (lowercase with underscores)
- `class`: Fully qualified Python class name (e.g., `noise.t1_relaxation.T1Relaxation`)
- `enabled`: Boolean flag to enable/disable the model

### Optional Fields

- `description`: Human-readable description of the noise model
- `parameters`: Parameter specifications for UI generation and validation
- `metadata`: Configuration metadata (version, description, notes)

## Creating Custom Noise Models

To create a new noise model that works with the registry:

1. **Inherit from NoiseModel**:

```python
from noise.noise_model import NoiseModel
from models.quantum_state import QuantumState

class MyCustomNoise(NoiseModel):
    """Custom noise model implementation."""
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """
        Apply custom noise transformation.
        
        Args:
            state: Current quantum state
            dt: Time step in microseconds
            params: Noise parameters (e.g., {'strength': 0.1})
        
        Returns:
            Modified quantum state
        """
        new_state = state.copy()
        
        # Implement your noise transformation here
        strength = params.get('strength', 0.01)
        new_state.coherence *= (1 - strength * dt)
        
        return new_state
```

2. **Register with the registry**:

```python
from noise.noise_registry import get_global_registry

registry = get_global_registry()
registry.register('my_custom_noise', MyCustomNoise)
```

3. **Or add to configuration file**:

```json
{
  "noise_models": [
    {
      "type": "my_custom_noise",
      "class": "noise.my_custom_noise.MyCustomNoise",
      "enabled": true,
      "description": "My custom noise implementation"
    }
  ]
}
```

## API Reference

### NoiseRegistry

#### Methods

- **`register(noise_type: str, model_class: Type[NoiseModel]) -> None`**
  
  Register a noise model class with the registry.
  
  - `noise_type`: Unique identifier (lowercase with underscores)
  - `model_class`: Class that inherits from NoiseModel
  - Raises: `TypeError` if not a NoiseModel subclass, `ValueError` if invalid type

- **`unregister(noise_type: str) -> bool`**
  
  Remove a noise model from the registry.
  
  - Returns: `True` if removed, `False` if not registered

- **`is_registered(noise_type: str) -> bool`**
  
  Check if a noise model is registered.

- **`create(noise_type: str) -> NoiseModel`**
  
  Create a new instance of a registered noise model.
  
  - Raises: `KeyError` if not registered

- **`list_available() -> List[str]`**
  
  Get sorted list of all registered noise type identifiers.

- **`load_from_config(config_path: str) -> None`**
  
  Load noise model registrations from a JSON configuration file.
  
  - Raises: `FileNotFoundError`, `json.JSONDecodeError`, `ValueError`

- **`get_model_info(noise_type: str) -> Optional[Dict[str, str]]`**
  
  Get information about a registered noise model.
  
  - Returns: Dictionary with 'type', 'class', 'module' keys, or None

- **`clear() -> None`**
  
  Remove all registered noise models.

### Global Registry

- **`get_global_registry() -> NoiseRegistry`**
  
  Get the global singleton registry instance.

## Testing

Run the test suite:

```bash
cd backend
python -m pytest tests/test_noise_registry.py -v
```

Run the demonstration script:

```bash
cd backend
python demo_noise_registry.py
```

## Extension Points

The registry architecture supports future extensions:

1. **New Noise Models**: Add new noise implementations without modifying core code
2. **Parameter Validation**: Extend configuration format to include parameter constraints
3. **UI Generation**: Use parameter metadata to automatically generate control interfaces
4. **Versioning**: Support multiple versions of the same noise model
5. **Dependencies**: Add dependency resolution for noise models that require other models

## Requirements Satisfied

- **Requirement 15.1**: Plugin architecture for noise models ✓
- **Requirement 15.4**: Configuration files for available noise types ✓

## See Also

- `noise_model.py`: Abstract base class for noise models
- `noise_config.json`: Default noise model configuration
- `demo_noise_registry.py`: Demonstration script with examples
- `tests/test_noise_registry.py`: Comprehensive test suite
