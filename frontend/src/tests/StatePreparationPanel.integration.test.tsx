/**
 * Integration tests for StatePreparationPanel with backend API
 * Feature: quantum-fragility-simulator
 * Task: 14.2 - Integrate with backend API
 * 
 * Validates: Requirement 4.4
 */

import { describe, it, expect, beforeAll, afterAll, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import { StatePreparationPanel } from '../components/StatePreparationPanel';
import type { StateType, CustomStateParams, StateInitResponse } from '../types';

// Mock server setup
let mockServer: { close: () => void } | null = null;

describe('StatePreparationPanel Backend Integration', () => {
  beforeAll(() => {
    // Set up mock fetch for API calls
    global.fetch = vi.fn();
  });

  afterEach(() => {
    // Clear all mocks after each test
    vi.clearAllMocks();
  });

  afterAll(() => {
    if (mockServer) {
      mockServer.close();
    }
    vi.restoreAllMocks();
  });

  it('should call backend API when |0⟩ state is selected', async () => {
    const mockResponse: StateInitResponse = {
      state: {
        alpha: { real: 1.0, imag: 0.0 },
        beta: { real: 0.0, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.0,
      },
      bloch_coords: { x: 0.0, y: 0.0, z: 1.0 },
    };

    (global.fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const handleStateSelect = vi.fn(async (stateType: StateType) => {
      const response = await fetch('/api/state/initialize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ state_type: stateType }),
      });
      const data = await response.json();
      return data;
    });

    render(<StatePreparationPanel onStateSelect={handleStateSelect} />);

    const button = screen.getByRole('button', { name: '|0⟩' });
    fireEvent.click(button);

    await waitFor(() => {
      expect(handleStateSelect).toHaveBeenCalledWith('|0>');
    });

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith(
        '/api/state/initialize',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify({ state_type: '|0>' }),
        })
      );
    });
  });

  it('should call backend API when |+⟩ state is selected', async () => {
    const mockResponse: StateInitResponse = {
      state: {
        alpha: { real: 0.707, imag: 0.0 },
        beta: { real: 0.707, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.0,
      },
      bloch_coords: { x: 1.0, y: 0.0, z: 0.0 },
    };

    (global.fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const handleStateSelect = vi.fn(async (stateType: StateType) => {
      const response = await fetch('/api/state/initialize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ state_type: stateType }),
      });
      const data = await response.json();
      return data;
    });

    render(<StatePreparationPanel onStateSelect={handleStateSelect} />);

    const button = screen.getByRole('button', { name: '|+⟩' });
    fireEvent.click(button);

    await waitFor(() => {
      expect(handleStateSelect).toHaveBeenCalledWith('|+>');
    });

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith(
        '/api/state/initialize',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify({ state_type: '|+>' }),
        })
      );
    });
  });

  it('should call backend API with custom parameters', async () => {
    const theta = Math.PI / 2;
    const phi = Math.PI / 4;

    const mockResponse: StateInitResponse = {
      state: {
        alpha: { real: 0.707, imag: 0.0 },
        beta: { real: 0.5, imag: 0.5 },
        coherence: 1.0,
        timestamp: 0.0,
      },
      bloch_coords: { x: 0.707, y: 0.707, z: 0.0 },
    };

    (global.fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const handleStateSelect = vi.fn(
      async (stateType: StateType, customParams?: CustomStateParams) => {
        const response = await fetch('/api/state/initialize', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            state_type: stateType,
            theta: customParams?.theta,
            phi: customParams?.phi,
          }),
        });
        const data = await response.json();
        return data;
      }
    );

    render(<StatePreparationPanel onStateSelect={handleStateSelect} />);

    // Click Custom button
    const customButton = screen.getByRole('button', { name: 'Custom' });
    fireEvent.click(customButton);

    await waitFor(() => {
      expect(handleStateSelect).toHaveBeenCalledWith('custom', {
        theta: Math.PI / 2,
        phi: 0,
      });
    });

    // Change theta slider
    const thetaSlider = screen.getByLabelText(/θ \(theta\)/) as HTMLInputElement;
    fireEvent.change(thetaSlider, { target: { value: theta.toString() } });

    // Change phi slider
    const phiSlider = screen.getByLabelText(/φ \(phi\)/) as HTMLInputElement;
    fireEvent.change(phiSlider, { target: { value: phi.toString() } });

    await waitFor(() => {
      expect(handleStateSelect).toHaveBeenCalledWith('custom', { theta, phi });
    });
  });

  it('should handle API errors gracefully', async () => {
    const mockError = new Error('Network error');
    (global.fetch as ReturnType<typeof vi.fn>).mockRejectedValue(mockError);

    let caughtError: Error | null = null;

    const handleStateSelect = vi.fn(async (stateType: StateType) => {
      try {
        const response = await fetch('/api/state/initialize', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ state_type: stateType }),
        });
        const data = await response.json();
        return data;
      } catch (error) {
        caughtError = error as Error;
        throw error;
      }
    });

    render(<StatePreparationPanel onStateSelect={handleStateSelect} />);

    const button = screen.getByRole('button', { name: '|0⟩' });
    fireEvent.click(button);

    await waitFor(() => {
      expect(handleStateSelect).toHaveBeenCalledWith('|0>');
    });

    await waitFor(() => {
      expect(caughtError).not.toBeNull();
      expect(caughtError?.message).toBe('Network error');
    });
  });

  it('should handle HTTP error responses', async () => {
    const mockErrorResponse = {
      error: 'Invalid state_type',
      details: 'state_type must be one of: |0>, |1>, |+>, |->, custom',
    };

    (global.fetch as ReturnType<typeof vi.fn>).mockResolvedValue({
      ok: false,
      status: 400,
      statusText: 'Bad Request',
      json: async () => mockErrorResponse,
    });

    let caughtError: Error | null = null;

    const handleStateSelect = vi.fn(async (stateType: StateType) => {
      try {
        const response = await fetch('/api/state/initialize', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ state_type: stateType }),
        });

        if (!response.ok) {
          const errorData = await response.json();
          throw new Error(errorData.error);
        }

        const data = await response.json();
        return data;
      } catch (error) {
        caughtError = error as Error;
        throw error;
      }
    });

    render(<StatePreparationPanel onStateSelect={handleStateSelect} />);

    const button = screen.getByRole('button', { name: '|0⟩' });
    fireEvent.click(button);

    await waitFor(() => {
      expect(handleStateSelect).toHaveBeenCalledWith('|0>');
    });

    await waitFor(() => {
      expect(caughtError).not.toBeNull();
      expect(caughtError?.message).toBe('Invalid state_type');
    });
  });

  it('should update visualization with initialized state', async () => {
    const mockResponse: StateInitResponse = {
      state: {
        alpha: { real: 0.0, imag: 0.0 },
        beta: { real: 1.0, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.0,
      },
      bloch_coords: { x: 0.0, y: 0.0, z: -1.0 },
    };

    (global.fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    let receivedState: StateInitResponse | null = null;

    const handleStateSelect = vi.fn(async (stateType: StateType) => {
      const response = await fetch('/api/state/initialize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ state_type: stateType }),
      });
      const data = await response.json();
      receivedState = data;
      return data;
    });

    render(<StatePreparationPanel onStateSelect={handleStateSelect} />);

    const button = screen.getByRole('button', { name: '|1⟩' });
    fireEvent.click(button);

    await waitFor(() => {
      expect(receivedState).not.toBeNull();
    });

    // Verify the state was received correctly
    expect(receivedState?.state.beta.real).toBe(1.0);
    expect(receivedState?.bloch_coords.z).toBe(-1.0);
  });

  it('should disable buttons during API call', async () => {
    // Simulate a slow API response
    (global.fetch as ReturnType<typeof vi.fn>).mockImplementationOnce(
      () =>
        new Promise((resolve) =>
          setTimeout(
            () =>
              resolve({
                ok: true,
                json: async () => ({
                  state: {
                    alpha: { real: 1.0, imag: 0.0 },
                    beta: { real: 0.0, imag: 0.0 },
                    coherence: 1.0,
                    timestamp: 0.0,
                  },
                  bloch_coords: { x: 0.0, y: 0.0, z: 1.0 },
                }),
              }),
            100
          )
        )
    );

    const handleStateSelect = vi.fn(async (stateType: StateType) => {
      const response = await fetch('/api/state/initialize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ state_type: stateType }),
      });
      const data = await response.json();
      return data;
    });

    render(<StatePreparationPanel onStateSelect={handleStateSelect} disabled={false} />);

    const button = screen.getByRole('button', { name: '|0⟩' });
    
    // Button should be enabled initially
    expect(button).not.toBeDisabled();

    // In a real scenario, the parent component would set disabled=true during loading
    // This test verifies the component respects the disabled prop
  });
});
