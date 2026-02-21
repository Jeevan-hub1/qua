"""
Demo: Configuration Import Functionality

This script demonstrates the configuration import functionality by loading
various JSON configurations and validating error handling for malformed inputs.
"""

import json
from models.quantum_state import QuantumState
from app.configuration import export_configuration, import_configuration, ConfigurationError
import numpy as np


def demo_import_valid_configuration():
    """Demo: Import a valid configuration."""
    print("=" * 70)
    print("Demo 1: Import Valid Configuration")
    print("=" * 70)
    
    config_json = """
    {
        "version": "1.0",
        "initial_state": {
            "type": "custom",
            "alpha": {"real": 0.707, "imag": 0.0},
            "beta": {"real": 0.707, "imag": 0.0}
        },
        "noise_parameters": {
            "T1": 50.0,
            "T2": 30.0,
            "depolarizing_rate": 0.01,
            "readout_error": 0.05
        },
        "simulation_settings": {
            "time_step": 0.1,
            "time_scale": 1.0,
            "max_time": 200.0
        }
    }
    """
    
    print("\nImporting configuration...")
    state, noise_params, sim_settings = import_configuration(config_json)
    
    print(f"\n✓ Successfully imported configuration!")
    print(f"\nQuantum State:")
    print(f"  α = {state.alpha:.6f}")
    print(f"  β = {state.beta:.6f}")
    print(f"  Coherence = {state.coherence:.4f}")
    
    print(f"\nNoise Parameters:")
    print(f"  T1 = {noise_params['T1']} μs")
    print(f"  T2 = {noise_params['T2']} μs")
    print(f"  Depolarizing rate = {noise_params['depolarizing_rate']}")
    print(f"  Readout error = {noise_params['readout_error']}")
    
    print(f"\nSimulation Settings:")
    print(f"  Time step = {sim_settings['time_step']} μs")
    print(f"  Time scale = {sim_settings['time_scale']}×")
    print(f"  Max time = {sim_settings['max_time']} μs")
    print()


def demo_import_malformed_json():
    """Demo: Attempt to import malformed JSON."""
    print("=" * 70)
    print("Demo 2: Import Malformed JSON (Error Handling)")
    print("=" * 70)
    
    config_json = """
    {
        "version": "1.0",
        "initial_state": {
            "type": "custom",
            "alpha": {"real": 0.707, "imag": 0.0}
            # Missing comma - syntax error
            "beta": {"real": 0.707, "imag": 0.0}
        }
    }
    """
    
    print("\nAttempting to import malformed JSON...")
    try:
        state, noise_params, sim_settings = import_configuration(config_json)
        print("ERROR: Should have raised ConfigurationError!")
    except ConfigurationError as e:
        print(f"\n✓ Correctly caught error:")
        print(f"  {str(e)}")
    print()


def demo_import_missing_field():
    """Demo: Attempt to import configuration with missing field."""
    print("=" * 70)
    print("Demo 3: Import Configuration with Missing Field")
    print("=" * 70)
    
    config_json = """
    {
        "version": "1.0",
        "initial_state": {
            "type": "custom",
            "alpha": {"real": 0.707, "imag": 0.0},
            "beta": {"real": 0.707, "imag": 0.0}
        },
        "simulation_settings": {
            "time_step": 0.1,
            "time_scale": 1.0,
            "max_time": 200.0
        }
    }
    """
    
    print("\nAttempting to import configuration missing 'noise_parameters'...")
    try:
        state, noise_params, sim_settings = import_configuration(config_json)
        print("ERROR: Should have raised ConfigurationError!")
    except ConfigurationError as e:
        print(f"\n✓ Correctly caught error:")
        print(f"  {str(e)}")
    print()


def demo_import_invalid_values():
    """Demo: Attempt to import configuration with invalid values."""
    print("=" * 70)
    print("Demo 4: Import Configuration with Invalid T2 > 2*T1")
    print("=" * 70)
    
    config_json = """
    {
        "version": "1.0",
        "initial_state": {
            "type": "custom",
            "alpha": {"real": 0.707, "imag": 0.0},
            "beta": {"real": 0.707, "imag": 0.0}
        },
        "noise_parameters": {
            "T1": 10.0,
            "T2": 50.0,
            "depolarizing_rate": 0.01,
            "readout_error": 0.05
        },
        "simulation_settings": {
            "time_step": 0.1,
            "time_scale": 1.0,
            "max_time": 200.0
        }
    }
    """
    
    print("\nAttempting to import configuration with T2 > 2*T1...")
    try:
        state, noise_params, sim_settings = import_configuration(config_json)
        print("ERROR: Should have raised ConfigurationError!")
    except ConfigurationError as e:
        print(f"\n✓ Correctly caught error:")
        print(f"  {str(e)}")
    print()


def demo_round_trip_preservation():
    """Demo: Export and import round-trip preservation."""
    print("=" * 70)
    print("Demo 5: Round-Trip Preservation")
    print("=" * 70)
    
    # Create original configuration
    print("\nCreating original configuration...")
    original_state = QuantumState(
        alpha=0.6 + 0.2j,
        beta=0.7 + 0.3j,
        coherence=1.0,
        timestamp=0.0
    )
    original_state.normalize()
    
    original_noise = {
        'T1': 75.0,
        'T2': 40.0,
        'depolarizing_rate': 0.02,
        'readout_error': 0.03
    }
    
    original_sim = {
        'time_step': 0.05,
        'time_scale': 2.0,
        'max_time': 150.0
    }
    
    print(f"Original State: α = {original_state.alpha:.6f}, β = {original_state.beta:.6f}")
    
    # Export
    print("\nExporting configuration...")
    config_json = export_configuration(original_state, original_noise, original_sim)
    
    # Import
    print("Importing configuration...")
    restored_state, restored_noise, restored_sim = import_configuration(config_json)
    
    # Verify preservation
    print("\nVerifying round-trip preservation...")
    
    alpha_match = np.isclose(restored_state.alpha, original_state.alpha, atol=1e-10)
    beta_match = np.isclose(restored_state.beta, original_state.beta, atol=1e-10)
    
    print(f"  α preserved: {alpha_match} ✓" if alpha_match else f"  α preserved: {alpha_match} ✗")
    print(f"  β preserved: {beta_match} ✓" if beta_match else f"  β preserved: {beta_match} ✗")
    
    noise_match = all([
        restored_noise['T1'] == original_noise['T1'],
        restored_noise['T2'] == original_noise['T2'],
        restored_noise['depolarizing_rate'] == original_noise['depolarizing_rate'],
        restored_noise['readout_error'] == original_noise['readout_error']
    ])
    print(f"  Noise parameters preserved: {noise_match} ✓" if noise_match else f"  Noise parameters preserved: {noise_match} ✗")
    
    sim_match = all([
        restored_sim['time_step'] == original_sim['time_step'],
        restored_sim['time_scale'] == original_sim['time_scale'],
        restored_sim['max_time'] == original_sim['max_time']
    ])
    print(f"  Simulation settings preserved: {sim_match} ✓" if sim_match else f"  Simulation settings preserved: {sim_match} ✗")
    
    if alpha_match and beta_match and noise_match and sim_match:
        print("\n✓ Round-trip preservation successful!")
    else:
        print("\n✗ Round-trip preservation failed!")
    print()


def demo_import_from_file():
    """Demo: Import configuration from a file."""
    print("=" * 70)
    print("Demo 6: Import Configuration from File")
    print("=" * 70)
    
    # Create a sample configuration file
    filename = "sample_config.json"
    
    print(f"\nCreating sample configuration file: {filename}")
    
    sample_state = QuantumState(
        alpha=1.0 / np.sqrt(2),
        beta=1.0j / np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    
    sample_noise = {
        'T1': 100.0,
        'T2': 60.0,
        'depolarizing_rate': 0.005,
        'readout_error': 0.02
    }
    
    sample_sim = {
        'time_step': 0.1,
        'time_scale': 1.5,
        'max_time': 300.0
    }
    
    config_json = export_configuration(sample_state, sample_noise, sample_sim)
    
    # Write to file
    with open(filename, 'w') as f:
        f.write(config_json)
    
    print(f"✓ Configuration saved to {filename}")
    
    # Read from file
    print(f"\nReading configuration from {filename}...")
    with open(filename, 'r') as f:
        loaded_json = f.read()
    
    # Import
    print("Importing configuration...")
    state, noise_params, sim_settings = import_configuration(loaded_json)
    
    print(f"\n✓ Successfully imported from file!")
    print(f"\nQuantum State:")
    print(f"  α = {state.alpha:.6f}")
    print(f"  β = {state.beta:.6f}")
    
    # Clean up
    import os
    os.remove(filename)
    print(f"\n✓ Cleaned up {filename}")
    print()


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("Q-FRAG Configuration Import Demonstration")
    print("=" * 70 + "\n")
    
    demo_import_valid_configuration()
    demo_import_malformed_json()
    demo_import_missing_field()
    demo_import_invalid_values()
    demo_round_trip_preservation()
    demo_import_from_file()
    
    print("=" * 70)
    print("All demos completed successfully!")
    print("=" * 70)
