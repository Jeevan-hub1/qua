/**
 * Property-based tests for quantum state utilities
 * Feature: quantum-fragility-simulator
 */

import { describe, it, expect } from 'vitest';
import * as fc from 'fast-check';
import { toBlochVector, calculateCoherence, normalizeState } from '../utils/quantum';
import type { QuantumState, ComplexNumber } from '../types';

/**
 * Arbitrary generator for complex numbers
 */
const complexNumber = (): fc.Arbitrary<ComplexNumber> =>
  fc.record({
    real: fc.double({ min: -10, max: 10, noNaN: true, noDefaultInfinity: true }),
    imag: fc.double({ min: -10, max: 10, noNaN: true, noDefaultInfinity: true }),
  });

/**
 * Arbitrary generator for normalized quantum states
 */
const normalizedQuantumState = (): fc.Arbitrary<QuantumState> =>
  fc
    .tuple(
      fc.double({ min: 0, max: Math.PI, noNaN: true }),
      fc.double({ min: 0, max: 2 * Math.PI, noNaN: true }),
      fc.double({ min: 0, max: 1000, noNaN: true })
    )
    .map(([theta, phi, timestamp]) => ({
      alpha: {
        real: Math.cos(theta / 2),
        imag: 0,
      },
      beta: {
        real: Math.sin(theta / 2) * Math.cos(phi),
        imag: Math.sin(theta / 2) * Math.sin(phi),
      },
      coherence: 1.0,
      timestamp,
    }));

/**
 * Arbitrary generator for unnormalized quantum states
 */
const unnormalizedQuantumState = (): fc.Arbitrary<QuantumState> =>
  fc
    .record({
      alpha: complexNumber(),
      beta: complexNumber(),
      coherence: fc.double({ min: 0, max: 1, noNaN: true }),
      timestamp: fc.double({ min: 0, max: 1000, noNaN: true }),
    })
    .filter((state) => {
      // Filter out degenerate states (both amplitudes near zero)
      const norm =
        state.alpha.real ** 2 +
        state.alpha.imag ** 2 +
        state.beta.real ** 2 +
        state.beta.imag ** 2;
      return norm > 1e-10;
    });

describe('Quantum State Utilities - Property-Based Tests', () => {
  describe('toBlochVector', () => {
    it('Property 2: Bloch Sphere Coordinate Validity - Validates: Requirements 6.2', () => {
      /**
       * For any quantum state, when converted to Bloch sphere coordinates (x, y, z),
       * the coordinates must satisfy x² + y² + z² ≤ 1, with equality holding for pure states.
       */
      fc.assert(
        fc.property(normalizedQuantumState(), (state) => {
          const coords = toBlochVector(state);

          // Verify coordinates are in valid range (with small tolerance for numerical error)
          expect(coords.x).toBeGreaterThanOrEqual(-1 - 1e-10);
          expect(coords.x).toBeLessThanOrEqual(1 + 1e-10);
          expect(coords.y).toBeGreaterThanOrEqual(-1 - 1e-10);
          expect(coords.y).toBeLessThanOrEqual(1 + 1e-10);
          expect(coords.z).toBeGreaterThanOrEqual(-1 - 1e-10);
          expect(coords.z).toBeLessThanOrEqual(1 + 1e-10);

          // Verify Bloch vector length constraint: x² + y² + z² ≤ 1
          const length = Math.sqrt(coords.x ** 2 + coords.y ** 2 + coords.z ** 2);
          expect(length).toBeLessThanOrEqual(1 + 1e-10); // Small tolerance for numerical error

          // For pure states (coherence = 1), length should equal 1
          if (Math.abs(state.coherence - 1.0) < 1e-6) {
            expect(length).toBeCloseTo(1.0, 5);
          }
        }),
        { numRuns: 100 }
      );
    });

    it('should produce valid coordinates for basis states', () => {
      // |0⟩ state should map to (0, 0, 1)
      const state0: QuantumState = {
        alpha: { real: 1.0, imag: 0.0 },
        beta: { real: 0.0, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.0,
      };
      const coords0 = toBlochVector(state0);
      expect(coords0.x).toBeCloseTo(0, 10);
      expect(coords0.y).toBeCloseTo(0, 10);
      expect(coords0.z).toBeCloseTo(1, 10);

      // |1⟩ state should map to (0, 0, -1)
      const state1: QuantumState = {
        alpha: { real: 0.0, imag: 0.0 },
        beta: { real: 1.0, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.0,
      };
      const coords1 = toBlochVector(state1);
      expect(coords1.x).toBeCloseTo(0, 10);
      expect(coords1.y).toBeCloseTo(0, 10);
      expect(coords1.z).toBeCloseTo(-1, 10);
    });
  });

  describe('calculateCoherence', () => {
    it('should return coherence in valid range [0, 1]', () => {
      fc.assert(
        fc.property(normalizedQuantumState(), (state) => {
          const coords = toBlochVector(state);
          const coherence = calculateCoherence(coords);

          expect(coherence).toBeGreaterThanOrEqual(0);
          expect(coherence).toBeLessThanOrEqual(1 + 1e-10); // Small tolerance
        }),
        { numRuns: 100 }
      );
    });

    it('should return 1 for pure states', () => {
      fc.assert(
        fc.property(normalizedQuantumState(), (state) => {
          const coords = toBlochVector(state);
          const coherence = calculateCoherence(coords);

          // Pure states should have coherence = 1
          expect(coherence).toBeCloseTo(1.0, 5);
        }),
        { numRuns: 100 }
      );
    });
  });

  describe('normalizeState', () => {
    it('Property 1: State Vector Normalization Invariant - Validates: Requirements 4.4, 10.1, 10.2, 10.3', () => {
      /**
       * For any quantum state after normalization, the state vector amplitudes
       * must satisfy the normalization constraint |α|² + |β|² = 1.
       */
      fc.assert(
        fc.property(unnormalizedQuantumState(), (state) => {
          const normalized = normalizeState(state);

          // Calculate |α|² + |β|²
          const alphaMagnitudeSquared =
            normalized.alpha.real ** 2 + normalized.alpha.imag ** 2;
          const betaMagnitudeSquared =
            normalized.beta.real ** 2 + normalized.beta.imag ** 2;
          const norm = alphaMagnitudeSquared + betaMagnitudeSquared;

          // Verify normalization constraint
          expect(norm).toBeCloseTo(1.0, 10);
        }),
        { numRuns: 100 }
      );
    });

    it('should preserve timestamp', () => {
      fc.assert(
        fc.property(unnormalizedQuantumState(), (state) => {
          const normalized = normalizeState(state);
          expect(normalized.timestamp).toBe(state.timestamp);
        }),
        { numRuns: 100 }
      );
    });

    it('should handle degenerate states gracefully', () => {
      // State with both amplitudes near zero
      const degenerateState: QuantumState = {
        alpha: { real: 1e-15, imag: 1e-15 },
        beta: { real: 1e-15, imag: 1e-15 },
        coherence: 0.0,
        timestamp: 0.0,
      };

      const normalized = normalizeState(degenerateState);

      // Should return ground state |0⟩
      expect(normalized.alpha.real).toBe(1.0);
      expect(normalized.alpha.imag).toBe(0.0);
      expect(normalized.beta.real).toBe(0.0);
      expect(normalized.beta.imag).toBe(0.0);
      expect(normalized.coherence).toBe(1.0);
    });
  });

  describe('Bloch vector properties', () => {
    it('should satisfy x² + y² + z² = 1 for normalized states', () => {
      fc.assert(
        fc.property(normalizedQuantumState(), (state) => {
          const coords = toBlochVector(state);
          const lengthSquared = coords.x ** 2 + coords.y ** 2 + coords.z ** 2;

          expect(lengthSquared).toBeCloseTo(1.0, 5);
        }),
        { numRuns: 100 }
      );
    });

    it('should be consistent with normalization', () => {
      fc.assert(
        fc.property(unnormalizedQuantumState(), (state) => {
          const normalized = normalizeState(state);
          const coords = toBlochVector(normalized);
          const lengthSquared = coords.x ** 2 + coords.y ** 2 + coords.z ** 2;

          // Normalized state should produce unit-length Bloch vector
          expect(lengthSquared).toBeCloseTo(1.0, 5);
        }),
        { numRuns: 100 }
      );
    });
  });
});
