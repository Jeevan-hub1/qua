"""
Profiling Script for State Evolution Performance

This script profiles the /api/state/evolve endpoint to identify bottlenecks
and measure response times for optimization.
"""

import time
import numpy as np
from models.quantum_state import QuantumState
from app.time_evolution_engine import TimeEvolutionEngine
from noise.t1_relaxation import T1Relaxation
from noise.t2_dephasing import T2Dephasing
from noise.depolarizing_noise import DepolarizingNoise


def profile_state_evolution():
    """Profile the state evolution computation."""
    
    print("=" * 70)
    print("State Evolution Performance Profiling")
    print("=" * 70)
    
    # Test parameters
    num_iterations = 100
    num_steps_list = [1, 10, 50, 100]
    
    # Create initial state |+⟩
    state = QuantumState(
        alpha=1/np.sqrt(2),
        beta=1/np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    state.normalize()
    
    # Noise parameters
    noise_params = {
        'T1': 50.0,
        'T2': 30.0,
        'depolarizing_rate': 0.01
    }
    
    print(f"\nTest Configuration:")
    print(f"  Initial state: |+⟩")
    print(f"  T1: {noise_params['T1']} μs")
    print(f"  T2: {noise_params['T2']} μs")
    print(f"  Depolarizing rate: {noise_params['depolarizing_rate']}")
    print(f"  Iterations per test: {num_iterations}")
    
    # Test different numbers of evolution steps
    for num_steps in num_steps_list:
        print(f"\n{'-' * 70}")
        print(f"Testing with num_steps = {num_steps}")
        print(f"{'-' * 70}")
        
        # Profile without depolarizing noise
        print(f"\n  Without depolarizing noise:")
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        
        times = []
        for _ in range(num_iterations):
            test_state = state.copy()
            start = time.perf_counter()
            
            for _ in range(num_steps):
                test_state = engine.evolve(test_state, noise_params)
            
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to ms
        
        avg_time = np.mean(times)
        std_time = np.std(times)
        min_time = np.min(times)
        max_time = np.max(times)
        
        print(f"    Average: {avg_time:.3f} ms")
        print(f"    Std Dev: {std_time:.3f} ms")
        print(f"    Min: {min_time:.3f} ms")
        print(f"    Max: {max_time:.3f} ms")
        print(f"    Per step: {avg_time/num_steps:.3f} ms")
        
        # Profile with depolarizing noise
        print(f"\n  With depolarizing noise:")
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        engine.register_noise(DepolarizingNoise())
        
        times = []
        for _ in range(num_iterations):
            test_state = state.copy()
            start = time.perf_counter()
            
            for _ in range(num_steps):
                test_state = engine.evolve(test_state, noise_params)
            
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to ms
        
        avg_time = np.mean(times)
        std_time = np.std(times)
        min_time = np.min(times)
        max_time = np.max(times)
        
        print(f"    Average: {avg_time:.3f} ms")
        print(f"    Std Dev: {std_time:.3f} ms")
        print(f"    Min: {min_time:.3f} ms")
        print(f"    Max: {max_time:.3f} ms")
        print(f"    Per step: {avg_time/num_steps:.3f} ms")
    
    # Profile individual operations
    print(f"\n{'=' * 70}")
    print("Individual Operation Profiling")
    print(f"{'=' * 70}")
    
    # Profile state copy
    times = []
    for _ in range(1000):
        start = time.perf_counter()
        _ = state.copy()
        end = time.perf_counter()
        times.append((end - start) * 1000000)  # Convert to μs
    print(f"\nState copy: {np.mean(times):.2f} μs (avg)")
    
    # Profile normalize
    times = []
    for _ in range(1000):
        test_state = state.copy()
        start = time.perf_counter()
        test_state.normalize()
        end = time.perf_counter()
        times.append((end - start) * 1000000)  # Convert to μs
    print(f"State normalize: {np.mean(times):.2f} μs (avg)")
    
    # Profile to_bloch_vector
    times = []
    for _ in range(1000):
        start = time.perf_counter()
        _ = state.to_bloch_vector()
        end = time.perf_counter()
        times.append((end - start) * 1000000)  # Convert to μs
    print(f"to_bloch_vector: {np.mean(times):.2f} μs (avg)")
    
    # Profile T1 apply
    t1_model = T1Relaxation()
    times = []
    for _ in range(1000):
        test_state = state.copy()
        start = time.perf_counter()
        _ = t1_model.apply(test_state, 0.1, noise_params)
        end = time.perf_counter()
        times.append((end - start) * 1000000)  # Convert to μs
    print(f"T1 apply: {np.mean(times):.2f} μs (avg)")
    
    # Profile T2 apply
    t2_model = T2Dephasing()
    times = []
    for _ in range(1000):
        test_state = state.copy()
        start = time.perf_counter()
        _ = t2_model.apply(test_state, 0.1, noise_params)
        end = time.perf_counter()
        times.append((end - start) * 1000000)  # Convert to μs
    print(f"T2 apply: {np.mean(times):.2f} μs (avg)")
    
    # Profile Depolarizing apply
    depol_model = DepolarizingNoise()
    times = []
    for _ in range(1000):
        test_state = state.copy()
        start = time.perf_counter()
        _ = depol_model.apply(test_state, 0.1, noise_params)
        end = time.perf_counter()
        times.append((end - start) * 1000000)  # Convert to μs
    print(f"Depolarizing apply: {np.mean(times):.2f} μs (avg)")
    
    print(f"\n{'=' * 70}")
    print("Target: <50ms for single-qubit operations")
    print(f"{'=' * 70}\n")


if __name__ == "__main__":
    profile_state_evolution()
