/**
 * Unit tests for App component - Configuration Export
 * Feature: quantum-fragility-simulator
 * Task: 19.1 Add export button to UI
 * Requirements: 13.1, 13.3
 */8 

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import App from '../App';
import * as api from '../services/api';

// Mock the API module
vi.mock('../services/api', async () => {
  const actual = await vi.importActual('../services/api');
  return {
    ...actual,
    initializeState: vi.fn(),
    evolveState: vi.fn(),
    exportConfiguration: vi.fn(),
  };
});

// Mock the BlochSphereRenderer component to avoid Three.js/ResizeObserver issues in tests
vi.mock('../components/BlochSphereRenderer', () => ({
  BlochSphereRenderer: () => <div data-testid="bloch-sphere-mock">Bloch Sphere</div>,
}));

describe('App - Configuration Export', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render the export button', () => {
    render(<App />);
    
    const exportButton = screen.getByRole('button', { name: /export configuration/i });
    expect(exportButton).toBeDefined();
    expect(exportButton.textContent).toContain('Export Config');
  });

  it('should call exportConfiguration when export button is clicked', () => {
    const mockExportConfiguration = vi.mocked(api.exportConfiguration);
    
    render(<App />);
    
    const exportButton = screen.getByRole('button', { name: /export configuration/i });
    fireEvent.click(exportButton);
    
    // Verify exportConfiguration was called
    expect(mockExportConfiguration).toHaveBeenCalledTimes(1);
  });

  it('should export configuration with all required fields', () => {
    const mockExportConfiguration = vi.mocked(api.exportConfiguration);
    
    render(<App />);
    
    const exportButton = screen.getByRole('button', { name: /export configuration/i });
    fireEvent.click(exportButton);
    
    // Get the configuration object passed to exportConfiguration
    expect(mockExportConfiguration).toHaveBeenCalledTimes(1);
    const config = mockExportConfiguration.mock.calls[0][0];
    
    // Verify all required fields are present (Requirement 13.3)
    expect(config).toHaveProperty('version');
    expect(config).toHaveProperty('initial_state');
    expect(config).toHaveProperty('noise_parameters');
    expect(config).toHaveProperty('simulation_settings');
    
    // Verify initial_state structure
    expect(config.initial_state).toHaveProperty('type');
    expect(config.initial_state).toHaveProperty('alpha');
    expect(config.initial_state).toHaveProperty('beta');
    
    // Verify noise_parameters structure
    expect(config.noise_parameters).toHaveProperty('T1');
    expect(config.noise_parameters).toHaveProperty('T2');
    expect(config.noise_parameters).toHaveProperty('depolarizing_rate');
    expect(config.noise_parameters).toHaveProperty('readout_error');
    
    // Verify simulation_settings structure
    expect(config.simulation_settings).toHaveProperty('time_step');
    expect(config.simulation_settings).toHaveProperty('time_scale');
    expect(config.simulation_settings).toHaveProperty('max_time');
  });

  it('should export configuration with current noise parameters', () => {
    const mockExportConfiguration = vi.mocked(api.exportConfiguration);
    
    render(<App />);
    
    const exportButton = screen.getByRole('button', { name: /export configuration/i });
    fireEvent.click(exportButton);
    
    const config = mockExportConfiguration.mock.calls[0][0];
    
    // Verify default noise parameters are included
    expect(config.noise_parameters.T1).toBe(50.0);
    expect(config.noise_parameters.T2).toBe(30.0);
    expect(config.noise_parameters.depolarizing_rate).toBe(0.01);
    expect(config.noise_parameters.readout_error).toBe(0.05);
  });

  it('should export configuration with current simulation settings', () => {
    const mockExportConfiguration = vi.mocked(api.exportConfiguration);
    
    render(<App />);
    
    const exportButton = screen.getByRole('button', { name: /export configuration/i });
    fireEvent.click(exportButton);
    
    const config = mockExportConfiguration.mock.calls[0][0];
    
    // Verify simulation settings
    expect(config.simulation_settings.time_step).toBe(0.1);
    expect(config.simulation_settings.time_scale).toBe(1.0);
    expect(config.simulation_settings.max_time).toBe(200.0);
  });

  it('should export configuration with visualization settings', () => {
    const mockExportConfiguration = vi.mocked(api.exportConfiguration);
    
    render(<App />);
    
    const exportButton = screen.getByRole('button', { name: /export configuration/i });
    fireEvent.click(exportButton);
    
    const config = mockExportConfiguration.mock.calls[0][0];
    
    // Verify visualization settings are included
    expect(config.visualization).toBeDefined();
    expect(config.visualization).toHaveProperty('show_classical_comparison');
    expect(config.visualization).toHaveProperty('color_scheme');
    expect(config.visualization?.color_scheme).toBe('default');
  });

  it('should have export button with proper accessibility attributes', () => {
    render(<App />);
    
    const exportButton = screen.getByRole('button', { name: /export configuration/i });
    
    // Verify accessibility attributes
    expect(exportButton.getAttribute('aria-label')).toBe('Export configuration');
    expect(exportButton.getAttribute('title')).toBe('Export current configuration to JSON file');
  });
});
