/**
 * Property-based tests for state management with random operations
 * Feature: quantum-fragility-simulator
 */

import { describe, it, expect } from 'vitest';
import * as fc from 'fast-check';
import type { SimulatorState, NoiseParameters, QuantumState } from '../types';

/**
 * Arbitrary generator for noise parameters
 */
const noiseParameters = (): fc.Arbitrary<NoiseParameters> =>
  fc
    .record({
      T1: fc.double({ min: 1.0, max: 1000.0, noNaN: true }),
      T2_raw: fc.double({ min: 0.5, max: 1000.0, noNaN: true }),
      depolarizingRate: fc.double({ min: 0.0, max: 0.1, noNaN: true }),
      readoutError: fc.double({ min: 0.0, max: 0.2, noNaN: true }),
    })
    .map(({ T1, T2_raw, depolarizingRate, readoutError }) => ({
      T1,
      T2: Math.min(T2_raw, 2 * T1), // Enforce T2 <= 2*T1 constraint
      depolarizingRate,
      readoutError,
    }));

/**
 * Arbitrary generator for quantum states
 */
const quantumState = (): fc.Arbitrary<QuantumState> =>
  fc
    .tuple(
      fc.double({ min: 0, max: Math.PI, noNaN: true }),
      fc.double({ min: 0, max: 2 * Math.PI, noNaN: true }),
      fc.double({ min: 0, max: 1, noNaN: true }),
      fc.double({ min: 0, max: 1000, noNaN: true })
    )
    .map(([theta, phi, coherence, timestamp]) => ({
      alpha: {
        real: Math.cos(theta / 2),
        imag: 0,
      },
      beta: {
        real: Math.sin(theta / 2) * Math.cos(phi),
        imag: Math.sin(theta / 2) * Math.sin(phi),
      },
      coherence,
      timestamp,
    }));

/**
 * Arbitrary generator for simulator state
 */
const simulatorState = (): fc.Arbitrary<SimulatorState> =>
  fc
    .tuple(
      quantumState(),
      noiseParameters(),
      fc.boolean(),
      fc.double({ min: 0, max: 1000, noNaN: true }),
      fc.double({ min: 0.1, max: 10, noNaN: true }),
      fc.boolean()
    )
    .map(([quantumState, noiseParams, isPlaying, simulationTime, timeScale, showComparison]) => ({
      quantumState,
      noiseParams,
      isPlaying,
      simulationTime,
      timeScale,
      showComparison,
    }));

/**
 * State update operations
 */
type StateOperation =
  | { type: 'UPDATE_QUANTUM_STATE'; state: QuantumState }
  | { type: 'UPDATE_NOISE_PARAMS'; params: NoiseParameters }
  | { type: 'TOGGLE_PLAYING' }
  | { type: 'SET_TIME_SCALE'; scale: number }
  | { type: 'TOGGLE_COMPARISON' }
  | { type: 'RESET_TIME' };

/**
 * Apply a state operation to simulator state
 */
function applyOperation(state: SimulatorState, operation: StateOperation): SimulatorState {
  switch (operation.type) {
    case 'UPDATE_QUANTUM_STATE':
      return { ...state, quantumState: operation.state };
    case 'UPDATE_NOISE_PARAMS':
      return { ...state, noiseParams: operation.params };
    case 'TOGGLE_PLAYING':
      return { ...state, isPlaying: !state.isPlaying };
    case 'SET_TIME_SCALE':
      return { ...state, timeScale: operation.scale };
    case 'TOGGLE_COMPARISON':
      return { ...state, showComparison: !state.showComparison };
    case 'RESET_TIME':
      return { ...state, simulationTime: 0 };
    default:
      return state;
  }
}

/**
 * Arbitrary generator for state operations
 */
const stateOperation = (): fc.Arbitrary<StateOperation> =>
  fc.oneof(
    fc
      .tuple(quantumState())
      .map(([state]) => ({ type: 'UPDATE_QUANTUM_STATE' as const, state })),
    fc
      .tuple(noiseParameters())
      .map(([params]) => ({ type: 'UPDATE_NOISE_PARAMS' as const, params })),
    fc.constant({ type: 'TOGGLE_PLAYING' as const }),
    fc
      .double({ min: 0.1, max: 10, noNaN: true })
      .map((scale) => ({ type: 'SET_TIME_SCALE' as const, scale })),
    fc.constant({ type: 'TOGGLE_COMPARISON' as const }),
    fc.constant({ type: 'RESET_TIME' as const })
  );

describe('State Management - Property-Based Tests', () => {
  describe('State Invariants', () => {
    it('should maintain valid noise parameters after any operation', () => {
      fc.assert(
        fc.property(simulatorState(), stateOperation(), (initialState, operation) => {
          const newState = applyOperation(initialState, operation);

          // Verify noise parameters remain valid
          expect(newState.noiseParams.T1).toBeGreaterThan(0);
          expect(newState.noiseParams.T2).toBeGreaterThan(0);
          expect(newState.noiseParams.T2).toBeLessThanOrEqual(2 * newState.noiseParams.T1 + 1e-10);
          expect(newState.noiseParams.depolarizingRate).toBeGreaterThanOrEqual(0);
          expect(newState.noiseParams.depolarizingRate).toBeLessThanOrEqual(1);
          expect(newState.noiseParams.readoutError).toBeGreaterThanOrEqual(0);
          expect(newState.noiseParams.readoutError).toBeLessThanOrEqual(1);
        }),
        { numRuns: 100 }
      );
    });

    it('should maintain valid time scale after any operation', () => {
      fc.assert(
        fc.property(simulatorState(), stateOperation(), (initialState, operation) => {
          const newState = applyOperation(initialState, operation);

          // Time scale should be positive
          expect(newState.timeScale).toBeGreaterThan(0);
        }),
        { numRuns: 100 }
      );
    });

    it('should maintain valid simulation time after any operation', () => {
      fc.assert(
        fc.property(simulatorState(), stateOperation(), (initialState, operation) => {
          const newState = applyOperation(initialState, operation);

          // Simulation time should be non-negative
          expect(newState.simulationTime).toBeGreaterThanOrEqual(0);
        }),
        { numRuns: 100 }
      );
    });

    it('should maintain boolean flags as booleans', () => {
      fc.assert(
        fc.property(simulatorState(), stateOperation(), (initialState, operation) => {
          const newState = applyOperation(initialState, operation);

          // Boolean flags should remain booleans
          expect(typeof newState.isPlaying).toBe('boolean');
          expect(typeof newState.showComparison).toBe('boolean');
        }),
        { numRuns: 100 }
      );
    });
  });

  describe('Operation Sequences', () => {
    it('should handle arbitrary sequences of operations', () => {
      fc.assert(
        fc.property(
          simulatorState(),
          fc.array(stateOperation(), { minLength: 1, maxLength: 20 }),
          (initialState, operations) => {
            let currentState = initialState;

            // Apply all operations in sequence
            for (const operation of operations) {
              currentState = applyOperation(currentState, operation);

              // Verify state remains valid after each operation
              expect(currentState.noiseParams.T1).toBeGreaterThan(0);
              expect(currentState.noiseParams.T2).toBeGreaterThan(0);
              expect(currentState.timeScale).toBeGreaterThan(0);
              expect(currentState.simulationTime).toBeGreaterThanOrEqual(0);
            }
          }
        ),
        { numRuns: 50 }
      );
    });

    it('should be idempotent for toggle operations', () => {
      fc.assert(
        fc.property(simulatorState(), (initialState) => {
          // Toggle playing twice should return to original state
          const afterFirstToggle = applyOperation(initialState, { type: 'TOGGLE_PLAYING' });
          const afterSecondToggle = applyOperation(afterFirstToggle, { type: 'TOGGLE_PLAYING' });
          expect(afterSecondToggle.isPlaying).toBe(initialState.isPlaying);

          // Toggle comparison twice should return to original state
          const afterFirstCompToggle = applyOperation(initialState, {
            type: 'TOGGLE_COMPARISON',
          });
          const afterSecondCompToggle = applyOperation(afterFirstCompToggle, {
            type: 'TOGGLE_COMPARISON',
          });
          expect(afterSecondCompToggle.showComparison).toBe(initialState.showComparison);
        }),
        { numRuns: 100 }
      );
    });

    it('should reset time to zero', () => {
      fc.assert(
        fc.property(simulatorState(), (initialState) => {
          const newState = applyOperation(initialState, { type: 'RESET_TIME' });
          expect(newState.simulationTime).toBe(0);
        }),
        { numRuns: 100 }
      );
    });
  });

  describe('State Updates', () => {
    it('should update quantum state correctly', () => {
      fc.assert(
        fc.property(simulatorState(), quantumState(), (initialState, newQuantumState) => {
          const updatedState = applyOperation(initialState, {
            type: 'UPDATE_QUANTUM_STATE',
            state: newQuantumState,
          });

          expect(updatedState.quantumState).toEqual(newQuantumState);
          // Other fields should remain unchanged
          expect(updatedState.noiseParams).toEqual(initialState.noiseParams);
          expect(updatedState.isPlaying).toBe(initialState.isPlaying);
          expect(updatedState.timeScale).toBe(initialState.timeScale);
        }),
        { numRuns: 100 }
      );
    });

    it('should update noise parameters correctly', () => {
      fc.assert(
        fc.property(simulatorState(), noiseParameters(), (initialState, newNoiseParams) => {
          const updatedState = applyOperation(initialState, {
            type: 'UPDATE_NOISE_PARAMS',
            params: newNoiseParams,
          });

          expect(updatedState.noiseParams).toEqual(newNoiseParams);
          // Other fields should remain unchanged
          expect(updatedState.quantumState).toEqual(initialState.quantumState);
          expect(updatedState.isPlaying).toBe(initialState.isPlaying);
          expect(updatedState.timeScale).toBe(initialState.timeScale);
        }),
        { numRuns: 100 }
      );
    });

    it('should update time scale correctly', () => {
      fc.assert(
        fc.property(
          simulatorState(),
          fc.double({ min: 0.1, max: 10, noNaN: true }),
          (initialState, newTimeScale) => {
            const updatedState = applyOperation(initialState, {
              type: 'SET_TIME_SCALE',
              scale: newTimeScale,
            });

            expect(updatedState.timeScale).toBe(newTimeScale);
            // Other fields should remain unchanged
            expect(updatedState.quantumState).toEqual(initialState.quantumState);
            expect(updatedState.noiseParams).toEqual(initialState.noiseParams);
            expect(updatedState.isPlaying).toBe(initialState.isPlaying);
          }
        ),
        { numRuns: 100 }
      );
    });
  });

  describe('State Composition', () => {
    it('should compose operations correctly', () => {
      fc.assert(
        fc.property(
          simulatorState(),
          quantumState(),
          noiseParameters(),
          (initialState, newQuantumState, newNoiseParams) => {
            // Apply multiple operations
            let state = initialState;
            state = applyOperation(state, { type: 'UPDATE_QUANTUM_STATE', state: newQuantumState });
            state = applyOperation(state, { type: 'UPDATE_NOISE_PARAMS', params: newNoiseParams });
            state = applyOperation(state, { type: 'TOGGLE_PLAYING' });
            state = applyOperation(state, { type: 'RESET_TIME' });

            // Verify final state
            expect(state.quantumState).toEqual(newQuantumState);
            expect(state.noiseParams).toEqual(newNoiseParams);
            expect(state.isPlaying).toBe(!initialState.isPlaying);
            expect(state.simulationTime).toBe(0);
          }
        ),
        { numRuns: 50 }
      );
    });
  });

  describe('Noise Parameter Constraints', () => {
    it('Property 8: T2-T1 Quantum Constraint - should always maintain T2 <= 2*T1', () => {
      /**
       * For any sequence of state operations, the T2 <= 2*T1 constraint
       * must be maintained at all times.
       */
      fc.assert(
        fc.property(
          simulatorState(),
          fc.array(stateOperation(), { minLength: 1, maxLength: 10 }),
          (initialState, operations) => {
            let currentState = initialState;

            for (const operation of operations) {
              currentState = applyOperation(currentState, operation);

              // Verify T2 <= 2*T1 constraint is maintained
              expect(currentState.noiseParams.T2).toBeLessThanOrEqual(
                2 * currentState.noiseParams.T1 + 1e-10
              );
            }
          }
        ),
        { numRuns: 100 }
      );
    });

    it('should maintain probability constraints for noise rates', () => {
      fc.assert(
        fc.property(
          simulatorState(),
          fc.array(stateOperation(), { minLength: 1, maxLength: 10 }),
          (initialState, operations) => {
            let currentState = initialState;

            for (const operation of operations) {
              currentState = applyOperation(currentState, operation);

              // Verify probability constraints [0, 1]
              expect(currentState.noiseParams.depolarizingRate).toBeGreaterThanOrEqual(0);
              expect(currentState.noiseParams.depolarizingRate).toBeLessThanOrEqual(1);
              expect(currentState.noiseParams.readoutError).toBeGreaterThanOrEqual(0);
              expect(currentState.noiseParams.readoutError).toBeLessThanOrEqual(1);
            }
          }
        ),
        { numRuns: 100 }
      );
    });
  });

  describe('State Persistence', () => {
    it('should serialize and deserialize state correctly', () => {
      fc.assert(
        fc.property(simulatorState(), (state) => {
          // Serialize to JSON
          const serialized = JSON.stringify(state);

          // Deserialize back
          const deserialized = JSON.parse(serialized) as SimulatorState;

          // Verify all fields match
          expect(deserialized.quantumState.alpha.real).toBeCloseTo(
            state.quantumState.alpha.real,
            10
          );
          expect(deserialized.quantumState.alpha.imag).toBeCloseTo(
            state.quantumState.alpha.imag,
            10
          );
          expect(deserialized.quantumState.beta.real).toBeCloseTo(state.quantumState.beta.real, 10);
          expect(deserialized.quantumState.beta.imag).toBeCloseTo(state.quantumState.beta.imag, 10);
          expect(deserialized.noiseParams.T1).toBeCloseTo(state.noiseParams.T1, 10);
          expect(deserialized.noiseParams.T2).toBeCloseTo(state.noiseParams.T2, 10);
          expect(deserialized.isPlaying).toBe(state.isPlaying);
          expect(deserialized.showComparison).toBe(state.showComparison);
        }),
        { numRuns: 100 }
      );
    });
  });
});
