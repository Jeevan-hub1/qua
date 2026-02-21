"""
Demo script for TimeEvolutionEngine.

This script demonstrates the time evolution engine's ability to orchestrate
multiple noise models and evolve quantum states over time.
"""

import numpy as np
from app.time_evolution_engine import TimeEvolutionEngine
from models.quantum_state import QuantumState
from noise.t1_relaxation import T1Relaxation
from noise.t2_dephasing import T2Dephasing
from noise.depolarizing_noise import DepolarizingNoise


def print_state_info(state: QuantumState, label: str = "State"):
    """Print detailed information about a quantum state."""
    print(f"\n{label}:")
    print(f"  α = {state.alpha:.4f}")
    print(f"  β = {state.beta:.4f}")
    print(f"  |α|² = {abs(state.alpha)**2:.4f}")
    print(f"  |β|² = {abs(state.beta)**2:.4f}")
    print(f"  Coherence = {state.coherence:.4f}")
    print(f"  Timestamp = {state.timestamp:.2f} μs")
    
    x, y, z = state.to_bloch_vector()
    print(f"  Bloch coords: ({x:.4f}, {y:.4f}, {z:.4f})")
    print(f"  Bloch radius: {np.sqrt(x**2 + y**2 + z**2):.4f}")


def demo_basic_evolution():
    """Demonstrate basic time evolution with no noise."""
    print("=" * 70)
    print("DEMO 1: Basic Evolution (No Noise)")
    print("=" * 70)
    
    # Create engine with no noise models
    engine = TimeEvolutionEngine(dt=0.1)
    
    # Create |+⟩ state
    state = QuantumState(
        alpha=1/np.sqrt(2),
        beta=1/np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    state.normalize()
    
    print_state_info(state, "Initial |+⟩ state")
    
    # Evolve for 10 steps
    for _ in range(10):
        state = engine.evolve(state, {})
    
    print_state_info(state, "After 10 steps (1.0 μs)")
    print("\nNote: State unchanged except timestamp (no noise registered)")


def demo_t1_relaxation():
    """Demonstrate T1 relaxation from excited state."""
    print("\n" + "=" * 70)
    print("DEMO 2: T1 Relaxation (Energy Decay)")
    print("=" * 70)
    
    # Create engine with T1 relaxation
    engine = TimeEvolutionEngine(dt=0.1)
    engine.register_noise(T1Relaxation())
    
    # Create excited state |1⟩
    state = QuantumState(
        alpha=0.0,
        beta=1.0,
        coherence=1.0,
        timestamp=0.0
    )
    state.normalize()
    
    print_state_info(state, "Initial |1⟩ state (excited)")
    
    # Define noise parameters
    params = {'T1': 50.0}  # 50 μs relaxation time
    
    # Evolve for 500 steps (50 μs = 1 × T1)
    print("\nEvolving for 50 μs (1 × T1)...")
    for _ in range(500):
        state = engine.evolve(state, params)
    
    print_state_info(state, "After 50 μs (1 × T1)")
    print(f"\nExpected |β|² ≈ 0.37 (1/e), Actual |β|² = {abs(state.beta)**2:.4f}")


def demo_t2_dephasing():
    """Demonstrate T2 dephasing of superposition state."""
    print("\n" + "=" * 70)
    print("DEMO 3: T2 Dephasing (Phase Coherence Loss)")
    print("=" * 70)
    
    # Create engine with T2 dephasing
    engine = TimeEvolutionEngine(dt=0.1)
    engine.register_noise(T2Dephasing())
    
    # Create |+⟩ state (superposition)
    state = QuantumState(
        alpha=1/np.sqrt(2),
        beta=1/np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    state.normalize()
    
    print_state_info(state, "Initial |+⟩ state (superposition)")
    
    # Define noise parameters
    params = {'T2': 30.0}  # 30 μs dephasing time
    
    # Evolve for 300 steps (30 μs = 1 × T2)
    print("\nEvolving for 30 μs (1 × T2)...")
    for _ in range(300):
        state = engine.evolve(state, params)
    
    print_state_info(state, "After 30 μs (1 × T2)")
    print(f"\nExpected coherence ≈ 0.37 (1/e), Actual coherence = {state.coherence:.4f}")


def demo_combined_noise():
    """Demonstrate combined T1 and T2 noise."""
    print("\n" + "=" * 70)
    print("DEMO 4: Combined T1 + T2 Noise")
    print("=" * 70)
    
    # Create engine with both T1 and T2
    engine = TimeEvolutionEngine(dt=0.1)
    engine.register_noise(T1Relaxation())
    engine.register_noise(T2Dephasing())
    
    # Create |+⟩ state
    state = QuantumState(
        alpha=1/np.sqrt(2),
        beta=1/np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    state.normalize()
    
    print_state_info(state, "Initial |+⟩ state")
    
    # Define noise parameters (T2 < 2*T1 constraint satisfied)
    params = {'T1': 50.0, 'T2': 30.0}
    
    # Evolve for 500 steps (50 μs)
    print("\nEvolving for 50 μs with T1=50μs, T2=30μs...")
    for _ in range(500):
        state = engine.evolve(state, params)
    
    print_state_info(state, "After 50 μs")
    print("\nNote: Both energy decay and dephasing affect the state")


def demo_t2_constraint_violation():
    """Demonstrate T2 <= 2*T1 constraint enforcement."""
    print("\n" + "=" * 70)
    print("DEMO 5: T2 <= 2*T1 Constraint Enforcement")
    print("=" * 70)
    
    # Create engine with both T1 and T2
    engine = TimeEvolutionEngine(dt=0.1)
    engine.register_noise(T1Relaxation())
    engine.register_noise(T2Dephasing())
    
    # Create |+⟩ state
    state = QuantumState(
        alpha=1/np.sqrt(2),
        beta=1/np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    state.normalize()
    
    print_state_info(state, "Initial |+⟩ state")
    
    # Define invalid parameters: T2 > 2*T1
    params = {'T1': 50.0, 'T2': 150.0}  # T2 = 150 > 2*50 = 100
    
    print(f"\nAttempting evolution with T1={params['T1']}μs, T2={params['T2']}μs")
    print(f"Constraint violation: T2 ({params['T2']}) > 2*T1 ({2*params['T1']})")
    print("\nEngine will automatically correct T2 to 2*T1 = 100μs")
    
    # This will trigger a warning
    import warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        state = engine.evolve(state, params)
        
        if w:
            print(f"\nWarning issued: {w[0].message}")
    
    print_state_info(state, "After 1 step with corrected parameters")


def demo_multiple_noise_sources():
    """Demonstrate evolution with all noise types."""
    print("\n" + "=" * 70)
    print("DEMO 6: Multiple Noise Sources (T1 + T2 + Depolarizing)")
    print("=" * 70)
    
    # Create engine with all noise types
    engine = TimeEvolutionEngine(dt=0.1)
    engine.register_noise(T1Relaxation())
    engine.register_noise(T2Dephasing())
    engine.register_noise(DepolarizingNoise())
    
    print(f"Engine: {engine}")
    
    # Create |+⟩ state
    state = QuantumState(
        alpha=1/np.sqrt(2),
        beta=1/np.sqrt(2),
        coherence=1.0,
        timestamp=0.0
    )
    state.normalize()
    
    print_state_info(state, "Initial |+⟩ state")
    
    # Define all noise parameters
    params = {
        'T1': 50.0,
        'T2': 30.0,
        'depolarizing_rate': 0.01  # 1% error per time step
    }
    
    print(f"\nNoise parameters:")
    print(f"  T1 = {params['T1']} μs")
    print(f"  T2 = {params['T2']} μs")
    print(f"  Depolarizing rate = {params['depolarizing_rate']*100}% per step")
    
    # Evolve for 200 steps (20 μs)
    print("\nEvolving for 20 μs...")
    for _ in range(200):
        state = engine.evolve(state, params)
    
    print_state_info(state, "After 20 μs")
    print("\nNote: All three noise sources contribute to decoherence")


def main():
    """Run all demos."""
    print("\n" + "=" * 70)
    print("TIME EVOLUTION ENGINE DEMONSTRATION")
    print("=" * 70)
    print("\nThis demo shows the TimeEvolutionEngine orchestrating multiple")
    print("noise models to simulate quantum state decoherence over time.")
    
    demo_basic_evolution()
    demo_t1_relaxation()
    demo_t2_dephasing()
    demo_combined_noise()
    demo_t2_constraint_violation()
    demo_multiple_noise_sources()
    
    print("\n" + "=" * 70)
    print("DEMO COMPLETE")
    print("=" * 70)
    print("\nKey Takeaways:")
    print("  1. TimeEvolutionEngine orchestrates multiple noise models")
    print("  2. Noise models are applied sequentially each time step")
    print("  3. T2 <= 2*T1 constraint is automatically enforced")
    print("  4. State normalization is maintained throughout evolution")
    print("  5. Timestamp tracks simulation time progression")


if __name__ == "__main__":
    main()
