import numpy as np
from models.quantum_state import QuantumState
from noise.t1_relaxation import T1Relaxation
from noise.t2_dephasing import T2Dephasing
from app.time_evolution_engine import TimeEvolutionEngine

print("=" * 60)
print("QUANTUM DECOHERENCE PHYSICS VALIDATION")
print("=" * 60)
print()

# Test 1: T1 relaxation should move |1⟩ toward |0⟩
print("Test 1: T1 Relaxation - |1⟩ should decay to |0⟩")
print("-" * 60)
state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0, timestamp=0.0)
t1_model = T1Relaxation()
params = {'T1': 50.0}

print(f"Initial: |alpha|² = {abs(state.alpha)**2:.4f}, |beta|² = {abs(state.beta)**2:.4f}")
print(f"         Bloch z = {state.to_bloch_vector()[2]:.4f} (should be -1.0)")

# Evolve for many steps
for i in range(1000):
    state = t1_model.apply(state, dt=0.1, params=params)

print(f"After 100μs: |alpha|² = {abs(state.alpha)**2:.4f}, |beta|² = {abs(state.beta)**2:.4f}")
print(f"            Bloch z = {state.to_bloch_vector()[2]:.4f} (should be closer to +1.0)")
print(f"Expected: |beta|² should decrease (T1 decay)")
print(f"Result: {'PASS' if abs(state.beta)**2 < 0.5 else 'FAIL'}")
print()

# Test 2: T2 dephasing should NOT change populations
print("Test 2: T2 Dephasing - populations should stay constant")
print("-" * 60)
state = QuantumState(alpha=1/np.sqrt(2), beta=1/np.sqrt(2), coherence=1.0, timestamp=0.0)
t2_model = T2Dephasing()
params = {'T2': 30.0}

initial_pop_0 = abs(state.alpha)**2
initial_pop_1 = abs(state.beta)**2
print(f"Initial: |alpha|² = {initial_pop_0:.4f}, |beta|² = {initial_pop_1:.4f}")
print(f"         coherence = {state.coherence:.4f}")

# Evolve for many steps
for i in range(1000):
    state = t2_model.apply(state, dt=0.1, params=params)

final_pop_0 = abs(state.alpha)**2
final_pop_1 = abs(state.beta)**2
print(f"After 100μs: |alpha|² = {final_pop_0:.4f}, |beta|² = {final_pop_1:.4f}")
print(f"            coherence = {state.coherence:.4f} (should decrease)")
print(f"Expected: Populations unchanged, coherence decreased")
pop_unchanged = np.allclose(initial_pop_0, final_pop_0, atol=0.01) and np.allclose(initial_pop_1, final_pop_1, atol=0.01)
coherence_decreased = state.coherence < 0.5
print(f"Result: {'PASS' if pop_unchanged and coherence_decreased else 'FAIL'}")
print()

# Test 3: T2 ≤ 2*T1 constraint
print("Test 3: T2 ≤ 2*T1 Constraint Enforcement")
print("-" * 60)
engine = TimeEvolutionEngine(dt=0.1)
engine.register_noise(T1Relaxation())
engine.register_noise(T2Dephasing())

state = QuantumState(alpha=1/np.sqrt(2), beta=1/np.sqrt(2), coherence=1.0, timestamp=0.0)

# Try with T2 > 2*T1 (should trigger warning and correction)
params_invalid = {'T1': 20.0, 'T2': 50.0}  # T2 > 2*T1
print(f"Testing with T1={params_invalid['T1']}μs, T2={params_invalid['T2']}μs")
print(f"T2 > 2*T1? {params_invalid['T2'] > 2*params_invalid['T1']}")

import warnings
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    state = engine.evolve(state, params_invalid)
    if len(w) > 0:
        print(f"Warning raised: YES (correct)")
        print(f"Message: {w[0].message}")
    else:
        print(f"Warning raised: NO (incorrect - should warn)")
print()

# Test 4: Coherence decay rate
print("Test 4: Coherence Decay Rate")
print("-" * 60)
state = QuantumState(alpha=1/np.sqrt(2), beta=1/np.sqrt(2), coherence=1.0, timestamp=0.0)
t2_model = T2Dephasing()
T2 = 30.0
params = {'T2': T2}

# Evolve for exactly T2 time
num_steps = int(T2 / 0.1)
for i in range(num_steps):
    state = t2_model.apply(state, dt=0.1, params=params)

expected_coherence = np.exp(-1)  # After time T2, coherence should be e^(-1) ≈ 0.368
print(f"After T2={T2}μs:")
print(f"  Actual coherence: {state.coherence:.4f}")
print(f"  Expected coherence: {expected_coherence:.4f} (e^(-1))")
print(f"  Difference: {abs(state.coherence - expected_coherence):.4f}")
print(f"Result: {'PASS' if abs(state.coherence - expected_coherence) < 0.05 else 'FAIL'}")
print()

print("=" * 60)
print("SUMMARY")
print("=" * 60)
print("All basic quantum mechanics tests completed.")
print("Check for PASS/FAIL status above.")
