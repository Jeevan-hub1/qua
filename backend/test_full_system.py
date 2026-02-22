"""
Comprehensive Full System Test for Q-FRAG Quantum Simulator
Tests all components: quantum state, noise models, time evolution, and API
"""

import numpy as np
import json
from models.quantum_state import QuantumState
from noise.t1_relaxation import T1Relaxation
from noise.t2_dephasing import T2Dephasing
from noise.depolarizing_noise import DepolarizingNoise
from app.time_evolution_engine import TimeEvolutionEngine
from app.state_initialization import initialize_state

print("=" * 70)
print("Q-FRAG QUANTUM SIMULATOR - COMPREHENSIVE SYSTEM TEST")
print("=" * 70)
print()

test_results = []

# ============================================================================
# TEST 1: State Initialization
# ============================================================================
print("TEST 1: State Initialization")
print("-" * 70)

test_states = [
    ("|0>", (0, 0, 1)),
    ("|1>", (0, 0, -1)),
    ("|+>", (1, 0, 0)),
    ("|->", (-1, 0, 0)),
]

all_pass = True
for state_type, expected_bloch in test_states:
    state = initialize_state(state_type)
    x, y, z = state.to_bloch_vector()
    match = np.allclose([x, y, z], expected_bloch, atol=0.01)
    status = "✓ PASS" if match else "✗ FAIL"
    print(f"  {state_type:4s}: Bloch=({x:6.3f}, {y:6.3f}, {z:6.3f}) {status}")
    all_pass = all_pass and match

test_results.append(("State Initialization", all_pass))
print()

# ============================================================================
# TEST 2: Normalization Preservation
# ============================================================================
print("TEST 2: Normalization Preservation")
print("-" * 70)

engine = TimeEvolutionEngine(dt=0.1)
engine.register_noise(T1Relaxation())
engine.register_noise(T2Dephasing())

state = initialize_state("|+>")
params = {'T1': 50.0, 'T2': 30.0}

all_normalized = True
for i in range(100):
    state = engine.evolve(state, params)
    norm_sq = abs(state.alpha)**2 + abs(state.beta)**2
    if not np.isclose(norm_sq, 1.0, atol=1e-6):
        all_normalized = False
        print(f"  Step {i}: |α|² + |β|² = {norm_sq:.10f} ✗ FAIL")
        break

if all_normalized:
    print(f"  All 100 steps: |α|² + |β|² = 1.000000 ✓ PASS")

test_results.append(("Normalization Preservation", all_normalized))
print()

# ============================================================================
# TEST 3: T1 Relaxation Physics
# ============================================================================
print("TEST 3: T1 Relaxation Physics")
print("-" * 70)

# Test that |1⟩ decays toward |0⟩
state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0, timestamp=0.0)
t1_model = T1Relaxation()
params = {'T1': 10.0}

initial_z = state.to_bloch_vector()[2]
for i in range(500):  # 50 microseconds
    state = t1_model.apply(state, dt=0.1, params=params)

final_z = state.to_bloch_vector()[2]
z_increased = final_z > initial_z + 0.5  # Should move from -1 toward +1

print(f"  Initial Bloch z: {initial_z:.3f}")
print(f"  Final Bloch z:   {final_z:.3f}")
print(f"  z increased: {z_increased} {'✓ PASS' if z_increased else '✗ FAIL'}")

test_results.append(("T1 Relaxation Physics", z_increased))
print()

# ============================================================================
# TEST 4: T2 Dephasing Physics
# ============================================================================
print("TEST 4: T2 Dephasing Physics")
print("-" * 70)

# Test that populations stay constant but coherence decreases
state = initialize_state("|+>")
t2_model = T2Dephasing()
params = {'T2': 20.0}

initial_pop_0 = abs(state.alpha)**2
initial_pop_1 = abs(state.beta)**2
initial_coherence = state.coherence

for i in range(200):  # 20 microseconds
    state = t2_model.apply(state, dt=0.1, params=params)

final_pop_0 = abs(state.alpha)**2
final_pop_1 = abs(state.beta)**2
final_coherence = state.coherence

pop_preserved = (np.isclose(initial_pop_0, final_pop_0, atol=0.01) and 
                 np.isclose(initial_pop_1, final_pop_1, atol=0.01))
coherence_decreased = final_coherence < initial_coherence * 0.5

print(f"  Initial |α|²: {initial_pop_0:.4f}, Final |α|²: {final_pop_0:.4f}")
print(f"  Initial |β|²: {initial_pop_1:.4f}, Final |β|²: {final_pop_1:.4f}")
print(f"  Populations preserved: {pop_preserved} {'✓ PASS' if pop_preserved else '✗ FAIL'}")
print(f"  Initial coherence: {initial_coherence:.4f}, Final: {final_coherence:.4f}")
print(f"  Coherence decreased: {coherence_decreased} {'✓ PASS' if coherence_decreased else '✗ FAIL'}")

test_results.append(("T2 Dephasing Physics", pop_preserved and coherence_decreased))
print()

# ============================================================================
# TEST 5: T2 ≤ 2×T1 Constraint
# ============================================================================
print("TEST 5: T2 ≤ 2×T1 Constraint Enforcement")
print("-" * 70)

engine = TimeEvolutionEngine(dt=0.1)
engine.register_noise(T1Relaxation())
engine.register_noise(T2Dephasing())

state = initialize_state("|+>")
params_invalid = {'T1': 20.0, 'T2': 50.0}  # Violates constraint

import warnings
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    state = engine.evolve(state, params_invalid)
    constraint_enforced = len(w) > 0 and "T2" in str(w[0].message)

print(f"  T1 = {params_invalid['T1']}μs, T2 = {params_invalid['T2']}μs")
print(f"  Constraint violated: T2 > 2×T1")
print(f"  Warning raised: {constraint_enforced} {'✓ PASS' if constraint_enforced else '✗ FAIL'}")

test_results.append(("T2 ≤ 2×T1 Constraint", constraint_enforced))
print()

# ============================================================================
# TEST 6: Exponential Decay Rates
# ============================================================================
print("TEST 6: Exponential Decay Rates")
print("-" * 70)

# Test T2 coherence decay rate
state = initialize_state("|+>")
t2_model = T2Dephasing()
T2 = 30.0
params = {'T2': T2}

# Evolve for exactly T2 time
num_steps = int(T2 / 0.1)
for i in range(num_steps):
    state = t2_model.apply(state, dt=0.1, params=params)

expected_coherence = np.exp(-1)  # e^(-1) ≈ 0.368
actual_coherence = state.coherence
decay_correct = np.isclose(actual_coherence, expected_coherence, atol=0.05)

print(f"  After T2={T2}μs:")
print(f"  Expected coherence: {expected_coherence:.4f} (e^(-1))")
print(f"  Actual coherence:   {actual_coherence:.4f}")
print(f"  Difference: {abs(actual_coherence - expected_coherence):.4f}")
print(f"  Decay rate correct: {decay_correct} {'✓ PASS' if decay_correct else '✗ FAIL'}")

test_results.append(("Exponential Decay Rates", decay_correct))
print()

# ============================================================================
# TEST 7: Bloch Sphere Radius
# ============================================================================
print("TEST 7: Bloch Sphere Radius Constraints")
print("-" * 70)

# Pure states should have radius = 1
# Mixed states should have radius < 1

engine = TimeEvolutionEngine(dt=0.1)
engine.register_noise(T1Relaxation())
engine.register_noise(T2Dephasing())

state = initialize_state("|+>")
params = {'T1': 50.0, 'T2': 30.0}

# Initial pure state
x, y, z = state.to_bloch_vector()
initial_radius = np.sqrt(x**2 + y**2 + z**2)
pure_correct = np.isclose(initial_radius, 1.0, atol=0.01)

# Evolve to create mixed state
for i in range(100):
    state = engine.evolve(state, params)

x, y, z = state.to_bloch_vector()
final_radius = np.sqrt(x**2 + y**2 + z**2)
mixed_correct = final_radius < 0.95  # Should shrink

print(f"  Initial (pure) radius:  {initial_radius:.6f} {'✓' if pure_correct else '✗'}")
print(f"  Final (mixed) radius:   {final_radius:.6f} {'✓' if mixed_correct else '✗'}")
print(f"  Radius constraints: {'✓ PASS' if (pure_correct and mixed_correct) else '✗ FAIL'}")

test_results.append(("Bloch Sphere Radius", pure_correct and mixed_correct))
print()

# ============================================================================
# TEST 8: Depolarizing Noise
# ============================================================================
print("TEST 8: Depolarizing Noise")
print("-" * 70)

state = initialize_state("|0>")
depol_model = DepolarizingNoise()
params = {'depolarizing_rate': 0.1}  # 10% error rate

# Apply many times to see effect
changed = False
for i in range(100):
    new_state = depol_model.apply(state, dt=0.1, params=params)
    if not np.allclose(new_state.alpha, state.alpha) or not np.allclose(new_state.beta, state.beta):
        changed = True
        break
    state = new_state

print(f"  Depolarizing noise applied 100 times")
print(f"  State changed: {changed} {'✓ PASS' if changed else '✗ FAIL'}")

test_results.append(("Depolarizing Noise", changed))
print()

# ============================================================================
# TEST 9: Time Evolution Engine
# ============================================================================
print("TEST 9: Time Evolution Engine Integration")
print("-" * 70)

engine = TimeEvolutionEngine(dt=0.1)
engine.register_noise(T1Relaxation())
engine.register_noise(T2Dephasing())
engine.register_noise(DepolarizingNoise())

state = initialize_state("|+>")
params = {'T1': 50.0, 'T2': 30.0, 'depolarizing_rate': 0.01}

initial_time = state.timestamp
for i in range(100):
    state = engine.evolve(state, params)

final_time = state.timestamp
time_correct = np.isclose(final_time - initial_time, 10.0, atol=0.01)  # 100 steps × 0.1μs

print(f"  Initial time: {initial_time:.2f}μs")
print(f"  Final time:   {final_time:.2f}μs")
print(f"  Elapsed:      {final_time - initial_time:.2f}μs (expected 10.00μs)")
print(f"  Time tracking: {time_correct} {'✓ PASS' if time_correct else '✗ FAIL'}")

test_results.append(("Time Evolution Engine", time_correct))
print()

# ============================================================================
# TEST 10: Custom State Initialization
# ============================================================================
print("TEST 10: Custom State Initialization")
print("-" * 70)

# Test theta=π/4, phi=0 (should give state on equator)
state = initialize_state("custom", custom_params={'theta': np.pi/4, 'phi': 0})
x, y, z = state.to_bloch_vector()

# For theta=π/4: |α|²=cos²(π/8), |β|²=sin²(π/8)
# Bloch z = cos(π/4) ≈ 0.707
expected_z = np.cos(np.pi/4)
z_correct = np.isclose(z, expected_z, atol=0.01)

print(f"  Custom state: θ=π/4, φ=0")
print(f"  Bloch coords: ({x:.4f}, {y:.4f}, {z:.4f})")
print(f"  Expected z: {expected_z:.4f}")
print(f"  Custom initialization: {z_correct} {'✓ PASS' if z_correct else '✗ FAIL'}")

test_results.append(("Custom State Initialization", z_correct))
print()

# ============================================================================
# SUMMARY
# ============================================================================
print("=" * 70)
print("TEST SUMMARY")
print("=" * 70)

total_tests = len(test_results)
passed_tests = sum(1 for _, result in test_results if result)

for test_name, result in test_results:
    status = "✓ PASS" if result else "✗ FAIL"
    print(f"  {test_name:40s} {status}")

print()
print(f"Total: {passed_tests}/{total_tests} tests passed ({passed_tests/total_tests*100:.0f}%)")
print()

if passed_tests == total_tests:
    print("🎉 ALL TESTS PASSED - System is working correctly!")
else:
    print(f"⚠️  {total_tests - passed_tests} test(s) failed - Review failures above")

print("=" * 70)
