"""
Demo script for the Noise Model Registry

This script demonstrates how to use the NoiseRegistry for plugin management
in the Q-FRAG quantum fragility simulator. It shows:
1. Programmatic registration of noise models
2. Loading noise models from configuration files
3. Creating and using noise model instances
4. Querying available noise models

Run this script from the backend directory:
    python demo_noise_registry.py
"""

from noise.noise_registry import NoiseRegistry, get_global_registry
from noise.noise_model import NoiseModel
from models.quantum_state import QuantumState
import numpy as np


# Example: Create a simple custom noise model
class ExampleNoiseModel(NoiseModel):
    """
    Example custom noise model that slightly reduces coherence.
    
    This demonstrates how easy it is to create new noise models
    that plug into the registry system.
    """
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """Apply a simple coherence reduction."""
        new_state = state.copy()
        
        # Simple exponential coherence decay
        decay_rate = params.get('decay_rate', 0.01)
        new_state.coherence *= np.exp(-decay_rate * dt)
        
        return new_state


def demo_programmatic_registration():
    """Demonstrate programmatic registration of noise models."""
    print("=" * 70)
    print("DEMO 1: Programmatic Registration")
    print("=" * 70)
    
    # Create a new registry
    registry = NoiseRegistry()
    
    # Register our custom noise model
    registry.register('example_noise', ExampleNoiseModel)
    
    print(f"Registered noise models: {registry.list_available()}")
    
    # Create an instance
    noise_model = registry.create('example_noise')
    print(f"Created instance: {type(noise_model).__name__}")
    
    # Use the noise model
    state = QuantumState(
        alpha=1/np.sqrt(2),
        beta=1/np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    print(f"\nInitial state coherence: {state.coherence:.4f}")
    
    # Apply noise
    params = {'decay_rate': 0.1}
    new_state = noise_model.apply(state, dt=1.0, params=params)
    print(f"After noise application: {new_state.coherence:.4f}")
    
    print()


def demo_config_loading():
    """Demonstrate loading noise models from configuration file."""
    print("=" * 70)
    print("DEMO 2: Configuration File Loading")
    print("=" * 70)
    
    # Create a new registry
    registry = NoiseRegistry()
    
    # Try to load from the configuration file
    config_path = 'noise/noise_config.json'
    
    try:
        print(f"Loading configuration from: {config_path}")
        registry.load_from_config(config_path)
        
        print(f"\nLoaded {len(registry.list_available())} noise models:")
        for noise_type in registry.list_available():
            info = registry.get_model_info(noise_type)
            print(f"  - {noise_type}: {info['class']} (from {info['module']})")
        
    except FileNotFoundError:
        print(f"Configuration file not found: {config_path}")
        print("Note: This is expected if noise model implementations don't exist yet.")
    except Exception as e:
        print(f"Error loading configuration: {e}")
        print("Note: This is expected if noise model classes haven't been implemented yet.")
    
    print()


def demo_global_registry():
    """Demonstrate using the global singleton registry."""
    print("=" * 70)
    print("DEMO 3: Global Singleton Registry")
    print("=" * 70)
    
    # Get the global registry
    registry = get_global_registry()
    
    # Register a model
    registry.register('global_example', ExampleNoiseModel)
    
    print(f"Registered in global registry: {registry.list_available()}")
    
    # Access from another part of the code (simulated)
    another_reference = get_global_registry()
    print(f"Same instance? {registry is another_reference}")
    print(f"Still registered? {another_reference.is_registered('global_example')}")
    
    # Clean up
    registry.unregister('global_example')
    
    print()


def demo_model_info():
    """Demonstrate querying model information."""
    print("=" * 70)
    print("DEMO 4: Querying Model Information")
    print("=" * 70)
    
    registry = NoiseRegistry()
    registry.register('example_noise', ExampleNoiseModel)
    
    # Get detailed information
    info = registry.get_model_info('example_noise')
    
    print("Model Information:")
    print(f"  Type: {info['type']}")
    print(f"  Class: {info['class']}")
    print(f"  Module: {info['module']}")
    
    # Check registration status
    print(f"\nIs 'example_noise' registered? {registry.is_registered('example_noise')}")
    print(f"Is 'unknown_noise' registered? {registry.is_registered('unknown_noise')}")
    
    print()


def demo_error_handling():
    """Demonstrate error handling."""
    print("=" * 70)
    print("DEMO 5: Error Handling")
    print("=" * 70)
    
    registry = NoiseRegistry()
    
    # Try to create a non-existent model
    try:
        model = registry.create('nonexistent_model')
    except KeyError as e:
        print(f"Expected error when creating non-existent model:")
        print(f"  {e}")
    
    # Try to register an invalid class
    try:
        class NotANoiseModel:
            pass
        registry.register('invalid', NotANoiseModel)
    except TypeError as e:
        print(f"\nExpected error when registering invalid class:")
        print(f"  {e}")
    
    # Try to register with empty name
    try:
        registry.register('', ExampleNoiseModel)
    except ValueError as e:
        print(f"\nExpected error when registering with empty name:")
        print(f"  {e}")
    
    print()


def demo_use_case_simulation_engine():
    """Demonstrate a realistic use case: simulation engine setup."""
    print("=" * 70)
    print("DEMO 6: Realistic Use Case - Simulation Engine Setup")
    print("=" * 70)
    
    # Simulate how the simulation engine would use the registry
    print("Setting up simulation engine with noise models...")
    
    # Get the global registry
    registry = get_global_registry()
    
    # Register available noise models (in real code, this might be done at startup)
    registry.register('example_noise', ExampleNoiseModel)
    
    # User selects which noise models to use
    user_selected_noise = ['example_noise']
    
    # Create instances of selected noise models
    active_noise_models = []
    for noise_type in user_selected_noise:
        if registry.is_registered(noise_type):
            model = registry.create(noise_type)
            active_noise_models.append(model)
            print(f"  Activated: {noise_type}")
        else:
            print(f"  Warning: {noise_type} not available")
    
    print(f"\nSimulation engine ready with {len(active_noise_models)} noise model(s)")
    
    # Simulate applying noise
    state = QuantumState(
        alpha=1/np.sqrt(2),
        beta=1/np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    
    print(f"Initial coherence: {state.coherence:.4f}")
    
    # Apply each noise model
    for model in active_noise_models:
        state = model.apply(state, dt=0.5, params={'decay_rate': 0.05})
    
    print(f"Final coherence after noise: {state.coherence:.4f}")
    
    # Clean up
    registry.unregister('example_noise')
    
    print()


def main():
    """Run all demonstrations."""
    print("\n")
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 15 + "NOISE MODEL REGISTRY DEMONSTRATION" + " " * 19 + "║")
    print("║" + " " * 15 + "Q-FRAG Quantum Fragility Simulator" + " " * 19 + "║")
    print("╚" + "═" * 68 + "╝")
    print("\n")
    
    demo_programmatic_registration()
    demo_config_loading()
    demo_global_registry()
    demo_model_info()
    demo_error_handling()
    demo_use_case_simulation_engine()
    
    print("=" * 70)
    print("All demonstrations completed successfully!")
    print("=" * 70)
    print("\nKey Takeaways:")
    print("  1. NoiseRegistry provides centralized plugin management")
    print("  2. Models can be registered programmatically or via config files")
    print("  3. The global registry singleton simplifies application-wide access")
    print("  4. The registry validates inputs and provides clear error messages")
    print("  5. New noise models can be added without modifying core code")
    print()


if __name__ == '__main__':
    main()
