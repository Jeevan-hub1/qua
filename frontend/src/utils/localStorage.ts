/**
 * localStorage utility for persisting simulator state
 * Handles save/load operations with error handling for quota exceeded, disabled storage, etc.
 * Requirements: 7.4
 */

import type { NoiseParameters, QuantumState } from '../types';

const STORAGE_KEYS = {
  NOISE_PARAMS: 'qfrag_noise_params',
  TIME_SCALE: 'qfrag_time_scale',
  SHOW_COMPARISON: 'qfrag_show_comparison',
  INITIAL_STATE: 'qfrag_initial_state',
} as const;

/**
 * Check if localStorage is available and working
 */
function isLocalStorageAvailable(): boolean {
  try {
    const testKey = '__qfrag_test__';
    localStorage.setItem(testKey, 'test');
    localStorage.removeItem(testKey);
    return true;
  } catch {
    return false;
  }
}

/**
 * Save noise parameters to localStorage
 */
export function saveNoiseParams(params: NoiseParameters): void {
  if (!isLocalStorageAvailable()) {
    console.warn('localStorage is not available, skipping save');
    return;
  }

  try {
    localStorage.setItem(STORAGE_KEYS.NOISE_PARAMS, JSON.stringify(params));
  } catch (error) {
    console.error('Failed to save noise parameters:', error);
    // Handle quota exceeded or other errors gracefully
    if (error instanceof Error && error.name === 'QuotaExceededError') {
      console.warn('localStorage quota exceeded, clearing old data');
      // Try to clear and retry
      try {
        localStorage.clear();
        localStorage.setItem(STORAGE_KEYS.NOISE_PARAMS, JSON.stringify(params));
      } catch {
        console.error('Failed to save even after clearing localStorage');
      }
    }
  }
}

/**
 * Load noise parameters from localStorage
 */
export function loadNoiseParams(): NoiseParameters | null {
  if (!isLocalStorageAvailable()) {
    return null;
  }

  try {
    const stored = localStorage.getItem(STORAGE_KEYS.NOISE_PARAMS);
    if (!stored) {
      return null;
    }

    const params = JSON.parse(stored) as NoiseParameters;
    
    // Validate the loaded data
    if (
      typeof params.T1 === 'number' &&
      typeof params.T2 === 'number' &&
      typeof params.depolarizingRate === 'number' &&
      typeof params.readoutError === 'number'
    ) {
      return params;
    }

    console.warn('Invalid noise parameters in localStorage, ignoring');
    return null;
  } catch (error) {
    console.error('Failed to load noise parameters:', error);
    return null;
  }
}

/**
 * Save time scale to localStorage
 */
export function saveTimeScale(timeScale: number): void {
  if (!isLocalStorageAvailable()) {
    return;
  }

  try {
    localStorage.setItem(STORAGE_KEYS.TIME_SCALE, timeScale.toString());
  } catch (error) {
    console.error('Failed to save time scale:', error);
  }
}

/**
 * Load time scale from localStorage
 */
export function loadTimeScale(): number | null {
  if (!isLocalStorageAvailable()) {
    return null;
  }

  try {
    const stored = localStorage.getItem(STORAGE_KEYS.TIME_SCALE);
    if (!stored) {
      return null;
    }

    const timeScale = parseFloat(stored);
    if (isNaN(timeScale) || timeScale <= 0) {
      console.warn('Invalid time scale in localStorage, ignoring');
      return null;
    }

    return timeScale;
  } catch (error) {
    console.error('Failed to load time scale:', error);
    return null;
  }
}

/**
 * Save show comparison toggle to localStorage
 */
export function saveShowComparison(showComparison: boolean): void {
  if (!isLocalStorageAvailable()) {
    return;
  }

  try {
    localStorage.setItem(STORAGE_KEYS.SHOW_COMPARISON, showComparison.toString());
  } catch (error) {
    console.error('Failed to save show comparison:', error);
  }
}

/**
 * Load show comparison toggle from localStorage
 */
export function loadShowComparison(): boolean | null {
  if (!isLocalStorageAvailable()) {
    return null;
  }

  try {
    const stored = localStorage.getItem(STORAGE_KEYS.SHOW_COMPARISON);
    if (!stored) {
      return null;
    }

    return stored === 'true';
  } catch (error) {
    console.error('Failed to load show comparison:', error);
    return null;
  }
}

/**
 * Save initial quantum state to localStorage (optional)
 */
export function saveInitialState(state: QuantumState): void {
  if (!isLocalStorageAvailable()) {
    return;
  }

  try {
    localStorage.setItem(STORAGE_KEYS.INITIAL_STATE, JSON.stringify(state));
  } catch (error) {
    console.error('Failed to save initial state:', error);
  }
}

/**
 * Load initial quantum state from localStorage (optional)
 */
export function loadInitialState(): QuantumState | null {
  if (!isLocalStorageAvailable()) {
    return null;
  }

  try {
    const stored = localStorage.getItem(STORAGE_KEYS.INITIAL_STATE);
    if (!stored) {
      return null;
    }

    const state = JSON.parse(stored) as QuantumState;
    
    // Validate the loaded data
    if (
      state.alpha &&
      typeof state.alpha.real === 'number' &&
      typeof state.alpha.imag === 'number' &&
      state.beta &&
      typeof state.beta.real === 'number' &&
      typeof state.beta.imag === 'number' &&
      typeof state.coherence === 'number' &&
      typeof state.timestamp === 'number'
    ) {
      return state;
    }

    console.warn('Invalid quantum state in localStorage, ignoring');
    return null;
  } catch (error) {
    console.error('Failed to load initial state:', error);
    return null;
  }
}

/**
 * Clear all stored simulator data
 */
export function clearAllStoredData(): void {
  if (!isLocalStorageAvailable()) {
    return;
  }

  try {
    Object.values(STORAGE_KEYS).forEach(key => {
      localStorage.removeItem(key);
    });
  } catch (error) {
    console.error('Failed to clear stored data:', error);
  }
}
