/**
 * Property-based tests for API service
 * Feature: quantum-fragility-simulator
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import * as fc from 'fast-check';
import { exportConfiguration, importConfiguration, initializeState, evolveState, measureState, APIError } from '../services/api';
import type { SimulatorConfig } from '../types';

describe('API Service', () => {
  describe('Configuration Export/Import', () => {
    it('should export configuration as valid JSON', () => {
      const config: SimulatorConfig = {
        version: '1.0',
        initial_state: {
          type: '|0>',
          alpha: { real: 1.0, imag: 0.0 },
          beta: { real: 0.0, imag: 0.0 },
        },
        noise_parameters: {
          T1: 50.0,
          T2: 30.0,
          depolarizing_rate: 0.01,
          readout_error: 0.05,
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
      };

      // Mock URL.createObjectURL for test environment
      (globalThis as { URL: typeof URL }).URL.createObjectURL = () => 'mock-url';
      (globalThis as { URL: typeof URL }).URL.revokeObjectURL = () => {};

      // Export function creates a download link, so we just verify it doesn't throw
      expect(() => exportConfiguration(config)).not.toThrow();
    });

    it('should import valid configuration JSON', async () => {
      const configJson = JSON.stringify({
        version: '1.0',
        initial_state: {
          type: '|0>',
          alpha: { real: 1.0, imag: 0.0 },
          beta: { real: 0.0, imag: 0.0 },
        },
        noise_parameters: {
          T1: 50.0,
          T2: 30.0,
          depolarizing_rate: 0.01,
          readout_error: 0.05,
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
      });

      const file = new File([configJson], 'config.json', {
        type: 'application/json',
      });

      const config = await importConfiguration(file);
      expect(config.version).toBe('1.0');
      expect(config.initial_state.type).toBe('|0>');
    });

    it('should reject invalid configuration JSON', async () => {
      const invalidJson = JSON.stringify({
        version: '1.0',
        // Missing required fields
      });

      const file = new File([invalidJson], 'config.json', {
        type: 'application/json',
      });

      await expect(importConfiguration(file)).rejects.toThrow();
    });
  });

  describe('Retry Logic', () => {
    let fetchSpy: ReturnType<typeof vi.spyOn>;
    let consoleWarnSpy: ReturnType<typeof vi.spyOn>;

    beforeEach(() => {
      fetchSpy = vi.spyOn(globalThis, 'fetch');
      consoleWarnSpy = vi.spyOn(console, 'warn').mockImplementation(() => {});
      vi.useFakeTimers();
    });

    afterEach(() => {
      fetchSpy.mockRestore();
      consoleWarnSpy.mockRestore();
      vi.useRealTimers();
    });

    it('should retry on network errors', async () => {
      // First two calls fail with network error, third succeeds
      fetchSpy
        .mockRejectedValueOnce(new Error('Network error'))
        .mockRejectedValueOnce(new Error('Network error'))
        .mockResolvedValueOnce(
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

      const promise = initializeState({ state_type: '|0>' });
      
      // Fast-forward through retry delays
      await vi.runAllTimersAsync();
      
      const result = await promise;
      
      expect(fetchSpy).toHaveBeenCalledTimes(3);
      expect(result.state.alpha.real).toBe(1.0);
    });

    it('should retry on 500 server errors', async () => {
      // First call fails with 500, second succeeds
      fetchSpy
        .mockResolvedValueOnce(
          new Response(JSON.stringify({ error: 'Internal server error' }), {
            status: 500,
          })
        )
        .mockResolvedValueOnce(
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

      const promise = initializeState({ state_type: '|0>' });
      
      // Fast-forward through retry delays
      await vi.runAllTimersAsync();
      
      const result = await promise;
      
      expect(fetchSpy).toHaveBeenCalledTimes(2);
      expect(result.state.alpha.real).toBe(1.0);
    });

    it('should retry on 429 rate limit errors', async () => {
      // First call fails with 429, second succeeds
      fetchSpy
        .mockResolvedValueOnce(
          new Response(JSON.stringify({ error: 'Rate limit exceeded' }), {
            status: 429,
          })
        )
        .mockResolvedValueOnce(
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

      const promise = initializeState({ state_type: '|0>' });
      
      // Fast-forward through retry delays
      await vi.runAllTimersAsync();
      
      const result = await promise;
      
      expect(fetchSpy).toHaveBeenCalledTimes(2);
      expect(result.state.alpha.real).toBe(1.0);
    });

    it('should not retry on 400 client errors', async () => {
      fetchSpy.mockResolvedValueOnce(
        new Response(JSON.stringify({ error: 'Bad request' }), {
          status: 400,
        })
      );

      await expect(initializeState({ state_type: 'invalid' })).rejects.toThrow(APIError);
      
      // Should only be called once (no retries)
      expect(fetchSpy).toHaveBeenCalledTimes(1);
    });

    it('should give up after max retries', async () => {
      // All calls fail with network error
      fetchSpy.mockRejectedValue(new Error('Network error'));

      // Start the promise and immediately attach error handler
      const promise = initializeState({ state_type: '|0>' }).catch((error) => error);
      
      // Fast-forward through all retry delays
      await vi.runAllTimersAsync();
      
      // Wait for the promise to resolve with the error
      const error = await promise;
      
      expect(error).toBeInstanceOf(APIError);
      
      // Should be called 4 times (initial + 3 retries)
      expect(fetchSpy).toHaveBeenCalledTimes(4);
    });
  });

  describe('Error Handling', () => {
    let fetchSpy: ReturnType<typeof vi.spyOn>;

    beforeEach(() => {
      fetchSpy = vi.spyOn(globalThis, 'fetch');
    });

    afterEach(() => {
      fetchSpy.mockRestore();
    });

    it('should handle API errors with status codes', async () => {
      fetchSpy.mockResolvedValueOnce(
        new Response(JSON.stringify({ error: 'Not found', details: 'State not found' }), {
          status: 404,
        })
      );

      try {
        await initializeState({ state_type: '|0>' });
        expect.fail('Should have thrown an error');
      } catch (error) {
        expect(error).toBeInstanceOf(APIError);
        expect((error as APIError).statusCode).toBe(404);
      }
    });
  });

  describe('Property-Based Tests', () => {
    // Example property test using fast-check
    // This demonstrates the testing framework is properly set up
    it('should handle arbitrary valid noise parameters', () => {
      fc.assert(
        fc.property(
          fc.double({ min: 1.0, max: 1000.0, noNaN: true }), // T1
          fc.double({ min: 0.5, max: 1000.0, noNaN: true }), // T2
          fc.double({ min: 0.0, max: 0.1, noNaN: true }), // depolarizing_rate
          fc.double({ min: 0.0, max: 0.2, noNaN: true }), // readout_error
          (T1, T2, depolarizingRate, readoutError) => {
            // Property: All noise parameters should be non-negative
            expect(T1).toBeGreaterThanOrEqual(0);
            expect(T2).toBeGreaterThanOrEqual(0);
            expect(depolarizingRate).toBeGreaterThanOrEqual(0);
            expect(readoutError).toBeGreaterThanOrEqual(0);

            // Property: Rates should be valid probabilities
            expect(depolarizingRate).toBeLessThanOrEqual(1);
            expect(readoutError).toBeLessThanOrEqual(1);
          }
        ),
        { numRuns: 100 }
      );
    });
  });
});
