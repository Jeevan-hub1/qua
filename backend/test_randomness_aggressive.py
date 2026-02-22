import numpy as np
from models.quantum_state import QuantumState
from noise.t1_relaxation import T1Relaxation

print("=" * 60)
print("T1 STOCHASTICITY TEST (Aggressive Parameters)")
print("=" * 60)
print()

# Use shorter T1 and more steps to see stochastic behavior
print("Test: T1 Relaxation with T1=5μs, dt=0.1μs, 50 steps (5μs total)")
print("Decay probability per step: 1 - exp(-0.1/5) ≈ 2%")
print("Expected: ~63% of initial population should decay after 1×T1")
print("-" * 60)

t1_model = T1Relaxation()
params = {'T1': 5.0}  # Much shorter T1
results = []

for trial in range(20):
    state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0, timestamp=0.0)
    
    # Evolve for 50 steps (5 microseconds = 1×T1)
    for step in range(50):
        state = t1_model.apply(state, dt=0.1, params=params)
    
    pop_1 = abs(state.beta)**2
    results.append(pop_1)
    print(f"  Trial {trial+1:2d}: |beta|² = {pop_1:.6f}")

results_array = np.array(results)
std_dev = np.std(results_array)
mean_val = np.mean(results_array)
expected_mean = np.exp(-1)  # After 1×T1, should be e^(-1) ≈ 0.368

print()
print(f"Statistics:")
print(f"  Mean: {mean_val:.6f} (expected ≈ {expected_mean:.3f})")
print(f"  Std Dev: {std_dev:.6f}")
print(f"  Min: {np.min(results_array):.6f}")
print(f"  Max: {np.max(results_array):.6f}")
print(f"  Range: {np.max(results_array) - np.min(results_array):.6f}")
print()

# Count how many trials show decay
decayed = np.sum(results_array < 0.99)
print(f"Trials showing decay: {decayed}/20 ({decayed/20*100:.0f}%)")
print()

if std_dev > 0.01:
    print("✓ PASS - Shows stochastic behavior")
else:
    print("✗ FAIL - No stochastic variation")
    print("  This suggests T1 transitions are deterministic, not random")
