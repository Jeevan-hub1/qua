"""
Test script to verify optimization improvements.

This script compares the performance of the original implementation
with the optimized version to measure improvement.
"""

import time
import numpy as np
from models.quantum_state import QuantumState
from app.time_evolution_engine import TimeEvolutionEngine
from noise.t1_relaxation import T1Relaxation
from noise.t2_dephasing import T2Dephasing
from noise.depolarizing_noise import DepolarizingNoise
from app.state_initialization import initialize_state
from app.state_cache import get_cache_stats, clear_cache


def test_state_caching():
    """Test state initialization caching."""
    print("=" * 70)
    print("State Initialization Caching Test")
    print("=" * 70)
    
    # Clear cache to start fresh
    clear_cache()
    
    # Test common states
    state_types = ['|0>', '|1>', '|+>', '|->', '|0>', '|+>', '|1>']
    
    print("\nInitializing states (some repeated):")
    for state_type in state_types:
        start = time.perf_counter()
        state = initialize_state(state_type)
        end = time.perf_counter()
        print(f"  {state_type}: {(end - start) * 1000000:.2f} μs")
    
    # Get cache statistics
    stats = get_cache_stats()
    print(f"\nCache Statistics:")
    print(f"  Hits: {stats['hits']}")
    print(f"  Misses: {stats['misses']}")
    print(f"  Hit Rate: {stats['hit_rate']:.2%}")
    print(f"  Cache Size: {stats['size']}/{stats['max_size']}")
    
    # Test custom state caching
    print("\nCustom state caching test:")
    clear_cache()
    
    # Same custom state multiple times
    custom_params = {'theta': np.pi/2, 'phi': 0.0}
    
    times = []
    for i in range(10):
        start = time.perf_counter()
        state = initialize_state('custom', custom_params)
        end = time.perf_counter()
        times.append((end - start) * 1000000)
    
    print(f"  First call: {times[0]:.2f} μs")
    print(f"  Subsequent calls (avg): {np.mean(times[1:]):.2f} μs")
    print(f"  Speedup: {times[0] / np.mean(times[1:]):.1f}x")
    
    stats = get_cache_stats()
    print(f"  Cache hit rate: {stats['hit_rate']:.2%}")


def test_evolution_performance():
    """Test evolution performance with various configurations."""
    print("\n" + "=" * 70)
    print("Evolution Performance Test")
    print("=" * 70)
    
    # Create initial state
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
    
    # Test with different step counts
    for num_steps in [1, 10, 50, 100]:
        print(f"\nTesting {num_steps} evolution steps:")
        
        # Create engine
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        engine.register_noise(DepolarizingNoise())
        
        # Warm-up
        test_state = state.copy()
        for _ in range(num_steps):
            test_state = engine.evolve(test_state, noise_params)
        
        # Measure performance
        times = []
        for _ in range(100):
            test_state = state.copy()
            start = time.perf_counter()
            
            for _ in range(num_steps):
                test_state = engine.evolve(test_state, noise_params)
            
            end = time.perf_counter()
            times.append((end - start) * 1000)
        
        avg_time = np.mean(times)
        std_time = np.std(times)
        min_time = np.min(times)
        max_time = np.max(times)
        
        print(f"  Average: {avg_time:.3f} ms")
        print(f"  Std Dev: {std_time:.3f} ms")
        print(f"  Min: {min_time:.3f} ms")
        print(f"  Max: {max_time:.3f} ms")
        print(f"  Per step: {avg_time/num_steps:.3f} ms")
        
        # Check if we meet the <50ms target
        if avg_time < 50:
            print(f"  ✓ Meets <50ms target")
        else:
            print(f"  ✗ Exceeds 50ms target")


def test_api_simulation():
    """Simulate typical API request patterns."""
    print("\n" + "=" * 70)
    print("API Request Pattern Simulation")
    print("=" * 70)
    
    print("\nSimulating typical /api/state/evolve request:")
    print("  (10 evolution steps with trajectory)")
    
    # Create initial state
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
    
    # Create engine
    engine = TimeEvolutionEngine(dt=0.1)
    engine.register_noise(T1Relaxation())
    engine.register_noise(T2Dephasing())
    engine.register_noise(DepolarizingNoise())
    
    # Simulate API request with trajectory
    num_steps = 10
    times = []
    
    for _ in range(100):
        test_state = state.copy()
        trajectory = []
        
        start = time.perf_counter()
        
        # Add initial state to trajectory
        x, y, z = test_state.to_bloch_vector()
        trajectory.append({
            "time": test_state.timestamp,
            "bloch_coords": {"x": x, "y": y, "z": z},
            "coherence": test_state.coherence
        })
        
        # Evolve and build trajectory
        for _ in range(num_steps):
            test_state = engine.evolve(test_state, noise_params)
            x, y, z = test_state.to_bloch_vector()
            trajectory.append({
                "time": test_state.timestamp,
                "bloch_coords": {"x": x, "y": y, "z": z},
                "coherence": test_state.coherence
            })
        
        end = time.perf_counter()
        times.append((end - start) * 1000)
    
    avg_time = np.mean(times)
    print(f"\n  Average response time: {avg_time:.3f} ms")
    print(f"  Std Dev: {np.std(times):.3f} ms")
    print(f"  Min: {np.min(times):.3f} ms")
    print(f"  Max: {np.max(times):.3f} ms")
    
    if avg_time < 50:
        print(f"  ✓ Meets <50ms target for API response")
    else:
        print(f"  ✗ Exceeds 50ms target")


def main():
    """Run all optimization tests."""
    print("\n" + "=" * 70)
    print("Q-FRAG Backend Optimization Test Suite")
    print("=" * 70)
    print("\nTarget: <50ms response time for single-qubit operations")
    print("=" * 70)
    
    test_state_caching()
    test_evolution_performance()
    test_api_simulation()
    
    print("\n" + "=" * 70)
    print("Optimization Test Complete")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
