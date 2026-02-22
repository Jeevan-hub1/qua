/**
 * Quantum state utility functions
 * Feature: quantum-fragility-simulator
 */

import type { QuantumState, BlochCoordinates } from '../types';

/**
 * Convert quantum state to Bloch sphere coordinates
 * 
 * This computes the Bloch vector representation of a quantum state:
 * x = 2 * Re(α* β)
 * y = 2 * Im(α* β)
 * z = |α|² - |β|²
 * 
 * @param state - Quantum state with alpha and beta amplitudes
 * @returns Bloch sphere coordinates (x, y, z) in range [-1, 1]
 */
export function toBlochVector(state: QuantumState): BlochCoordinates {
  const { alpha, beta } = state;
  
  // Compute x = 2 * Re(α* β) = 2 * (Re(α) * Re(β) + Im(α) * Im(β))
  const x = 2 * (alpha.real * beta.real + alpha.imag * beta.imag);
  
  // Compute y = 2 * Im(α* β) = 2 * (Im(α) * Re(β) - Re(α) * Im(β))
  const y = 2 * (alpha.imag * beta.real - alpha.real * beta.imag);
  
  // Compute z = |α|² - |β|²
  const z = (alpha.real ** 2 + alpha.imag ** 2) - 
            (beta.real ** 2 + beta.imag ** 2);
  
  return { x, y, z };
}

/**
 * Calculate the purity/coherence of a quantum state
 * 
 * For a pure state, the Bloch vector has length 1.
 * For mixed states, the length is less than 1.
 * 
 * @param coords - Bloch sphere coordinates
 * @returns Coherence value in range [0, 1]
 */
export function calculateCoherence(coords: BlochCoordinates): number {
  return Math.sqrt(coords.x ** 2 + coords.y ** 2 + coords.z ** 2);
}

/**
 * Normalize a quantum state to ensure |α|² + |β|² = 1
 * 
 * @param state - Quantum state to normalize
 * @returns Normalized quantum state
 */
export function normalizeState(state: QuantumState): QuantumState {
  const norm = Math.sqrt(
    state.alpha.real ** 2 + state.alpha.imag ** 2 +
    state.beta.real ** 2 + state.beta.imag ** 2
  );
  
  if (norm < 1e-10) {
    // Degenerate case: return ground state
    return {
      alpha: { real: 1.0, imag: 0.0 },
      beta: { real: 0.0, imag: 0.0 },
      coherence: 1.0,
      timestamp: state.timestamp
    };
  }
  
  return {
    alpha: {
      real: state.alpha.real / norm,
      imag: state.alpha.imag / norm
    },
    beta: {
      real: state.beta.real / norm,
      imag: state.beta.imag / norm
    },
    coherence: state.coherence,
    timestamp: state.timestamp
  };
}
