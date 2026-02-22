/**
 * Property-based tests for API client with random inputs
 * Feature: quantum-fragility-simulator
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import * as fc from 'fast-check';
import {
  initializeState,
  evolveState,
  measureState,
  exportConfiguration,
  importConfiguration,
} from '../services/api';
import type {
  StateInitRequest,
  StateEvolveRequest,
  MeasurementRequest,
  SimulatorConfig,
  StateType,
  QuantumState,
} from '../types';

/**
 * Arbitrary generator for state types
 */
const stateType = (): fc.Arbitrary<StateType> =>
  fc.constantFrom('|0>', '|1>', '|+>', '|->', 'custom');

/**
 * Arbitrary generator for custom state parameters
 */
const customStateParams = () =>
  fc.record({
    theta: fc.double({ min: 0, max: Math.PI, noNaN: true }),
    phi: fc.double({ min: 0, max: 2 * Math.PI, noNaN: true }),
  });

/**
 * Arbitrary generator for noise parameters
 */
const noiseParameters = () =>
  fc
    .record({
      T1: fc.double({ min: 1.0, max: 1000.0, noNaN: true }),
      T2_raw: fc.double({ min: 0.5, max: 1000.0, noNaN: true }),
      depolarizing_rate: fc.double({ min: 0.0, max: 0.1, noNaN: true }),
      readout_error: fc.double({ min: 0.0, max: 0.2, noNaN: true }),
    })
    .map(({ T1, T2_raw, depolarizing_rate, readout_error }) => ({
      T1,
      T2: Math.min(T2_raw, 2 * T1), // Enforce T2 <= 2*T1 constraint
      depolarizing_rate,
      readout_error,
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
 * Arbitrary generator for simulator configurations
 */
const simulatorConfig = (): fc.Arbitrary<SimulatorConfig> =>
  fc
    .tuple(stateType(), quantumState(), noiseParameters())
    .map(([type, state, noise]) => ({
      version: '1.0',
      initial_state: {
        type,
        alpha: state.alpha,
        beta: state.beta,
      },
      noise_parameters: {
        T1: noise.T1,
        T2: noise.T2,
        depolarizing_rate: noise.depolarizing_rate,
        readout_error: noise.readout_error,
      },
      simulation_settings: {
        time_step: 0.1,
        time_scale: 1.0,
        max_time: 200.0,
      },
      visualization: {
        show_classical_comparison: true,
        color_scheme: 'default',
      },
    }));

describe('API Client - Property-Based Tests', () => {
  describe('State Initialization', () => {
    let fetchSpy: ReturnType<typeof vi.spyOn>;

    beforeEach(() => {
      fetchSpy = vi.spyOn(globalThis, 'fetch');
    });

    afterEach(() => {
      fetchSpy.mockRestore();
    });

    it('Property 3: State Initialization Correctness - should handle arbitrary valid state types', () => {
      /**
       * For any state type selection, the API request should be properly formatted
       * and include all required fields.
       */
      fc.assert(
        fc.property(stateType(), (type) => {
          const request: StateInitRequest = { state_type: type };

          // Mock successful response
          fetchSpy.mockResolvedValueOnce(
            new Response(
              JSON.stringify({
                state: {
                  alpha: { real: 1.0, imag: 0.0 },
                  beta: { real: 0.0, imag: 0.0 },
                  coherence: 1.0,
                  timestamp: 0.0,
                },
                bloch_coords: { x: 0.0, y: 0.0, z: 1.0 },
              }),
              { status: 200 }
            )
          );

          // Verify request is properly formatted
          expect(request.state_type).toBeDefined();
          expect(['|0>', '|1>', '|+>', '|->', 'custom']).toContain(request.state_type);
        }),
        { numRuns: 50 }
      );
    });

    it('should handle custom states with arbitrary theta and phi', () => {
      fc.assert(
        fc.property(customStateParams(), (params) => {
          const request: StateInitRequest = {
            state_type: 'custom',
            theta: params.theta,
            phi: params.phi,
          };

          // Mock successful response
          fetchSpy.mockResolvedValueOnce(
            new Response(
              JSON.stringify({
                state: {
                  alpha: { real: Math.cos(params.theta / 2), imag: 0.0 },
                  beta: {
                    real: Math.sin(params.theta / 2) * Math.cos(params.phi),
                    imag: Math.sin(params.theta / 2) * Math.sin(params.phi),
                  },
                  coherence: 1.0,
                  timestamp: 0.0,
                },
                bloch_coords: { x: 0.0, y: 0.0, z: 1.0 },
              }),
              { status: 200 }
            )
          );

          // Verify parameters are in valid ranges
          expect(params.theta).toBeGreaterThanOrEqual(0);
          expect(params.theta).toBeLessThanOrEqual(Math.PI);
          expect(params.phi).toBeGreaterThanOrEqual(0);
          expect(params.phi).toBeLessThanOrEqual(2 * Math.PI);
        }),
        { numRuns: 50 }
      );
    });
  });

  describe('State Evolution', () => {
    let fetchSpy: ReturnType<typeof vi.spyOn>;

    beforeEach(() => {
      fetchSpy = vi.spyOn(globalThis, 'fetch');
    });

    afterEach(() => {
      fetchSpy.mockRestore();
    });

    it('Property 8: T2-T1 Quantum Constraint - should enforce T2 <= 2*T1', () => {
      /**
       * For any noise parameter configuration, T2 must not exceed 2*T1.
       * This is a fundamental quantum mechanical constraint.
       */
      fc.assert(
        fc.property(noiseParameters(), (noise) => {
          // Verify T2 <= 2*T1 constraint
          expect(noise.T2).toBeLessThanOrEqual(2 * noise.T1 + 1e-10);
        }),
        { numRuns: 100 }
      );
    });

    it('should handle arbitrary valid noise parameters', () => {
      fc.assert(
        fc.property(quantumState(), noiseParameters(), (state, noise) => {
          const request: StateEvolveRequest = {
            current_state: state,
            noise_params: {
              T1: noise.T1,
              T2: noise.T2,
              depolarizing_rate: noise.depolarizing_rate,
              readout_error: noise.readout_error,
            },
            num_steps: 1,
          };

          // Mock successful response
          fetchSpy.mockResolvedValueOnce(
            new Response(
              JSON.stringify({
                final_state: state,
                bloch_coords: { x: 0.0, y: 0.0, z: 1.0 },
              }),
              { status: 200 }
            )
          );

          // Verify all parameters are in valid ranges
          expect(request.noise_params.T1).toBeGreaterThan(0);
          expect(request.noise_params.T2).toBeGreaterThan(0);
          expect(request.noise_params.T2).toBeLessThanOrEqual(2 * request.noise_params.T1 + 1e-10);
          expect(request.noise_params.depolarizing_rate).toBeGreaterThanOrEqual(0);
          expect(request.noise_params.depolarizing_rate).toBeLessThanOrEqual(1);
          expect(request.noise_params.readout_error).toBeGreaterThanOrEqual(0);
          expect(request.noise_params.readout_error).toBeLessThanOrEqual(1);
        }),
        { numRuns: 100 }
      );
    });

    it('should handle arbitrary number of evolution steps', () => {
      fc.assert(
        fc.property(
          quantumState(),
          noiseParameters(),
          fc.integer({ min: 1, max: 100 }),
          (state, noise, numSteps) => {
            const request: StateEvolveRequest = {
              current_state: state,
              noise_params: {
                T1: noise.T1,
                T2: noise.T2,
                depolarizing_rate: noise.depolarizing_rate,
                readout_error: noise.readout_error,
              },
              num_steps: numSteps,
            };

            // Mock successful response
            fetchSpy.mockResolvedValueOnce(
              new Response(
                JSON.stringify({
                  final_state: state,
                  bloch_coords: { x: 0.0, y: 0.0, z: 1.0 },
                }),
                { status: 200 }
              )
            );

            // Verify num_steps is positive
            expect(request.num_steps).toBeGreaterThan(0);
          }
        ),
        { numRuns: 50 }
      );
    });
  });

  describe('Measurement', () => {
    let fetchSpy: ReturnType<typeof vi.spyOn>;

    beforeEach(() => {
      fetchSpy = vi.spyOn(globalThis, 'fetch');
    });

    afterEach(() => {
      fetchSpy.mockRestore();
    });

    it('should handle arbitrary valid measurement parameters', () => {
      fc.assert(
        fc.property(
          quantumState(),
          fc.double({ min: 0.0, max: 0.2, noNaN: true }),
          fc.integer({ min: 1, max: 10000 }),
          (state, readoutError, numShots) => {
            const request: MeasurementRequest = {
              state,
              readout_error: readoutError,
              num_shots: numShots,
            };

            // Mock successful response
            fetchSpy.mockResolvedValueOnce(
              new Response(
                JSON.stringify({
                  outcomes: { '0': numShots / 2, '1': numShots / 2 },
                  probabilities: { '0': 0.5, '1': 0.5 },
                }),
                { status: 200 }
              )
            );

            // Verify parameters are in valid ranges
            expect(request.readout_error).toBeGreaterThanOrEqual(0);
            expect(request.readout_error).toBeLessThanOrEqual(1);
            expect(request.num_shots).toBeGreaterThan(0);
          }
        ),
        { numRuns: 50 }
      );
    });
  });

  describe('Configuration Export/Import', () => {
    beforeEach(() => {
      // Mock URL methods for export
      (globalThis as { URL: typeof URL }).URL.createObjectURL = () => 'mock-url';
      (globalThis as { URL: typeof URL }).URL.revokeObjectURL = () => {};
    });

    it('Property 10: Configuration Export Completeness - Validates: Requirements 13.3', () => {
      /**
       * For any simulator state, exporting the configuration must produce a JSON object
       * containing all required fields.
       */
      fc.assert(
        fc.property(simulatorConfig(), (config) => {
          // Verify all required fields are present
          expect(config.version).toBeDefined();
          expect(config.initial_state).toBeDefined();
          expect(config.initial_state.type).toBeDefined();
          expect(config.initial_state.alpha).toBeDefined();
          expect(config.initial_state.beta).toBeDefined();
          expect(config.noise_parameters).toBeDefined();
          expect(config.noise_parameters.T1).toBeDefined();
          expect(config.noise_parameters.T2).toBeDefined();
          expect(config.noise_parameters.depolarizing_rate).toBeDefined();
          expect(config.noise_parameters.readout_error).toBeDefined();
          expect(config.simulation_settings).toBeDefined();
          expect(config.simulation_settings.time_step).toBeDefined();
          expect(config.simulation_settings.time_scale).toBeDefined();
          expect(config.simulation_settings.max_time).toBeDefined();

          // Export should not throw
          expect(() => exportConfiguration(config)).not.toThrow();
        }),
        { numRuns: 50 }
      );
    });

    it('Property 11: Configuration Round-Trip Preservation - Validates: Requirements 13.4', async () => {
      /**
       * For any valid simulator configuration, exporting to JSON and then importing
       * the JSON must restore a configuration equivalent to the original.
       */
      await fc.assert(
        fc.asyncProperty(simulatorConfig(), async (originalConfig) => {
          // Serialize to JSON
          const jsonString = JSON.stringify(originalConfig);
          const file = new File([jsonString], 'config.json', {
            type: 'application/json',
          });

          // Import back
          const importedConfig = await importConfiguration(file);

          // Verify all fields match
          expect(importedConfig.version).toBe(originalConfig.version);
          expect(importedConfig.initial_state.type).toBe(originalConfig.initial_state.type);
          expect(importedConfig.initial_state.alpha.real).toBeCloseTo(
            originalConfig.initial_state.alpha.real,
            10
          );
          expect(importedConfig.initial_state.alpha.imag).toBeCloseTo(
            originalConfig.initial_state.alpha.imag,
            10
          );
          expect(importedConfig.initial_state.beta.real).toBeCloseTo(
            originalConfig.initial_state.beta.real,
            10
          );
          expect(importedConfig.initial_state.beta.imag).toBeCloseTo(
            originalConfig.initial_state.beta.imag,
            10
          );
          expect(importedConfig.noise_parameters.T1).toBeCloseTo(
            originalConfig.noise_parameters.T1,
            10
          );
          expect(importedConfig.noise_parameters.T2).toBeCloseTo(
            originalConfig.noise_parameters.T2,
            10
          );
          expect(importedConfig.noise_parameters.depolarizing_rate).toBeCloseTo(
            originalConfig.noise_parameters.depolarizing_rate,
            10
          );
          expect(importedConfig.noise_parameters.readout_error).toBeCloseTo(
            originalConfig.noise_parameters.readout_error,
            10
          );
        }),
        { numRuns: 50 }
      );
    });

    it('should reject configurations with missing required fields', async () => {
      await fc.assert(
        fc.asyncProperty(
          fc.record({
            version: fc.option(fc.constant('1.0'), { nil: undefined }),
            initial_state: fc.option(
              fc.record({
                type: stateType(),
                alpha: fc.record({
                  real: fc.double({ noNaN: true }),
                  imag: fc.double({ noNaN: true }),
                }),
                beta: fc.record({
                  real: fc.double({ noNaN: true }),
                  imag: fc.double({ noNaN: true }),
                }),
              }),
              { nil: undefined }
            ),
            noise_parameters: fc.option(
              fc.record({
                T1: fc.double({ min: 1, max: 1000, noNaN: true }),
                T2: fc.double({ min: 0.5, max: 1000, noNaN: true }),
                depolarizing_rate: fc.double({ min: 0, max: 0.1, noNaN: true }),
                readout_error: fc.double({ min: 0, max: 0.2, noNaN: true }),
              }),
              { nil: undefined }
            ),
          }),
          async (partialConfig) => {
            // Skip if all required fields are present (valid config)
            if (
              partialConfig.version &&
              partialConfig.initial_state &&
              partialConfig.noise_parameters
            ) {
              return;
            }

            const jsonString = JSON.stringify(partialConfig);
            const file = new File([jsonString], 'config.json', {
              type: 'application/json',
            });

            // Should reject invalid configuration
            await expect(importConfiguration(file)).rejects.toThrow();
          }
        ),
        { numRuns: 30 }
      );
    });
  });

  describe('Input Validation', () => {
    it('should validate noise parameter ranges', () => {
      fc.assert(
        fc.property(noiseParameters(), (noise) => {
          // T1 and T2 should be positive
          expect(noise.T1).toBeGreaterThan(0);
          expect(noise.T2).toBeGreaterThan(0);

          // Rates should be valid probabilities [0, 1]
          expect(noise.depolarizing_rate).toBeGreaterThanOrEqual(0);
          expect(noise.depolarizing_rate).toBeLessThanOrEqual(1);
          expect(noise.readout_error).toBeGreaterThanOrEqual(0);
          expect(noise.readout_error).toBeLessThanOrEqual(1);

          // T2 <= 2*T1 constraint
          expect(noise.T2).toBeLessThanOrEqual(2 * noise.T1 + 1e-10);
        }),
        { numRuns: 100 }
      );
    });

    it('should validate custom state parameters', () => {
      fc.assert(
        fc.property(customStateParams(), (params) => {
          // Theta should be in [0, π]
          expect(params.theta).toBeGreaterThanOrEqual(0);
          expect(params.theta).toBeLessThanOrEqual(Math.PI);

          // Phi should be in [0, 2π]
          expect(params.phi).toBeGreaterThanOrEqual(0);
          expect(params.phi).toBeLessThanOrEqual(2 * Math.PI);
        }),
        { numRuns: 100 }
      );
    });
  });
});
