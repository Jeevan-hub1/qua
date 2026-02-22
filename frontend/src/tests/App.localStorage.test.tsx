/**
 * Integration tests for localStorage persistence in App component
 * Requirements: 7.4
 * 
 * Note: These tests verify the localStorage integration logic without rendering
 * the full App component to avoid Three.js/ResizeObserver test environment issues.
 */

import { describe, it, expect, beforeEach, afterEach } from 'vitest';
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

describe('App localStorage persistence integration', () => {
  beforeEach(() => {
    // Clear localStorage before each test
    clearAllStoredData();
  });

  afterEach(() => {
    // Clean up after each test
    clearAllStoredData();
  });

  it('should persist and restore noise parameters', () => {
    const params: NoiseParameters = {
      T1: 75.0,
      T2: 37.5,
      depolarizingRate: 0.008,
      readoutError: 0.03,
    };

    // Simulate saving noise parameters (as App would do)
    saveNoiseParams(params);

    // Simulate loading on next mount (as App would do)
    const loaded = loadNoiseParams();

    expect(loaded).toEqual(params);
  });

  it('should persist and restore time scale', () => {
    const timeScale = 2.5;

    // Simulate saving time scale (as App would do)
    saveTimeScale(timeScale);

    // Simulate loading on next mount (as App would do)
    const loaded = loadTimeScale();

    expect(loaded).toBe(timeScale);
  });

  it('should persist and restore show comparison toggle', () => {
    // Test with false
    saveShowComparison(false);
    let loaded = loadShowComparison();
    expect(loaded).toBe(false);

    // Test with true
    saveShowComparison(true);
    loaded = loadShowComparison();
    expect(loaded).toBe(true);
  });

  it('should persist and restore initial quantum state', () => {
    const state: QuantumState = {
      alpha: { real: 1.0, imag: 0.0 },
      beta: { real: 0.0, imag: 0.0 },
      coherence: 1.0,
      timestamp: 0.0,
    };

    // Simulate saving initial state (as App would do)
    saveInitialState(state);

    // Simulate loading on next mount (as App would do)
    const loaded = loadInitialState();

    expect(loaded).toEqual(state);
  });

  it('should handle missing localStorage data gracefully', () => {
    // Ensure localStorage is empty
    clearAllStoredData();

    // All load functions should return null for missing data
    expect(loadNoiseParams()).toBeNull();
    expect(loadTimeScale()).toBeNull();
    expect(loadShowComparison()).toBeNull();
    expect(loadInitialState()).toBeNull();
  });

  it('should handle corrupted localStorage data gracefully', () => {
    // Set up corrupted data in localStorage
    localStorage.setItem('qfrag_noise_params', 'corrupted data');
    localStorage.setItem('qfrag_time_scale', 'not a number');
    localStorage.setItem('qfrag_show_comparison', 'invalid');
    localStorage.setItem('qfrag_initial_state', '{invalid json}');

    // Noise params and initial state should return null for corrupted data
    expect(loadNoiseParams()).toBeNull();
    expect(loadTimeScale()).toBeNull();
    expect(loadInitialState()).toBeNull();
    
    // Show comparison returns false for invalid string (not "true")
    expect(loadShowComparison()).toBe(false);
  });

  it('should persist multiple state changes in sequence', () => {
    // Simulate a sequence of state changes
    const params1: NoiseParameters = {
      T1: 50.0,
      T2: 25.0,
      depolarizingRate: 0.01,
      readoutError: 0.05,
    };
    saveNoiseParams(params1);
    saveTimeScale(1.0);
    saveShowComparison(true);

    // Verify first set of values
    expect(loadNoiseParams()).toEqual(params1);
    expect(loadTimeScale()).toBe(1.0);
    expect(loadShowComparison()).toBe(true);

    // Update with new values
    const params2: NoiseParameters = {
      T1: 100.0,
      T2: 50.0,
      depolarizingRate: 0.005,
      readoutError: 0.02,
    };
    saveNoiseParams(params2);
    saveTimeScale(3.0);
    saveShowComparison(false);

    // Verify updated values
    expect(loadNoiseParams()).toEqual(params2);
    expect(loadTimeScale()).toBe(3.0);
    expect(loadShowComparison()).toBe(false);
  });

  it('should clear all stored data', () => {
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
