/**
 * Tests for localStorage utility functions
 * Requirements: 7.4
 */

import { describe, it, expect, beforeEach, vi } from 'vitest';
import {
  saveNoiseParams,
  loadNoiseParams,
  saveTimeScale,
  loadTimeScale,
  saveShowComparison,
  loadShowComparison,
  saveInitialState,
  loadInitialState,
  clearAllStoredData,
} from '../utils/localStorage';
import type { NoiseParameters, QuantumState } from '../types';

describe('localStorage utilities', () => {
  beforeEach(() => {
    // Clear localStorage before each test
    localStorage.clear();
    // Clear any mocks
    vi.clearAllMocks();
  });

  describe('Noise Parameters', () => {
    it('should save and load noise parameters', () => {
      const params: NoiseParameters = {
        T1: 50.0,
        T2: 25.0,
        depolarizingRate: 0.01,
        readoutError: 0.05,
      };

      saveNoiseParams(params);
      const loaded = loadNoiseParams();

      expect(loaded).toEqual(params);
    });

    it('should return null when no noise parameters are stored', () => {
      const loaded = loadNoiseParams();
      expect(loaded).toBeNull();
    });

    it('should return null for invalid noise parameters', () => {
      localStorage.setItem('qfrag_noise_params', '{"invalid": "data"}');
      const loaded = loadNoiseParams();
      expect(loaded).toBeNull();
    });

    it('should handle malformed JSON gracefully', () => {
      localStorage.setItem('qfrag_noise_params', 'not valid json');
      const loaded = loadNoiseParams();
      expect(loaded).toBeNull();
    });
  });

  describe('Time Scale', () => {
    it('should save and load time scale', () => {
      const timeScale = 2.5;

      saveTimeScale(timeScale);
      const loaded = loadTimeScale();

      expect(loaded).toBe(timeScale);
    });

    it('should return null when no time scale is stored', () => {
      const loaded = loadTimeScale();
      expect(loaded).toBeNull();
    });

    it('should return null for invalid time scale', () => {
      localStorage.setItem('qfrag_time_scale', 'not a number');
      const loaded = loadTimeScale();
      expect(loaded).toBeNull();
    });

    it('should return null for negative time scale', () => {
      localStorage.setItem('qfrag_time_scale', '-1');
      const loaded = loadTimeScale();
      expect(loaded).toBeNull();
    });

    it('should return null for zero time scale', () => {
      localStorage.setItem('qfrag_time_scale', '0');
      const loaded = loadTimeScale();
      expect(loaded).toBeNull();
    });
  });

  describe('Show Comparison Toggle', () => {
    it('should save and load show comparison as true', () => {
      saveShowComparison(true);
      const loaded = loadShowComparison();
      expect(loaded).toBe(true);
    });

    it('should save and load show comparison as false', () => {
      saveShowComparison(false);
      const loaded = loadShowComparison();
      expect(loaded).toBe(false);
    });

    it('should return null when no show comparison is stored', () => {
      const loaded = loadShowComparison();
      expect(loaded).toBeNull();
    });
  });

  describe('Initial Quantum State', () => {
    it('should save and load initial quantum state', () => {
      const state: QuantumState = {
        alpha: { real: 0.707, imag: 0.0 },
        beta: { real: 0.707, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.0,
      };

      saveInitialState(state);
      const loaded = loadInitialState();

      expect(loaded).toEqual(state);
    });

    it('should return null when no initial state is stored', () => {
      const loaded = loadInitialState();
      expect(loaded).toBeNull();
    });

    it('should return null for invalid quantum state', () => {
      localStorage.setItem('qfrag_initial_state', '{"invalid": "data"}');
      const loaded = loadInitialState();
      expect(loaded).toBeNull();
    });

    it('should return null for malformed JSON', () => {
      localStorage.setItem('qfrag_initial_state', 'not valid json');
      const loaded = loadInitialState();
      expect(loaded).toBeNull();
    });
  });

  describe('Clear All Data', () => {
    it('should clear all stored simulator data', () => {
      // Store some data
      saveNoiseParams({
        T1: 50.0,
        T2: 25.0,
        depolarizingRate: 0.01,
        readoutError: 0.05,
      });
      saveTimeScale(2.0);
      saveShowComparison(true);
      saveInitialState({
        alpha: { real: 1.0, imag: 0.0 },
        beta: { real: 0.0, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.0,
      });

      // Clear all data
      clearAllStoredData();

      // Verify all data is cleared
      expect(loadNoiseParams()).toBeNull();
      expect(loadTimeScale()).toBeNull();
      expect(loadShowComparison()).toBeNull();
      expect(loadInitialState()).toBeNull();
    });
  });

  describe('Error Handling', () => {
    it('should handle localStorage quota exceeded gracefully', () => {
      // Mock localStorage.setItem to throw QuotaExceededError
      const setItemSpy = vi.spyOn(Storage.prototype, 'setItem');
      const quotaError = new Error('QuotaExceededError');
      quotaError.name = 'QuotaExceededError';
      setItemSpy.mockImplementationOnce(() => {
        throw quotaError;
      });

      // Should not throw
      expect(() => {
        saveNoiseParams({
          T1: 50.0,
          T2: 25.0,
          depolarizingRate: 0.01,
          readoutError: 0.05,
        });
      }).not.toThrow();

      setItemSpy.mockRestore();
    });

    it('should handle localStorage disabled gracefully', () => {
      // Mock localStorage.setItem to throw
      const setItemSpy = vi.spyOn(Storage.prototype, 'setItem');
      setItemSpy.mockImplementationOnce(() => {
        throw new Error('localStorage is disabled');
      });

      // Should not throw
      expect(() => {
        saveTimeScale(2.0);
      }).not.toThrow();

      setItemSpy.mockRestore();
    });

    it('should handle localStorage.getItem errors gracefully', () => {
      // Mock localStorage.getItem to throw
      const getItemSpy = vi.spyOn(Storage.prototype, 'getItem');
      getItemSpy.mockImplementationOnce(() => {
        throw new Error('localStorage error');
      });

      // Should return null instead of throwing
      const loaded = loadNoiseParams();
      expect(loaded).toBeNull();

      getItemSpy.mockRestore();
    });
  });
});
