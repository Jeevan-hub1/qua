"""
Unit Tests for State Initialization Module

This test suite verifies the correctness of quantum state initialization
functions, including predefined states, custom states, input validation,
and bra-ket notation formatting.

Requirements tested: 4.1, 4.2, 4.3, 4.4, 4.5
"""

import pytest
import numpy as np
from app.state_initialization import initialize_state, format_braket_notation
from models.quantum_state import QuantumState


class TestInitializeState:
    """Test suite for initialize_state function."""
    
    def test_ground_state_initialization(self):
        """Test initialization of ground state |0⟩."""
        # Test with different input formats
        for state_type in ['|0>', '0', 'zero']:
            state = initialize_state(state_type)
            
            # Verify amplitudes
            assert np.allclose(state.alpha, 1.0 + 0.0j, atol=1e-10)
            assert np.allclose(state.beta, 0.0 + 0.0j, atol=1e-10)
            
            # Verify normalization
            norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
            assert np.allclose(norm_squared, 1.0, atol=1e-10)
            
            # Verify Bloch coordinates (should be at north pole)
            x, y, z = state.to_bloch_vector()
            assert np.allclose(x, 0.0, atol=1e-10)
            assert np.allclose(y, 0.0, atol=1e-10)
            assert np.allclose(z, 1.0, atol=1e-10)
    
    def test_excited_state_initialization(self):
        """Test initialization of excited state |1⟩."""
        # Test with different input formats
        for state_type in ['|1>', '1', 'one']:
            state = initialize_state(state_type)
            
            # Verify amplitudes
            assert np.allclose(state.alpha, 0.0 + 0.0j, atol=1e-10)
            assert np.allclose(state.beta, 1.0 + 0.0j, atol=1e-10)
            
            # Verify normalization
            norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
            assert np.allclose(norm_squared, 1.0, atol=1e-10)
            
            # Verify Bloch coordinates (should be at south pole)
            x, y, z = state.to_bloch_vector()
            assert np.allclose(x, 0.0, atol=1e-10)
            assert np.allclose(y, 0.0, atol=1e-10)
            assert np.allclose(z, -1.0, atol=1e-10)
    
    def test_plus_state_initialization(self):
        """Test initialization of plus state |+⟩."""
        # Test with different input formats
        for state_type in ['|+>', '+', 'plus']:
            state = initialize_state(state_type)
            
            # Verify amplitudes (equal superposition)
            expected_val = 1.0 / np.sqrt(2)
            assert np.allclose(state.alpha, expected_val, atol=1e-10)
            assert np.allclose(state.beta, expected_val, atol=1e-10)
            
            # Verify normalization
            norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
            assert np.allclose(norm_squared, 1.0, atol=1e-10)
            
            # Verify Bloch coordinates (should be on positive x-axis)
            x, y, z = state.to_bloch_vector()
            assert np.allclose(x, 1.0, atol=1e-10)
            assert np.allclose(y, 0.0, atol=1e-10)
            assert np.allclose(z, 0.0, atol=1e-10)
    
    def test_minus_state_initialization(self):
        """Test initialization of minus state |−⟩."""
        # Test with different input formats
        for state_type in ['|->', '-', 'minus']:
            state = initialize_state(state_type)
            
            # Verify amplitudes (equal superposition with negative phase)
            expected_alpha = 1.0 / np.sqrt(2)
            expected_beta = -1.0 / np.sqrt(2)
            assert np.allclose(state.alpha, expected_alpha, atol=1e-10)
            assert np.allclose(state.beta, expected_beta, atol=1e-10)
            
            # Verify normalization
            norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
            assert np.allclose(norm_squared, 1.0, atol=1e-10)
            
            # Verify Bloch coordinates (should be on negative x-axis)
            x, y, z = state.to_bloch_vector()
            assert np.allclose(x, -1.0, atol=1e-10)
            assert np.allclose(y, 0.0, atol=1e-10)
            assert np.allclose(z, 0.0, atol=1e-10)
    
    def test_custom_state_on_equator(self):
        """Test custom state initialization on the equator (theta = π/2)."""
        # State on equator with phi = 0
        state = initialize_state('custom', {'theta': np.pi/2, 'phi': 0.0})
        
        # Should be |+⟩ state
        expected_val = 1.0 / np.sqrt(2)
        assert np.allclose(state.alpha, expected_val, atol=1e-10)
        assert np.allclose(state.beta, expected_val, atol=1e-10)
        
        # Verify Bloch coordinates
        x, y, z = state.to_bloch_vector()
        assert np.allclose(x, 1.0, atol=1e-10)
        assert np.allclose(y, 0.0, atol=1e-10)
        assert np.allclose(z, 0.0, atol=1e-10)
    
    def test_custom_state_with_phase(self):
        """Test custom state initialization with non-zero phase."""
        # State on equator with phi = π/2 (should point along y-axis)
        state = initialize_state('custom', {'theta': np.pi/2, 'phi': np.pi/2})
        
        # Verify amplitudes
        expected_alpha = 1.0 / np.sqrt(2)
        expected_beta = 1j / np.sqrt(2)
        assert np.allclose(state.alpha, expected_alpha, atol=1e-10)
        assert np.allclose(state.beta, expected_beta, atol=1e-10)
        
        # Verify Bloch coordinates (should be on positive y-axis)
        x, y, z = state.to_bloch_vector()
        assert np.allclose(x, 0.0, atol=1e-10)
        assert np.allclose(y, 1.0, atol=1e-10)
        assert np.allclose(z, 0.0, atol=1e-10)
    
    def test_custom_state_theta_clamping(self):
        """Test that theta is clamped to [0, π]."""
        # Test theta > π (should be clamped to π)
        state1 = initialize_state('custom', {'theta': 2*np.pi, 'phi': 0.0})
        state2 = initialize_state('custom', {'theta': np.pi, 'phi': 0.0})
        
        # Both should produce |1⟩ state
        assert np.allclose(state1.alpha, state2.alpha, atol=1e-10)
        assert np.allclose(state1.beta, state2.beta, atol=1e-10)
        
        # Test theta < 0 (should be clamped to 0)
        state3 = initialize_state('custom', {'theta': -1.0, 'phi': 0.0})
        state4 = initialize_state('custom', {'theta': 0.0, 'phi': 0.0})
        
        # Both should produce |0⟩ state
        assert np.allclose(state3.alpha, state4.alpha, atol=1e-10)
        assert np.allclose(state3.beta, state4.beta, atol=1e-10)
    
    def test_custom_state_phi_wrapping(self):
        """Test that phi is wrapped to [0, 2π]."""
        # Test phi > 2π (should wrap)
        state1 = initialize_state('custom', {'theta': np.pi/2, 'phi': 3*np.pi})
        state2 = initialize_state('custom', {'theta': np.pi/2, 'phi': np.pi})
        
        # Should produce equivalent states
        assert np.allclose(state1.alpha, state2.alpha, atol=1e-10)
        assert np.allclose(state1.beta, state2.beta, atol=1e-10)
        
        # Test negative phi (should wrap)
        state3 = initialize_state('custom', {'theta': np.pi/2, 'phi': -np.pi/2})
        state4 = initialize_state('custom', {'theta': np.pi/2, 'phi': 3*np.pi/2})
        
        # Should produce equivalent states
        assert np.allclose(state3.alpha, state4.alpha, atol=1e-10)
        assert np.allclose(state3.beta, state4.beta, atol=1e-10)
    
    def test_custom_state_missing_params(self):
        """Test that custom state raises error when parameters are missing."""
        # No params at all
        with pytest.raises(ValueError, match="custom_params required"):
            initialize_state('custom')
        
        # Missing theta
        with pytest.raises(ValueError, match="must include both 'theta' and 'phi'"):
            initialize_state('custom', {'phi': 0.0})
        
        # Missing phi
        with pytest.raises(ValueError, match="must include both 'theta' and 'phi'"):
            initialize_state('custom', {'theta': np.pi/2})
    
    def test_invalid_state_type(self):
        """Test that invalid state type raises error."""
        with pytest.raises(ValueError, match="Unknown state_type"):
            initialize_state('invalid_state')
    
    def test_custom_coherence_and_timestamp(self):
        """Test that custom coherence and timestamp are respected."""
        state = initialize_state(
            '|0>',
            {'coherence': 0.5, 'timestamp': 10.0}
        )
        
        assert np.allclose(state.coherence, 0.5, atol=1e-10)
        assert np.allclose(state.timestamp, 10.0, atol=1e-10)


class TestFormatBraketNotation:
    """Test suite for format_braket_notation function."""
    
    def test_ground_state_formatting(self):
        """Test formatting of ground state |0⟩."""
        state = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
        notation = format_braket_notation(state)
        assert notation == "|0⟩"
    
    def test_excited_state_formatting(self):
        """Test formatting of excited state |1⟩."""
        state = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        notation = format_braket_notation(state)
        assert notation == "|1⟩"
    
    def test_plus_state_formatting(self):
        """Test formatting of plus state |+⟩."""
        state = QuantumState(
            alpha=1.0/np.sqrt(2),
            beta=1.0/np.sqrt(2),
            coherence=1.0
        )
        notation = format_braket_notation(state)
        # Should show both components with positive sign
        assert "|0⟩" in notation
        assert "|1⟩" in notation
        assert "+" in notation
        assert "0.707" in notation
    
    def test_minus_state_formatting(self):
        """Test formatting of minus state |−⟩."""
        state = QuantumState(
            alpha=1.0/np.sqrt(2),
            beta=-1.0/np.sqrt(2),
            coherence=1.0
        )
        notation = format_braket_notation(state)
        # Should show both components with negative sign
        assert "|0⟩" in notation
        assert "|1⟩" in notation
        assert "-" in notation
        assert "0.707" in notation
    
    def test_complex_state_formatting(self):
        """Test formatting of state with complex coefficients."""
        state = QuantumState(
            alpha=1.0/np.sqrt(2),
            beta=1j/np.sqrt(2),
            coherence=1.0
        )
        notation = format_braket_notation(state)
        # Should show imaginary component
        assert "|0⟩" in notation
        assert "|1⟩" in notation
        assert "i" in notation
    
    def test_negative_alpha_formatting(self):
        """Test formatting when alpha is negative."""
        state = QuantumState(
            alpha=-1.0/np.sqrt(2),
            beta=1.0/np.sqrt(2),
            coherence=1.0
        )
        notation = format_braket_notation(state)
        # Should start with negative sign
        assert notation.startswith("-")
        assert "|0⟩" in notation
        assert "|1⟩" in notation
    
    def test_precision_parameter(self):
        """Test that precision parameter controls decimal places."""
        state = QuantumState(
            alpha=0.123456789,
            beta=0.987654321,
            coherence=1.0
        )
        state.normalize()
        
        # Test with different precision values
        notation_3 = format_braket_notation(state, precision=3)
        notation_5 = format_braket_notation(state, precision=5)
        
        # Higher precision should have more decimal places
        assert len(notation_5) >= len(notation_3)
    
    def test_very_small_coefficients(self):
        """Test that very small coefficients are treated as zero."""
        state = QuantumState(
            alpha=1.0,
            beta=1e-15,  # Effectively zero
            coherence=1.0
        )
        state.normalize()
        notation = format_braket_notation(state)
        
        # Should only show |0⟩ component
        assert notation == "|0⟩"
    
    def test_unit_coefficients(self):
        """Test formatting when coefficients are exactly 1 or -1."""
        # Test alpha = 1
        state1 = QuantumState(alpha=1.0, beta=0.0, coherence=1.0)
        assert format_braket_notation(state1) == "|0⟩"
        
        # Test beta = 1
        state2 = QuantumState(alpha=0.0, beta=1.0, coherence=1.0)
        assert format_braket_notation(state2) == "|1⟩"
        
        # Test beta = -1
        state3 = QuantumState(alpha=0.0, beta=-1.0, coherence=1.0)
        assert format_braket_notation(state3) == "-|1⟩"


class TestStateInitializationIntegration:
    """Integration tests combining initialization and formatting."""
    
    def test_all_predefined_states_format_correctly(self):
        """Test that all predefined states produce valid bra-ket notation."""
        state_types = ['|0>', '|1>', '|+>', '|->']
        
        for state_type in state_types:
            state = initialize_state(state_type)
            notation = format_braket_notation(state)
            
            # Verify notation contains bra-ket symbols
            assert "|0⟩" in notation or "|1⟩" in notation
            # Verify notation is not empty
            assert len(notation) > 0
    
    def test_custom_states_format_correctly(self):
        """Test that custom states produce valid bra-ket notation."""
        # Test several custom states
        test_params = [
            {'theta': 0.0, 'phi': 0.0},           # |0⟩
            {'theta': np.pi, 'phi': 0.0},         # |1⟩
            {'theta': np.pi/2, 'phi': 0.0},       # |+⟩
            {'theta': np.pi/2, 'phi': np.pi},     # |−⟩
            {'theta': np.pi/4, 'phi': np.pi/4},   # Arbitrary state
        ]
        
        for params in test_params:
            state = initialize_state('custom', params)
            notation = format_braket_notation(state)
            
            # Verify notation is valid
            assert "|0⟩" in notation or "|1⟩" in notation
            assert len(notation) > 0
    
    def test_initialized_states_are_normalized(self):
        """Test that all initialized states are properly normalized."""
        # Test all state types
        state_types = ['|0>', '|1>', '|+>', '|->']
        
        for state_type in state_types:
            state = initialize_state(state_type)
            norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
            assert np.allclose(norm_squared, 1.0, atol=1e-10)
        
        # Test custom states
        for _ in range(10):
            theta = np.random.uniform(0, np.pi)
            phi = np.random.uniform(0, 2*np.pi)
            state = initialize_state('custom', {'theta': theta, 'phi': phi})
            norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
            assert np.allclose(norm_squared, 1.0, atol=1e-10)
