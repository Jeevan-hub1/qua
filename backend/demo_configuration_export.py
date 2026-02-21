"""
Demo: Configuration Export Functionality

This script demonstrates the configuration export functionality by creating
various quantum states and exporting their configurations to JSON format.
"""

import json
from models.quantum_state import QuantumState
from app.configuration import export_configuration
import numpy as np


def demo_export_ground_state():
    """Demo: Export ground state |0⟩ configuration."""
    print("=" * 70)
    print("Demo 1: Export Ground State |0⟩")
    print("=" * 70)
    
    # Create ground state
    state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0, timestamp=0.0)
    
    # Define noise parameters
    noise_params = {
        'T1': 100.0,
        'T2': 50.0,
        'depolarizing_rate': 0.0,
        'readout_error': 0.0
    }
    
    # Define simulation settings
    simulation_settings = {
        'time_step': 0.1,
        'time_scale': 1.0,
        'max_time': 100.0
    }
    
    # Export configuration
    config_json = export_configuration(state, noise_params, simulation_settings)
    
    print("\nExported Configuration:")
    print(config_json)
    print()


def demo_export_superposition_state():
    """Demo: Export superposition state |+⟩ configuration."""
    print("=" * 70)
    print("Demo 2: Export Superposition State |+⟩")
    print("=" * 70)
    
    # Create |+⟩ state
    state = QuantumState(
        alpha=1.0 / np.sqrt(2),
        beta=1.0 / np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    
    # Define noise parameters with all noise sources active
    noise_params = {
        'T1': 50.0,
        'T2': 30.0,
        'depolarizing_rate': 0.01,
        'readout_error': 0.05
    }
    
    # Define simulation settings
    simulation_settings = {
        'time_step': 0.1,
        'time_scale': 1.0,
        'max_time': 200.0
    }
    
    # Export configuration
    config_json = export_configuration(state, noise_params, simulation_settings)
    
    print("\nExported Configuration:")
    print(config_json)
    print()


def demo_export_complex_state():
    """Demo: Export complex state with imaginary components."""
    print("=" * 70)
    print("Demo 3: Export Complex State with Imaginary Components")
    print("=" * 70)
    
    # Create state with complex beta: |ψ⟩ = (1/√2)|0⟩ + (i/√2)|1⟩
    state = QuantumState(
        alpha=1.0 / np.sqrt(2),
        beta=1.0j / np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    
    print(f"State: α = {state.alpha}, β = {state.beta}")
    
    # Define noise parameters
    noise_params = {
        'T1': 75.0,
        'T2': 40.0,
        'depolarizing_rate': 0.02,
        'readout_error': 0.03
    }
    
    # Define simulation settings
    simulation_settings = {
        'time_step': 0.05,
        'time_scale': 2.0,
        'max_time': 150.0
    }
    
    # Export configuration
    config_json = export_configuration(state, noise_params, simulation_settings)
    
    print("\nExported Configuration:")
    print(config_json)
    print()


def demo_verify_json_structure():
    """Demo: Verify exported JSON has all required fields."""
    print("=" * 70)
    print("Demo 4: Verify JSON Structure")
    print("=" * 70)
    
    # Create a simple state
    state = QuantumState(alpha=0.6, beta=0.8, coherence=1.0, timestamp=0.0)
    state.normalize()
    
    noise_params = {
        'T1': 50.0,
        'T2': 30.0,
        'depolarizing_rate': 0.01,
        'readout_error': 0.05
    }
    
    simulation_settings = {
        'time_step': 0.1,
        'time_scale': 1.0,
        'max_time': 200.0
    }
    
    # Export and parse
    config_json = export_configuration(state, noise_params, simulation_settings)
    config = json.loads(config_json)
    
    print("\nVerifying JSON structure...")
    print(f"✓ version: {config['version']}")
    print(f"✓ initial_state.type: {config['initial_state']['type']}")
    print(f"✓ initial_state.alpha: real={config['initial_state']['alpha']['real']:.4f}, "
          f"imag={config['initial_state']['alpha']['imag']:.4f}")
    print(f"✓ initial_state.beta: real={config['initial_state']['beta']['real']:.4f}, "
          f"imag={config['initial_state']['beta']['imag']:.4f}")
    print(f"✓ noise_parameters.T1: {config['noise_parameters']['T1']}")
    print(f"✓ noise_parameters.T2: {config['noise_parameters']['T2']}")
    print(f"✓ noise_parameters.depolarizing_rate: {config['noise_parameters']['depolarizing_rate']}")
    print(f"✓ noise_parameters.readout_error: {config['noise_parameters']['readout_error']}")
    print(f"✓ simulation_settings.time_step: {config['simulation_settings']['time_step']}")
    print(f"✓ simulation_settings.time_scale: {config['simulation_settings']['time_scale']}")
    print(f"✓ simulation_settings.max_time: {config['simulation_settings']['max_time']}")
    print("\nAll required fields present! ✓")
    print()


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("Q-FRAG Configuration Export Demonstration")
    print("=" * 70 + "\n")
    
    demo_export_ground_state()
    demo_export_superposition_state()
    demo_export_complex_state()
    demo_verify_json_structure()
    
    print("=" * 70)
    print("All demos completed successfully!")
    print("=" * 70)
