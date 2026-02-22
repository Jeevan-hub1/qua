/**
 * API service for communicating with the Q-FRAG backend
 * Feature: quantum-fragility-simulator
 */

import type {
  StateInitRequest,
  StateInitResponse,
  StateEvolveRequest,
  StateEvolveResponse,
  MeasurementRequest,
  MeasurementResponse,
  SimulatorConfig,
} from '../types';
import { toBlochVector } from '../utils/quantum';

const API_BASE_URL = '/api';
const REQUEST_TIMEOUT = 5000; // 5 seconds
const MAX_RETRIES = 3; // Maximum number of retry attempts
const RETRY_DELAY = 1000; // Initial retry delay in milliseconds

class APIError extends Error {
  constructor(
    message: string,
    public statusCode?: number,
    public details?: unknown
  ) {
    super(message);
    this.name = 'APIError';
  }
}

/**
 * Sleep for a specified duration
 */
function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

/**
 * Determine if an error is retryable
 */
function isRetryableError(error: unknown): boolean {
  if (error instanceof APIError) {
    // Retry on network errors and 5xx server errors
    if (!error.statusCode) return true; // Network error
    if (error.statusCode >= 500 && error.statusCode < 600) return true; // Server error
    if (error.statusCode === 429) return true; // Rate limit - retry after delay
  }
  return false;
}

/**
 * Generic fetch wrapper with timeout and error handling
 */
async function fetchWithTimeout(
  url: string,
  options: RequestInit = {},
  timeout = REQUEST_TIMEOUT
): Promise<Response> {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeout);

  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new APIError(
        errorData.message || `HTTP ${response.status}: ${response.statusText}`,
        response.status,
        errorData
      );
    }

    return response;
  } catch (error) {
    clearTimeout(timeoutId);

    if (error instanceof APIError) {
      throw error;
    }

    if (error instanceof Error) {
      if (error.name === 'AbortError') {
        throw new APIError('Request timeout - server took too long to respond');
      }
      throw new APIError(`Network error: ${error.message}`);
    }

    throw new APIError('Unknown error occurred');
  }
}

/**
 * Fetch with automatic retry logic for transient failures
 */
async function fetchWithRetry(
  url: string,
  options: RequestInit = {},
  timeout = REQUEST_TIMEOUT,
  maxRetries = MAX_RETRIES
): Promise<Response> {
  let lastError: Error | undefined;

  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      return await fetchWithTimeout(url, options, timeout);
    } catch (error) {
      lastError = error as Error;

      // Don't retry if this is the last attempt or error is not retryable
      if (attempt === maxRetries || !isRetryableError(error)) {
        throw error;
      }

      // Calculate exponential backoff delay
      const delay = RETRY_DELAY * Math.pow(2, attempt);
      console.warn(
        `Request failed (attempt ${attempt + 1}/${maxRetries + 1}), retrying in ${delay}ms...`,
        error
      );

      await sleep(delay);
    }
  }

  // This should never be reached, but TypeScript needs it
  throw lastError || new APIError('Max retries exceeded');
}

/**
 * Initialize a quantum state
 */
export async function initializeState(request: StateInitRequest): Promise<StateInitResponse> {
  const response = await fetchWithRetry(`${API_BASE_URL}/state/initialize`, {
    method: 'POST',
    body: JSON.stringify(request),
  });

  return response.json();
}

/**
 * Evolve quantum state forward in time with noise
 */
export async function evolveState(request: StateEvolveRequest): Promise<StateEvolveResponse> {
  const response = await fetchWithRetry(`${API_BASE_URL}/state/evolve`, {
    method: 'POST',
    body: JSON.stringify(request),
  });

  const data = await response.json();
  
  // Compute Bloch coordinates locally if not provided by backend
  // This reduces payload size by ~40 bytes per response
  if (!data.bloch_coords) {
    data.bloch_coords = toBlochVector(data.final_state);
  }
  
  return data;
}

/**
 * Perform measurement on quantum state
 */
export async function measureState(request: MeasurementRequest): Promise<MeasurementResponse> {
  const response = await fetchWithRetry(`${API_BASE_URL}/state/measure`, {
    method: 'POST',
    body: JSON.stringify(request),
  });

  return response.json();
}

/**
 * Export current simulator configuration
 */
export function exportConfiguration(config: SimulatorConfig): void {
  const jsonString = JSON.stringify(config, null, 2);
  const blob = new Blob([jsonString], { type: 'application/json' });
  const url = URL.createObjectURL(blob);

  const link = document.createElement('a');
  link.href = url;
  link.download = `q-frag-config-${Date.now()}.json`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);

  URL.revokeObjectURL(url);
}

/**
 * Import simulator configuration from JSON file
 */
export async function importConfiguration(file: File): Promise<SimulatorConfig> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();

    reader.onload = (event) => {
      try {
        const content = event.target?.result as string;
        const config = JSON.parse(content) as SimulatorConfig;

        // Basic validation
        if (!config.version || !config.initial_state || !config.noise_parameters) {
          throw new Error('Invalid configuration file: missing required fields');
        }

        resolve(config);
      } catch (error) {
        reject(
          new APIError(
            `Failed to parse configuration file: ${error instanceof Error ? error.message : 'Unknown error'}`
          )
        );
      }
    };

    reader.onerror = () => {
      reject(new APIError('Failed to read configuration file'));
    };

    reader.readAsText(file);
  });
}

export { APIError };
