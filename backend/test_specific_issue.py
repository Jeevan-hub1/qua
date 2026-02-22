"""
Test to identify specific quantum physics issues
"""
import numpy as np
from models.quantum_state import QuantumState
from noise.t1_relaxation import T1Relaxation
from noise.t2_dephasing import T2Dephasing
from app.time_evolution_engine import TimeEvolutionEngine

print("=" * 70)
print("INVESTIGATING QUANTUM PHYSICS ISSUES")
print("=" * 70)
print()

# Test the exact scenario from the running simulation
print("Test: Simulating the exact parameters from your running app")
print("-" * 70)
print("Parameters: T1=20μs, T2=10μs, depolarizing_rate=0.02")
print("Initial state: |+⟩")
print()

# Create engine with same setup as app
engine = TimeEvolutionEngine(dt=0.1)
engine.register_noise(T1Relaxation())
engine.register_noise(T2Dephasing())

# Start with |+⟩ state
state = QuantumState(
    alpha=1/np.sqrt(2), 
    beta=1/np.sqrt(2), 
    coherence=1.0, 
    timestamp=0.0
)

params = {'T1': 20.0, 'T2': 10.0, 'depolarizing_rate': 0.02, 'readout_error': 0.05}

print("Evolution over 120 microseconds (600 steps of 0.2μs each):")
print()

# Track key metrics
times = []
coherences = []
bloch_x = []
bloch_y = []
bloch_z = []
pop_0 = []
pop_1 = []

# Evolve for 600 steps (120 microseconds) with 2 steps per update
for i in range(600):
    state = engine.evolve(state, params)
    
    if i % 50 == 0:  # Print every 10 microseconds
        x, y, z = state.to_bloch_vector()
        times.append(state.timestamp)
        coherences.append(state.coherence)
        bloch_x.append(x)
        bloch_y.append(y)
        bloch_z.append(z)
        pop_0.append(abs(state.alpha)**2)
        pop_1.append(abs(state.beta)**2)
        
        print(f"t={state.timestamp:6.1f}μs: coherence={state.coherence:.6f}, "
              f"|α|²={abs(state.alpha)**2:.4f}, |β|²={abs(state.beta)**2:.4f}, "
              f"Bloch=({x:.4f}, {y:.4f}, {z:.4f})")

print()
print("Analysis:")
print("-" * 70)

# Check if coherence decay matches theory
# Expected: coherence(t) = exp(-t/T2)
T2 = 10.0
for i, t in enumerate(times):
    expected_coherence = np.exp(-t / T2)
    actual_coherence = coherences[i]
    error = abs(actual_coherence - expected_coherence)
    
    if i % 2 == 0:  # Print every 20 microseconds
        print(f"t={t:6.1f}μs: Expected coherence={expected_coherence:.6f}, "
              f"Actual={actual_coherence:.6f}, Error={error:.6f}")

print()

# Check for common issues
print("Checking for common quantum physics errors:")
print("-" * 70)

# Issue 1: Normalization
final_norm = abs(state.alpha)**2 + abs(state.beta)**2
print(f"1. Normalization: |α|² + |β|² = {final_norm:.10f}")
if np.isclose(final_norm, 1.0, atol=1e-6):
    print("   ✓ CORRECT - State is normalized")
else:
    print(f"   ✗ ERROR - State not normalized (should be 1.0)")

# Issue 2: Coherence bounds
if 0 <= state.coherence <= 1:
    print(f"2. Coherence bounds: {state.coherence:.6f} ∈ [0, 1]")
    print("   ✓ CORRECT - Coherence in valid range")
else:
    print(f"2. Coherence bounds: {state.coherence:.6f}")
    print(f"   ✗ ERROR - Coherence outside [0, 1]")

# Issue 3: Bloch sphere radius
x, y, z = state.to_bloch_vector()
radius = np.sqrt(x**2 + y**2 + z**2)
print(f"3. Bloch sphere radius: {radius:.6f}")
if radius <= 1.0 + 1e-6:
    print("   ✓ CORRECT - Radius ≤ 1 (inside or on sphere)")
else:
    print(f"   ✗ ERROR - Radius > 1 (outside sphere)")

# Issue 4: Coherence vs radius relationship
print(f"4. Coherence vs Bloch radius:")
print(f"   Coherence: {state.coherence:.6f}")
print(f"   Bloch radius: {radius:.6f}")
if np.isclose(state.coherence, radius, atol=0.1):
    print("   ✓ CORRECT - Coherence matches Bloch radius")
else:
    print(f"   ⚠ WARNING - Coherence and radius differ significantly")
    print(f"   This can happen with T1 relaxation (moves toward poles)")

# Issue 5: T1 effect on populations
print(f"5. T1 relaxation effect:")
print(f"   Initial: |α|²=0.5, |β|²=0.5 (|+⟩ state)")
print(f"   Final: |α|²={abs(state.alpha)**2:.4f}, |β|²={abs(state.beta)**2:.4f}")
if abs(state.alpha)**2 > 0.5:
    print("   ✓ CORRECT - Ground state population increased (T1 working)")
else:
    print("   ⚠ May indicate T1 not working as expected")

print()
print("=" * 70)
print("If you see specific errors above, those indicate the physics issues.")
print("If all checks pass, the physics is correct but parameters may be too aggressive.")
print("=" * 70)
