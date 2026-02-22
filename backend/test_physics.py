import numpy as np
from models.quantum_state import QuantumState

# Test 1: Bloch vector calculation for |0⟩
print('Test 1: |0⟩ state')
state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
x, y, z = state.to_bloch_vector()
print(f'  Bloch coords: ({x:.3f}, {y:.3f}, {z:.3f})')
print(f'  Expected: (0.000, 0.000, 1.000)')
print(f'  Correct: {np.allclose([x,y,z], [0,0,1])}')
print()

# Test 2: Bloch vector calculation for |1⟩
print('Test 2: |1⟩ state')
state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
x, y, z = state.to_bloch_vector()
print(f'  Bloch coords: ({x:.3f}, {y:.3f}, {z:.3f})')
print(f'  Expected: (0.000, 0.000, -1.000)')
print(f'  Correct: {np.allclose([x,y,z], [0,0,-1])}')
print()

# Test 3: Bloch vector calculation for |+⟩
print('Test 3: |+⟩ state')
state = QuantumState(alpha=1/np.sqrt(2), beta=1/np.sqrt(2), coherence=1.0)
x, y, z = state.to_bloch_vector()
print(f'  Bloch coords: ({x:.3f}, {y:.3f}, {z:.3f})')
print(f'  Expected: (1.000, 0.000, 0.000)')
print(f'  Correct: {np.allclose([x,y,z], [1,0,0])}')
print()

# Test 4: Bloch vector calculation for |−⟩
print('Test 4: |−⟩ state')
state = QuantumState(alpha=1/np.sqrt(2), beta=-1/np.sqrt(2), coherence=1.0)
x, y, z = state.to_bloch_vector()
print(f'  Bloch coords: ({x:.3f}, {y:.3f}, {z:.3f})')
print(f'  Expected: (-1.000, 0.000, 0.000)')
print(f'  Correct: {np.allclose([x,y,z], [-1,0,0])}')
print()

# Test 5: Bloch vector calculation for |+i⟩ = (|0⟩ + i|1⟩)/√2
print('Test 5: |+i⟩ state')
state = QuantumState(alpha=1/np.sqrt(2), beta=1j/np.sqrt(2), coherence=1.0)
x, y, z = state.to_bloch_vector()
print(f'  Bloch coords: ({x:.3f}, {y:.3f}, {z:.3f})')
print(f'  Expected: (0.000, 1.000, 0.000)')
print(f'  Correct: {np.allclose([x,y,z], [0,1,0])}')
print()

# Test 6: Normalization check
print('Test 6: Sphere radius for pure states')
for name, alpha, beta in [('|0⟩', 1, 0), ('|1⟩', 0, 1), ('|+⟩', 1/np.sqrt(2), 1/np.sqrt(2))]:
    state = QuantumState(alpha=alpha, beta=beta, coherence=1.0)
    x, y, z = state.to_bloch_vector()
    radius = np.sqrt(x**2 + y**2 + z**2)
    print(f'  {name}: radius = {radius:.6f} (should be 1.000000)')
