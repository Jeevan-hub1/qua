"""
Demonstration script for state initialization functionality.

This script demonstrates all the features implemented in Task 3.1:
- Computational basis states |0⟩, |1⟩
- Superposition states |+⟩, |−⟩
- Custom state initialization with theta and phi parameters
- Input validation (theta clamping to [0, π], phi to [0, 2π])
- Bra-ket notation formatting
"""

import numpy as np
from app.state_initialization import initialize_state, format_braket_notation


def main():
    print("=" * 70)
    print("Q-FRAG State Initialization Demonstration")
    print("=" * 70)
    print()
    
    # Requirement 4.1: Computational basis state |0⟩
    print("1. Computational Basis State |0⟩ (Ground State)")
    print("-" * 70)
    state_0 = initialize_state('|0>')
    x, y, z = state_0.to_bloch_vector()
    print(f"   State: {format_braket_notation(state_0)}")
    print(f"   Amplitudes: α = {state_0.alpha:.4f}, β = {state_0.beta:.4f}")
    print(f"   Bloch coordinates: ({x:.4f}, {y:.4f}, {z:.4f})")
    print(f"   Normalization: |α|² + |β|² = {abs(state_0.alpha)**2 + abs(state_0.beta)**2:.10f}")
    print()
    
    # Requirement 4.1: Computational basis state |1⟩
    print("2. Computational Basis State |1⟩ (Excited State)")
    print("-" * 70)
    state_1 = initialize_state('|1>')
    x, y, z = state_1.to_bloch_vector()
    print(f"   State: {format_braket_notation(state_1)}")
    print(f"   Amplitudes: α = {state_1.alpha:.4f}, β = {state_1.beta:.4f}")
    print(f"   Bloch coordinates: ({x:.4f}, {y:.4f}, {z:.4f})")
    print(f"   Normalization: |α|² + |β|² = {abs(state_1.alpha)**2 + abs(state_1.beta)**2:.10f}")
    print()
    
    # Requirement 4.2: Superposition state |+⟩
    print("3. Superposition State |+⟩ (Plus State)")
    print("-" * 70)
    state_plus = initialize_state('|+>')
    x, y, z = state_plus.to_bloch_vector()
    print(f"   State: {format_braket_notation(state_plus)}")
    print(f"   Amplitudes: α = {state_plus.alpha:.4f}, β = {state_plus.beta:.4f}")
    print(f"   Bloch coordinates: ({x:.4f}, {y:.4f}, {z:.4f})")
    print(f"   Normalization: |α|² + |β|² = {abs(state_plus.alpha)**2 + abs(state_plus.beta)**2:.10f}")
    print()
    
    # Requirement 4.2: Superposition state |−⟩
    print("4. Superposition State |−⟩ (Minus State)")
    print("-" * 70)
    state_minus = initialize_state('|->')
    x, y, z = state_minus.to_bloch_vector()
    print(f"   State: {format_braket_notation(state_minus)}")
    print(f"   Amplitudes: α = {state_minus.alpha:.4f}, β = {state_minus.beta:.4f}")
    print(f"   Bloch coordinates: ({x:.4f}, {y:.4f}, {z:.4f})")
    print(f"   Normalization: |α|² + |β|² = {abs(state_minus.alpha)**2 + abs(state_minus.beta)**2:.10f}")
    print()
    
    # Requirement 4.3: Custom state with theta and phi
    print("5. Custom State (θ = π/4, φ = π/6)")
    print("-" * 70)
    custom_state = initialize_state('custom', {'theta': np.pi/4, 'phi': np.pi/6})
    x, y, z = custom_state.to_bloch_vector()
    print(f"   State: {format_braket_notation(custom_state)}")
    print(f"   Amplitudes: α = {custom_state.alpha:.4f}, β = {custom_state.beta:.4f}")
    print(f"   Bloch coordinates: ({x:.4f}, {y:.4f}, {z:.4f})")
    print(f"   Normalization: |α|² + |β|² = {abs(custom_state.alpha)**2 + abs(custom_state.beta)**2:.10f}")
    print()
    
    # Requirement 4.4: Input validation - theta clamping
    print("6. Input Validation: Theta Clamping")
    print("-" * 70)
    print("   Testing theta > π (should clamp to π):")
    state_clamp1 = initialize_state('custom', {'theta': 2*np.pi, 'phi': 0.0})
    print(f"   Input: θ = 2π, Output state: {format_braket_notation(state_clamp1)}")
    print(f"   (Should be |1⟩ since θ = π gives excited state)")
    print()
    print("   Testing theta < 0 (should clamp to 0):")
    state_clamp2 = initialize_state('custom', {'theta': -1.0, 'phi': 0.0})
    print(f"   Input: θ = -1.0, Output state: {format_braket_notation(state_clamp2)}")
    print(f"   (Should be |0⟩ since θ = 0 gives ground state)")
    print()
    
    # Requirement 4.4: Input validation - phi wrapping
    print("7. Input Validation: Phi Wrapping to [0, 2π]")
    print("-" * 70)
    print("   Testing phi > 2π (should wrap):")
    state_wrap1 = initialize_state('custom', {'theta': np.pi/2, 'phi': 3*np.pi})
    state_wrap2 = initialize_state('custom', {'theta': np.pi/2, 'phi': np.pi})
    print(f"   φ = 3π: {format_braket_notation(state_wrap1)}")
    print(f"   φ = π:  {format_braket_notation(state_wrap2)}")
    print(f"   (Should be equivalent)")
    print()
    
    # Requirement 4.5: Bra-ket notation formatting
    print("8. Bra-Ket Notation Formatting Examples")
    print("-" * 70)
    test_states = [
        ('|0>', "Ground state"),
        ('|1>', "Excited state"),
        ('|+>', "Plus state"),
        ('|->', "Minus state"),
        ('custom', "Custom state with phase", {'theta': np.pi/2, 'phi': np.pi/2}),
    ]
    
    for i, state_info in enumerate(test_states):
        if len(state_info) == 2:
            state_type, description = state_info
            state = initialize_state(state_type)
        else:
            state_type, description, params = state_info
            state = initialize_state(state_type, params)
        
        notation = format_braket_notation(state)
        print(f"   {description}: {notation}")
    print()
    
    print("=" * 70)
    print("All requirements for Task 3.1 successfully demonstrated!")
    print("=" * 70)


if __name__ == '__main__':
    main()
