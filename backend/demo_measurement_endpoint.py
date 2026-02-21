"""
Demo script for the measurement endpoint.

This script demonstrates the full workflow:
1. Initialize a quantum state
2. Evolve it under noise
3. Measure the final state with readout error
"""

import sys
import os
import importlib.util
import json

# Import the Flask app
parent_dir = os.path.dirname(__file__)
sys.path.insert(0, parent_dir)

spec = importlib.util.spec_from_file_location("app_module", os.path.join(parent_dir, "app.py"))
app_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app_module)


def demo_measurement_workflow():
    """Demonstrate the complete measurement workflow."""
    print("=" * 70)
    print("Q-FRAG Measurement Endpoint Demo")
    print("=" * 70)
    
    with app_module.app.test_client() as client:
        # Step 1: Initialize a |+⟩ state (equal superposition)
        print("\n1. Initializing |+⟩ state (equal superposition)...")
        init_response = client.post(
            '/api/state/initialize',
            data=json.dumps({'state_type': '|+>'}),
            content_type='application/json'
        )
        
        if init_response.status_code != 200:
            print(f"Error: {init_response.get_json()}")
            return
        
        init_data = init_response.get_json()
        state = init_data['state']
        bloch = init_data['bloch_coords']
        
        print(f"   Initial state: α={state['alpha']['real']:.3f}, β={state['beta']['real']:.3f}")
        print(f"   Bloch coords: x={bloch['x']:.3f}, y={bloch['y']:.3f}, z={bloch['z']:.3f}")
        print(f"   Coherence: {state['coherence']:.3f}")
        
        # Step 2: Evolve under T1 and T2 noise
        print("\n2. Evolving state under T1=50μs and T2=30μs noise for 50 steps...")
        evolve_response = client.post(
            '/api/state/evolve',
            data=json.dumps({
                'current_state': state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0,
                    'depolarizing_rate': 0.01
                },
                'num_steps': 50
            }),
            content_type='application/json'
        )
        
        if evolve_response.status_code != 200:
            print(f"Error: {evolve_response.get_json()}")
            return
        
        evolve_data = evolve_response.get_json()
        evolved_state = evolve_data['final_state']
        evolved_bloch = evolve_data['bloch_coords']
        
        print(f"   Final state: α={evolved_state['alpha']['real']:.3f}, β={evolved_state['beta']['real']:.3f}")
        print(f"   Bloch coords: x={evolved_bloch['x']:.3f}, y={evolved_bloch['y']:.3f}, z={evolved_bloch['z']:.3f}")
        print(f"   Coherence: {evolved_state['coherence']:.3f}")
        print(f"   Time: {evolved_state['timestamp']:.2f}μs")
        print(f"   Computation time: {evolve_data['computation_time_ms']:.2f}ms")
        
        # Step 3: Measure the evolved state without readout error
        print("\n3. Measuring evolved state (1000 shots, no readout error)...")
        measure_response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': evolved_state,
                'num_shots': 1000
            }),
            content_type='application/json'
        )
        
        if measure_response.status_code != 200:
            print(f"Error: {measure_response.get_json()}")
            return
        
        measure_data = measure_response.get_json()
        
        print(f"   Outcomes: |0⟩={measure_data['outcomes']['0']}, |1⟩={measure_data['outcomes']['1']}")
        print(f"   Probabilities: P(0)={measure_data['probabilities']['0']:.3f}, P(1)={measure_data['probabilities']['1']:.3f}")
        
        # Step 4: Measure with readout error
        print("\n4. Measuring evolved state (1000 shots, 5% readout error)...")
        measure_error_response = client.post(
            '/api/state/measure',
            data=json.dumps({
                'state': evolved_state,
                'readout_error': 0.05,
                'num_shots': 1000
            }),
            content_type='application/json'
        )
        
        if measure_error_response.status_code != 200:
            print(f"Error: {measure_error_response.get_json()}")
            return
        
        measure_error_data = measure_error_response.get_json()
        
        print(f"   Outcomes: |0⟩={measure_error_data['outcomes']['0']}, |1⟩={measure_error_data['outcomes']['1']}")
        print(f"   Probabilities: P(0)={measure_error_data['probabilities']['0']:.3f}, P(1)={measure_error_data['probabilities']['1']:.3f}")
        print(f"   Readout error: {measure_error_data['readout_error']:.2%}")
        
        # Step 5: Compare ideal vs noisy measurements
        print("\n5. Comparison:")
        print(f"   Without readout error: {measure_data['outcomes']}")
        print(f"   With 5% readout error: {measure_error_data['outcomes']}")
        
        diff_0 = abs(measure_data['outcomes']['0'] - measure_error_data['outcomes']['0'])
        diff_1 = abs(measure_data['outcomes']['1'] - measure_error_data['outcomes']['1'])
        print(f"   Difference: |0⟩ differs by {diff_0}, |1⟩ differs by {diff_1}")
        
    print("\n" + "=" * 70)
    print("Demo completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    demo_measurement_workflow()
