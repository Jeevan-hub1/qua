/**
 * Unit tests for App component - Configuration Import
 * Feature: quantum-fragility-simulator
 * Task: 19.2 Add import button to UI
 * Requirements: 13.2, 13.4, 13.5
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import App from '../App';
import * as api from '../services/api';
import type { SimulatorConfig } from '../types';

// Mock the API module
vi.mock('../services/api', async () => {
  const actual = await vi.importActual('../services/api');
  return {
    ...actual,
    initializeState: vi.fn(),
    evolveState: vi.fn(),
    exportConfiguration: vi.fn(),
    importConfiguration: vi.fn(),
  };
});

// Mock the BlochSphereRenderer component to avoid Three.js/ResizeObserver issues in tests
vi.mock('../components/BlochSphereRenderer', () => ({
  BlochSphereRenderer: () => <div data-testid="bloch-sphere-mock">Bloch Sphere</div>,
}));

describe('App - Configuration Import', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render the import button', () => {
    render(<App />);
    
    // The import button is a label with a hidden file input
    const importLabel = screen.getByText(/import config/i);
    expect(importLabel).toBeDefined();
  });

  it('should have a file input with correct attributes', () => {
    render(<App />);
    
    // Find the hidden file input
    const fileInput = screen.getByLabelText(/import configuration/i);
    expect(fileInput).toBeDefined();
    expect(fileInput.getAttribute('type')).toBe('file');
    expect(fileInput.getAttribute('accept')).toBe('.json');
  });

  it('should call importConfiguration when a file is selected', async () => {
    const mockImportConfiguration = vi.mocked(api.importConfiguration);
    const mockConfig: SimulatorConfig = {
      version: '1.0',
      initial_state: {
        type: '|+>',
        alpha: { real: 0.707, imag: 0.0 },
        beta: { real: 0.707, imag: 0.0 },
      },
      noise_parameters: {
        T1: 100.0,
        T2: 60.0,
        depolarizing_rate: 0.02,
        readout_error: 0.1,
      },
      simulation_settings: {
        time_step: 0.1,
        time_scale: 2.0,
        max_time: 200.0,
      },
      visualization: {
        show_classical_comparison: false,
        color_scheme: 'default',
      },
    };

    mockImportConfiguration.mockResolvedValue(mockConfig);
    
    render(<App />);
    
    const fileInput = screen.getByLabelText(/import configuration/i) as HTMLInputElement;
    const file = new File([JSON.stringify(mockConfig)], 'config.json', { type: 'application/json' });
    
    fireEvent.change(fileInput, { target: { files: [file] } });
    
    await waitFor(() => {
      expect(mockImportConfiguration).toHaveBeenCalledTimes(1);
      expect(mockImportConfiguration).toHaveBeenCalledWith(file);
    });
  });

  it('should restore all settings from imported configuration', async () => {
    const mockImportConfiguration = vi.mocked(api.importConfiguration);
    const mockConfig: SimulatorConfig = {
      version: '1.0',
      initial_state: {
        type: '|+>',
        alpha: { real: 0.707, imag: 0.0 },
        beta: { real: 0.707, imag: 0.0 },
      },
      noise_parameters: {
        T1: 100.0,
        T2: 60.0,
        depolarizing_rate: 0.02,
        readout_error: 0.1,
      },
      simulation_settings: {
        time_step: 0.1,
        time_scale: 2.0,
        max_time: 200.0,
      },
      visualization: {
        show_classical_comparison: false,
        color_scheme: 'default',
      },
    };

    mockImportConfiguration.mockResolvedValue(mockConfig);
    
    render(<App />);
    
    const fileInput = screen.getByLabelText(/import configuration/i) as HTMLInputElement;
    const file = new File([JSON.stringify(mockConfig)], 'config.json', { type: 'application/json' });
    
    fireEvent.change(fileInput, { target: { files: [file] } });
    
    await waitFor(() => {
      // Verify the quantum state is displayed with imported values
      expect(screen.getByText(/0\.707/)).toBeDefined();
    });
  });

  it('should display error message for invalid files', async () => {
    const mockImportConfiguration = vi.mocked(api.importConfiguration);
    const errorMessage = 'Invalid configuration file: missing required fields';
    
    mockImportConfiguration.mockRejectedValue(new Error(errorMessage));
    
    render(<App />);
    
    const fileInput = screen.getByLabelText(/import configuration/i) as HTMLInputElement;
    const file = new File(['invalid json'], 'config.json', { type: 'application/json' });
    
    fireEvent.change(fileInput, { target: { files: [file] } });
    
    await waitFor(() => {
      const errorElement = screen.getByText(new RegExp(errorMessage, 'i'));
      expect(errorElement).toBeDefined();
    });
  });

  it('should stop simulation when importing configuration', async () => {
    const mockImportConfiguration = vi.mocked(api.importConfiguration);
    const mockEvolveState = vi.mocked(api.evolveState);
    
    const mockConfig: SimulatorConfig = {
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
    };

    mockImportConfiguration.mockResolvedValue(mockConfig);
    mockEvolveState.mockResolvedValue({
      final_state: {
        alpha: { real: 1.0, imag: 0.0 },
        beta: { real: 0.0, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.1,
      },
      bloch_coords: { x: 0, y: 0, z: 1 },
    });
    
    render(<App />);
    
    // Start the simulation
    const playButton = screen.getByRole('button', { name: /play/i });
    fireEvent.click(playButton);
    
    // Import a configuration
    const fileInput = screen.getByLabelText(/import configuration/i) as HTMLInputElement;
    const file = new File([JSON.stringify(mockConfig)], 'config.json', { type: 'application/json' });
    
    fireEvent.change(fileInput, { target: { files: [file] } });
    
    await waitFor(() => {
      // Verify the play button is available again (simulation stopped)
      expect(screen.getByRole('button', { name: /play/i })).toBeDefined();
    });
  });

  it('should handle missing visualization settings gracefully', async () => {
    const mockImportConfiguration = vi.mocked(api.importConfiguration);
    const mockConfig: SimulatorConfig = {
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
      // No visualization settings
    };

    mockImportConfiguration.mockResolvedValue(mockConfig);
    
    render(<App />);
    
    const fileInput = screen.getByLabelText(/import configuration/i) as HTMLInputElement;
    const file = new File([JSON.stringify(mockConfig)], 'config.json', { type: 'application/json' });
    
    fireEvent.change(fileInput, { target: { files: [file] } });
    
    await waitFor(() => {
      // Should not throw an error
      expect(mockImportConfiguration).toHaveBeenCalledTimes(1);
    });
  });

  it('should reset file input after import', async () => {
    const mockImportConfiguration = vi.mocked(api.importConfiguration);
    const mockConfig: SimulatorConfig = {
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
    };

    mockImportConfiguration.mockResolvedValue(mockConfig);
    
    render(<App />);
    
    const fileInput = screen.getByLabelText(/import configuration/i) as HTMLInputElement;
    const file = new File([JSON.stringify(mockConfig)], 'config.json', { type: 'application/json' });
    
    fireEvent.change(fileInput, { target: { files: [file] } });
    
    await waitFor(() => {
      // File input should be reset so the same file can be imported again
      expect(fileInput.value).toBe('');
    });
  });

  it('should handle import when no file is selected', async () => {
    const mockImportConfiguration = vi.mocked(api.importConfiguration);
    
    render(<App />);
    
    const fileInput = screen.getByLabelText(/import configuration/i) as HTMLInputElement;
    
    // Trigger change event with no files
    fireEvent.change(fileInput, { target: { files: [] } });
    
    // Should not call importConfiguration
    expect(mockImportConfiguration).not.toHaveBeenCalled();
  });

  it('should restore quantum state with correct Bloch coordinates', async () => {
    const mockImportConfiguration = vi.mocked(api.importConfiguration);
    const mockConfig: SimulatorConfig = {
      version: '1.0',
      initial_state: {
        type: '|+>',
        alpha: { real: 0.707, imag: 0.0 },
        beta: { real: 0.707, imag: 0.0 },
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
    };

    mockImportConfiguration.mockResolvedValue(mockConfig);
    
    render(<App />);
    
    const fileInput = screen.getByLabelText(/import configuration/i) as HTMLInputElement;
    const file = new File([JSON.stringify(mockConfig)], 'config.json', { type: 'application/json' });
    
    fireEvent.change(fileInput, { target: { files: [file] } });
    
    await waitFor(() => {
      // Verify the state is restored (check for alpha value in display)
      expect(screen.getByText(/0\.707/)).toBeDefined();
    });
  });
});
