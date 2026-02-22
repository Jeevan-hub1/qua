import numpy as np
from models.quantum_state import QuantumState
from noise.t1_relaxation import T1Relaxation
from noise.t2_dephasing import T2Dephasing

print("=" * 60)
print("STOCHASTIC BEHAVIOR VALIDATION")
print("=" * 60)
print()

# Test 1: T1 relaxation should have random transitions
print("Test 1: T1 Relaxation Stochasticity")
print("-" * 60)
print("Running 10 independent evolutions of |1⟩ state with T1=50μs, dt=0.1μs")
print("Each should show different decay patterns due to randomness")
print()

t1_model = T1Relaxation()
params = {'T1': 50.0}
results = []

for trial in range(10):
    state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0, timestamp=0.0)
    
    # Evolve for 10 steps
    for step in range(10):
        state = t1_model.apply(state, dt=0.1, params=params)
    
    pop_1 = abs(state.beta)**2
    results.append(pop_1)
    print(f"  Trial {trial+1}: |beta|² = {pop_1:.6f}")

# Check if results vary (stochastic)
results_array = np.array(results)
std_dev = np.std(results_array)
mean_val = np.mean(results_array)

print()
print(f"Statistics:")
print(f"  Mean: {mean_val:.6f}")
print(f"  Std Dev: {std_dev:.6f}")
print(f"  Min: {np.min(results_array):.6f}")
print(f"  Max: {np.max(results_array):.6f}")
print(f"  Range: {np.max(results_array) - np.min(results_array):.6f}")
print()
print(f"Stochastic? {std_dev > 0.001} (std dev > 0.001)")
print(f"Result: {'PASS - Shows random variation' if std_dev > 0.001 else 'FAIL - No variation (deterministic)'}")
print()

# Test 2: T2 dephasing should have random phase kicks
print("Test 2: T2 Dephasing Stochasticity")
print("-" * 60)
print("Running 10 independent evolutions of |+⟩ state with T2=30μs, dt=0.1μs")
print("Phase of beta should vary randomly")
print()

t2_model = T2Dephasing()
params = {'T2': 30.0}
phases = []

for trial in range(10):
    state = QuantumState(alpha=1/np.sqrt(2), beta=1/np.sqrt(2), coherence=1.0, timestamp=0.0)
    
    # Evolve for 10 steps
    for step in range(10):
        state = t2_model.apply(state, dt=0.1, params=params)
    
    phase = np.angle(state.beta)
    phases.append(phase)
    print(f"  Trial {trial+1}: phase(beta) = {phase:.6f} radians")

# Check if phases vary (stochastic)
phases_array = np.array(phases)
std_dev = np.std(phases_array)
mean_val = np.mean(phases_array)

print()
print(f"Statistics:")
print(f"  Mean: {mean_val:.6f} radians")
print(f"  Std Dev: {std_dev:.6f} radians")
print(f"  Min: {np.min(phases_array):.6f}")
print(f"  Max: {np.max(phases_array):.6f}")
print(f"  Range: {np.max(phases_array) - np.min(phases_array):.6f}")
print()
print(f"Stochastic? {std_dev > 0.01} (std dev > 0.01)")
print(f"Result: {'PASS - Shows random variation' if std_dev > 0.01 else 'FAIL - No variation (deterministic)'}")
print()

# Test 3: Multiple runs should give different trajectories
print("Test 3: Trajectory Divergence")
print("-" * 60)
print("Running 5 independent 100-step evolutions")
print("Final coherence values should differ due to accumulated randomness")
print()

from app.time_evolution_engine import TimeEvolutionEngine

engine = TimeEvolutionEngine(dt=0.1)
engine.register_noise(T1Relaxation())
engine.register_noise(T2Dephasing())

params = {'T1': 50.0, 'T2': 30.0}
final_coherences = []

for trial in range(5):
    state = QuantumState(alpha=1/np.sqrt(2), beta=1/np.sqrt(2), coherence=1.0, timestamp=0.0)
    
    # Evolve for 100 steps
    for step in range(100):
        state = engine.evolve(state, params)
    
    final_coherences.append(state.coherence)
    x, y, z = state.to_bloch_vector()
    print(f"  Trial {trial+1}: coherence = {state.coherence:.6f}, Bloch = ({x:.4f}, {y:.4f}, {z:.4f})")

coherences_array = np.array(final_coherences)
std_dev = np.std(coherences_array)
mean_val = np.mean(coherences_array)

print()
print(f"Statistics:")
print(f"  Mean coherence: {mean_val:.6f}")
print(f"  Std Dev: {std_dev:.6f}")
print(f"  Range: {np.max(coherences_array) - np.min(coherences_array):.6f}")
print()
print(f"Stochastic? {std_dev > 0.001} (std dev > 0.001)")
print(f"Result: {'PASS - Trajectories diverge' if std_dev > 0.001 else 'FAIL - Identical trajectories'}")
print()

print("=" * 60)
print("SUMMARY")
print("=" * 60)
print("Stochastic behavior validation completed.")
print("All noise models should show random variation.")
print("This is essential for realistic quantum simulation.")
