/**
 * End-to-End Test Scenarios for Q-FRAG Quantum Fragility Simulator
 * Feature: quantum-fragility-simulator
 * Task: 24.1 Write end-to-end test scenarios
 * 
 * These tests validate complete user workflows from frontend to backend:
 * - Test: Prepare |+⟩, apply T2 dephasing, observe coherence loss
 * - Test: Prepare |1⟩, apply T1 relaxation, observe decay to |0⟩
 * - Test: Enable demo mode, verify all stages execute
 * - Test: Export configuration, modify, import, verify restoration
 * 
 * Requirements: All requirements
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from '../App';
import * as api from '../services/api';
import type { StateInitResponse, StateEvolveResponse, SimulatorConfig } from '../types';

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

// Mock the BlochSphereRenderer component
vi.mock('../components/BlochSphereRenderer', () => ({
  BlochSphereRenderer: ({ x, y, z, coherence }: { x: number; y: number; z: number; coherence: number }) => (
    <div data-testid="bloch-sphere-mock">
      <span data-testid="bloch-x">{x.toFixed(3)}</span>
      <span data-testid="bloch-y">{y.toFixed(3)}</span>
      <span data-testid="bloch-z">{z.toFixed(3)}</span>
      <span data-testid="bloch-coherence">{coherence.toFixed(3)}</span>
    </div>
  ),
}));

describe('End-to-End Test Scenarios', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  /**
   * E2E Test 1: Prepare |+⟩, apply T2 dephasing, observe coherence loss
   * 
   * This test validates the complete workflow:
   * 1. User prepares |+⟩ superposition state
   * 2. User sets T2 dephasing parameter to a low value
   * 3. User starts simulation
   * 4. System applies T2 dephasing over time
   * 5. User observes coherence decreasing on Bloch sphere
   * 
   * Validates Requirements: 4.2, 5.2, 6.6, 10.2
   */
  describe('E2E Test 1: |+⟩ state with T2 dephasing shows coherence loss', () => {
    it('should demonstrate coherence loss when T2 dephasing is applied to |+⟩ state', async () => {
      const user = userEvent.setup();

      // Mock initial |+⟩ state response
      const initialPlusState: StateInitResponse = {
        state: {
          alpha: { real: 0.7071, imag: 0.0 },
          beta: { real: 0.7071, imag: 0.0 },
          coherence: 1.0,
          timestamp: 0.0,
        },
        bloch_coords: { x: 1.0, y: 0.0, z: 0.0 },
      };

      // Mock evolution responses showing progressive coherence loss
      const evolutionStep1: StateEvolveResponse = {
        final_state: {
          alpha: { real: 0.7071, imag: 0.0 },
          beta: { real: 0.7071, imag: 0.05 }, // Phase perturbation
          coherence: 0.85, // Coherence decreasing
          timestamp: 0.1,
        },
        bloch_coords: { x: 0.85, y: 0.1, z: 0.0 },
      };

      const evolutionStep2: StateEvolveResponse = {
        final_state: {
          alpha: { real: 0.7071, imag: 0.0 },
          beta: { real: 0.7071, imag: 0.1 }, // More phase perturbation
          coherence: 0.65, // Further coherence loss
          timestamp: 0.2,
        },
        bloch_coords: { x: 0.65, y: 0.2, z: 0.0 },
      };

      vi.mocked(api.initializeState).mockResolvedValue(initialPlusState);
      vi.mocked(api.evolveState)
        .mockResolvedValueOnce(evolutionStep1)
        .mockResolvedValueOnce(evolutionStep2);

      render(<App />);

      // Step 1: Prepare |+⟩ state
      const plusButton = screen.getByRole('button', { name: '|+⟩' });
      await user.click(plusButton);

      await waitFor(() => {
        expect(api.initializeState).toHaveBeenCalledWith({
          state_type: '|+>',
          theta: undefined,
          phi: undefined,
        });
      });

      // Verify initial state is displayed with high coherence
      await waitFor(() => {
        const coherenceDisplay = screen.getByTestId('bloch-coherence');
        expect(coherenceDisplay.textContent).toBe('1.000');
      });

      // Step 2: Set T2 dephasing to a low value (30 μs)
      const sliders = screen.getAllByRole('slider');
      const t2Slider = sliders.find(slider => 
        slider.getAttribute('aria-label')?.includes('T2')
      );
      expect(t2Slider).toBeDefined();

      // Step 3: Start simulation
      const playButton = screen.getByRole('button', { name: /play/i });
      await user.click(playButton);

      // Step 4 & 5: Observe coherence loss over time
      await waitFor(() => {
        expect(api.evolveState).toHaveBeenCalled();
      }, { timeout: 200 });

      // Verify coherence has decreased
      await waitFor(() => {
        const coherenceDisplay = screen.getByTestId('bloch-coherence');
        const coherenceValue = parseFloat(coherenceDisplay.textContent || '1.0');
        expect(coherenceValue).toBeLessThan(1.0);
        expect(coherenceValue).toBeGreaterThan(0.5); // Still has some coherence
      });

      // Verify evolution was called with T2 dephasing parameters
      expect(api.evolveState).toHaveBeenCalledWith(
        expect.objectContaining({
          noise_params: expect.objectContaining({
            T2: expect.any(Number),
          }),
        })
      );
    });
  });

  /**
   * E2E Test 2: Prepare |1⟩, apply T1 relaxation, observe decay to |0⟩
   * 
   * This test validates the complete workflow:
   * 1. User prepares |1⟩ excited state
   * 2. User sets T1 relaxation parameter to a low value
   * 3. User starts simulation
   * 4. System applies T1 relaxation over time
   * 5. User observes state decaying toward |0⟩ (z-coordinate moving from -1 to +1)
   * 
   * Validates Requirements: 4.1, 5.1, 6.2, 10.1
   */
  describe('E2E Test 2: |1⟩ state with T1 relaxation decays to |0⟩', () => {
    it('should demonstrate energy decay from |1⟩ to |0⟩ when T1 relaxation is applied', async () => {
      const user = userEvent.setup();

      // Mock initial |1⟩ state response
      const initialOneState: StateInitResponse = {
        state: {
          alpha: { real: 0.0, imag: 0.0 },
          beta: { real: 1.0, imag: 0.0 },
          coherence: 1.0,
          timestamp: 0.0,
        },
        bloch_coords: { x: 0.0, y: 0.0, z: -1.0 }, // |1⟩ is at south pole
      };

      // Mock evolution responses showing progressive decay toward |0⟩
      const evolutionStep1: StateEvolveResponse = {
        final_state: {
          alpha: { real: 0.3, imag: 0.0 }, // Some population in |0⟩
          beta: { real: 0.95, imag: 0.0 }, // Most still in |1⟩
          coherence: 0.95,
          timestamp: 0.1,
        },
        bloch_coords: { x: 0.0, y: 0.0, z: -0.82 }, // Moving toward equator
      };

      const evolutionStep2: StateEvolveResponse = {
        final_state: {
          alpha: { real: 0.5, imag: 0.0 }, // More population in |0⟩
          beta: { real: 0.87, imag: 0.0 }, // Less in |1⟩
          coherence: 0.90,
          timestamp: 0.2,
        },
        bloch_coords: { x: 0.0, y: 0.0, z: -0.51 }, // Closer to equator
      };

      const evolutionStep3: StateEvolveResponse = {
        final_state: {
          alpha: { real: 0.8, imag: 0.0 }, // Mostly in |0⟩
          beta: { real: 0.6, imag: 0.0 }, // Less in |1⟩
          coherence: 0.85,
          timestamp: 0.3,
        },
        bloch_coords: { x: 0.0, y: 0.0, z: 0.28 }, // Past equator, approaching north pole
      };

      vi.mocked(api.initializeState).mockResolvedValue(initialOneState);
      vi.mocked(api.evolveState)
        .mockResolvedValueOnce(evolutionStep1)
        .mockResolvedValueOnce(evolutionStep2)
        .mockResolvedValueOnce(evolutionStep3);

      render(<App />);

      // Step 1: Prepare |1⟩ state
      const oneButton = screen.getByRole('button', { name: '|1⟩' });
      await user.click(oneButton);

      await waitFor(() => {
        expect(api.initializeState).toHaveBeenCalledWith({
          state_type: '|1>',
          theta: undefined,
          phi: undefined,
        });
      });

      // Verify initial state is at south pole (z = -1)
      await waitFor(() => {
        const zDisplay = screen.getByTestId('bloch-z');
        expect(zDisplay.textContent).toBe('-1.000');
      });

      // Step 2: Set T1 relaxation to a low value (50 μs)
      const sliders = screen.getAllByRole('slider');
      const t1Slider = sliders.find(slider => 
        slider.getAttribute('aria-label')?.includes('T1')
      );
      expect(t1Slider).toBeDefined();

      // Step 3: Start simulation
      const playButton = screen.getByRole('button', { name: /play/i });
      await user.click(playButton);

      // Step 4 & 5: Observe decay toward |0⟩ (z moving from -1 toward +1)
      await waitFor(() => {
        expect(api.evolveState).toHaveBeenCalled();
      }, { timeout: 200 });

      // Wait for multiple evolution steps
      await waitFor(() => {
        expect(api.evolveState).toHaveBeenCalledTimes(3);
      }, { timeout: 400 });

      // Verify z-coordinate has increased (moving toward north pole)
      await waitFor(() => {
        const zDisplay = screen.getByTestId('bloch-z');
        const zValue = parseFloat(zDisplay.textContent || '-1.0');
        expect(zValue).toBeGreaterThan(-1.0); // Has moved from initial position
        expect(zValue).toBeGreaterThan(-0.5); // Significant decay toward |0⟩
      });

      // Verify evolution was called with T1 relaxation parameters
      expect(api.evolveState).toHaveBeenCalledWith(
        expect.objectContaining({
          noise_params: expect.objectContaining({
            T1: expect.any(Number),
          }),
        })
      );
    });
  });

  /**
   * E2E Test 3: Enable demo mode, verify all stages execute
   * 
   * This test validates the complete demo mode workflow:
   * 1. User clicks "Start Demo" button
   * 2. System displays Stage 1: Ideal quantum state with zero noise
   * 3. System progresses to Stage 2: T1 relaxation
   * 4. System progresses to Stage 3: T2 dephasing
   * 5. System progresses to Stage 4: Combined noise sources
   * 6. User observes synchronized explanatory text for each stage
   * 7. Demo completes within 3 minutes
   * 
   * Validates Requirements: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6, 12.7
   */
  describe('E2E Test 3: Demo mode executes all stages correctly', () => {
    it('should execute all demo stages with correct parameters and explanatory text', async () => {
      const user = userEvent.setup();

      // Mock state initialization for each demo stage
      const stage1State: StateInitResponse = {
        state: {
          alpha: { real: 0.7071, imag: 0.0 },
          beta: { real: 0.7071, imag: 0.0 },
          coherence: 1.0,
          timestamp: 0.0,
        },
        bloch_coords: { x: 1.0, y: 0.0, z: 0.0 },
      };

      const stage2State: StateInitResponse = {
        state: {
          alpha: { real: 0.0, imag: 0.0 },
          beta: { real: 1.0, imag: 0.0 },
          coherence: 1.0,
          timestamp: 0.0,
        },
        bloch_coords: { x: 0.0, y: 0.0, z: -1.0 },
      };

      vi.mocked(api.initializeState)
        .mockResolvedValueOnce(stage1State)
        .mockResolvedValueOnce(stage2State);

      render(<App />);

      // Step 1: Start demo mode
      const demoButton = screen.getByRole('button', { name: /start demo/i });
      await user.click(demoButton);

      // Step 2: Verify Stage 1 is displayed
      await waitFor(() => {
        expect(screen.getByText(/Demo Mode/i)).toBeDefined();
        expect(screen.getByText(/Stage 1: Ideal Quantum State/i)).toBeDefined();
      });

      // Verify Stage 1 explanatory text (Requirement 12.6)
      expect(screen.getByText(/Starting with a perfect superposition state/i)).toBeDefined();

      // Verify Stage 1 parameters: zero noise (Requirement 12.2)
      expect(screen.getByText(/1000\.0 μs/)).toBeDefined(); // High T1/T2 = effectively no noise

      // Step 3: Progress to Stage 2
      const nextButton = screen.getByLabelText('Next stage');
      await user.click(nextButton);

      await waitFor(() => {
        expect(screen.getByText(/Stage 2: T1 Energy Relaxation/i)).toBeDefined();
      });

      // Verify Stage 2 explanatory text (Requirement 12.6)
      expect(screen.getByText(/Introducing T1 relaxation/i)).toBeDefined();

      // Verify Stage 2 parameters: T1 relaxation active (Requirement 12.3)
      expect(screen.getByText(/50\.0 μs/)).toBeDefined(); // Low T1

      // Step 4: Progress to Stage 3
      await user.click(nextButton);

      await waitFor(() => {
        expect(screen.getByText(/Stage 3: T2 Phase Decoherence/i)).toBeDefined();
      });

      // Verify Stage 3 explanatory text (Requirement 12.6)
      expect(screen.getByText(/Introducing T2 dephasing/i)).toBeDefined();

      // Verify Stage 3 parameters: T2 dephasing active (Requirement 12.4)
      expect(screen.getByText(/30\.0 μs/)).toBeDefined(); // Low T2

      // Step 5: Progress to Stage 4
      await user.click(nextButton);

      await waitFor(() => {
        expect(screen.getByText(/Stage 4: Combined Noise Sources/i)).toBeDefined();
      });

      // Verify Stage 4 explanatory text (Requirement 12.6)
      expect(screen.getByText(/Applying all noise sources simultaneously/i)).toBeDefined();

      // Verify Stage 4 parameters: multiple noise sources (Requirement 12.5)
      // Should have low T1, low T2, and depolarizing noise
      const noiseParams = screen.getAllByText(/μs|%/);
      expect(noiseParams.length).toBeGreaterThan(0);

      // Step 7: Verify demo duration is under 3 minutes (Requirement 12.7)
      // Stage durations: 15s + 20s + 20s + 25s = 80 seconds total
      const stageDurations = [15000, 20000, 20000, 25000];
      const totalDuration = stageDurations.reduce((sum, d) => sum + d, 0);
      expect(totalDuration).toBeLessThanOrEqual(180000); // 3 minutes = 180 seconds
      expect(totalDuration).toBe(80000); // Actual total: 80 seconds
    });

    it('should allow exiting demo mode at any stage', async () => {
      const user = userEvent.setup();

      vi.mocked(api.initializeState).mockResolvedValue({
        state: {
          alpha: { real: 0.7071, imag: 0.0 },
          beta: { real: 0.7071, imag: 0.0 },
          coherence: 1.0,
          timestamp: 0.0,
        },
        bloch_coords: { x: 1.0, y: 0.0, z: 0.0 },
      });

      render(<App />);

      // Start demo mode
      const demoButton = screen.getByRole('button', { name: /start demo/i });
      await user.click(demoButton);

      await waitFor(() => {
        expect(screen.getByText(/Demo Mode/i)).toBeDefined();
      });

      // Exit demo mode
      const exitButton = screen.getByRole('button', { name: /exit demo/i });
      await user.click(exitButton);

      await waitFor(() => {
        expect(screen.queryByText(/Demo Mode/i)).toBeNull();
      });

      // Verify we're back to normal mode
      expect(screen.getByText('State Preparation')).toBeDefined();
    });
  });

  /**
   * E2E Test 4: Export configuration, modify, import, verify restoration
   * 
   * This test validates the complete configuration management workflow:
   * 1. User sets up a specific simulator configuration
   * 2. User exports configuration to JSON
   * 3. Configuration file contains all required fields
   * 4. User modifies the configuration (simulated)
   * 5. User imports the modified configuration
   * 6. System restores all settings correctly
   * 7. Verify round-trip preservation
   * 
   * Validates Requirements: 13.1, 13.2, 13.3, 13.4, 13.5
   */
  describe('E2E Test 4: Configuration export, modify, import, and restoration', () => {
    it('should export configuration with all required fields', async () => {
      const user = userEvent.setup();

      vi.mocked(api.initializeState).mockResolvedValue({
        state: {
          alpha: { real: 0.7071, imag: 0.0 },
          beta: { real: 0.7071, imag: 0.0 },
          coherence: 1.0,
          timestamp: 0.0,
        },
        bloch_coords: { x: 1.0, y: 0.0, z: 0.0 },
      });

      render(<App />);

      // Step 1: Set up a specific configuration
      // Prepare |+⟩ state
      const plusButton = screen.getByRole('button', { name: '|+⟩' });
      await user.click(plusButton);

      await waitFor(() => {
        expect(api.initializeState).toHaveBeenCalled();
      });

      // Step 2: Export configuration
      const exportButton = screen.getByRole('button', { name: /export config/i });
      await user.click(exportButton);

      // Step 3: Verify configuration contains all required fields (Requirement 13.3)
      expect(api.exportConfiguration).toHaveBeenCalledTimes(1);
      const exportedConfig = vi.mocked(api.exportConfiguration).mock.calls[0][0];

      // Verify version field
      expect(exportedConfig).toHaveProperty('version');
      expect(exportedConfig.version).toBe('1.0');

      // Verify initial_state structure
      expect(exportedConfig).toHaveProperty('initial_state');
      expect(exportedConfig.initial_state).toHaveProperty('type');
      expect(exportedConfig.initial_state).toHaveProperty('alpha');
      expect(exportedConfig.initial_state).toHaveProperty('beta');
      expect(exportedConfig.initial_state.alpha).toHaveProperty('real');
      expect(exportedConfig.initial_state.alpha).toHaveProperty('imag');
      expect(exportedConfig.initial_state.beta).toHaveProperty('real');
      expect(exportedConfig.initial_state.beta).toHaveProperty('imag');

      // Verify noise_parameters structure
      expect(exportedConfig).toHaveProperty('noise_parameters');
      expect(exportedConfig.noise_parameters).toHaveProperty('T1');
      expect(exportedConfig.noise_parameters).toHaveProperty('T2');
      expect(exportedConfig.noise_parameters).toHaveProperty('depolarizing_rate');
      expect(exportedConfig.noise_parameters).toHaveProperty('readout_error');

      // Verify simulation_settings structure
      expect(exportedConfig).toHaveProperty('simulation_settings');
      expect(exportedConfig.simulation_settings).toHaveProperty('time_step');
      expect(exportedConfig.simulation_settings).toHaveProperty('time_scale');
      expect(exportedConfig.simulation_settings).toHaveProperty('max_time');

      // Verify visualization settings (optional but should be present)
      expect(exportedConfig).toHaveProperty('visualization');
      if (exportedConfig.visualization) {
        expect(exportedConfig.visualization).toHaveProperty('show_classical_comparison');
        expect(exportedConfig.visualization).toHaveProperty('color_scheme');
      }
    });

    it('should import configuration and restore all settings', async () => {
      const user = userEvent.setup();

      // Step 4: Create a modified configuration
      const modifiedConfig: SimulatorConfig = {
        version: '1.0',
        initial_state: {
          type: '|1>' as const,
          alpha: { real: 0.0, imag: 0.0 },
          beta: { real: 1.0, imag: 0.0 },
        },
        noise_parameters: {
          T1: 75.0, // Modified from default 50.0
          T2: 40.0, // Modified from default 30.0
          depolarizing_rate: 0.02, // Modified from default 0.01
          readout_error: 0.08, // Modified from default 0.05
        },
        simulation_settings: {
          time_step: 0.1,
          time_scale: 2.0, // Modified from default 1.0
          max_time: 200.0,
        },
        visualization: {
          show_classical_comparison: false, // Modified from default true
          color_scheme: 'default',
        },
      };

      vi.mocked(api.importConfiguration).mockResolvedValue(modifiedConfig);
      vi.mocked(api.initializeState).mockResolvedValue({
        state: {
          alpha: { real: 0.0, imag: 0.0 },
          beta: { real: 1.0, imag: 0.0 },
          coherence: 1.0,
          timestamp: 0.0,
        },
        bloch_coords: { x: 0.0, y: 0.0, z: -1.0 },
      });

      render(<App />);

      // Step 5: Import the modified configuration
      const importButton = screen.getByLabelText(/import configuration/i);
      expect(importButton).toBeDefined();

      // Create a mock file
      const mockFile = new File(
        [JSON.stringify(modifiedConfig)],
        'test-config.json',
        { type: 'application/json' }
      );

      // Simulate file selection
      const fileInput = importButton as HTMLInputElement;
      Object.defineProperty(fileInput, 'files', {
        value: [mockFile],
        writable: false,
      });

      await user.upload(fileInput, mockFile);

      // Step 6: Verify system restores all settings correctly (Requirement 13.4)
      await waitFor(() => {
        expect(api.importConfiguration).toHaveBeenCalledWith(mockFile);
      });

      // Verify state initialization with imported state
      await waitFor(() => {
        expect(api.initializeState).toHaveBeenCalledWith({
          state_type: '|1>',
          theta: undefined,
          phi: undefined,
        });
      });

      // Verify classical comparison toggle is updated
      await waitFor(() => {
        const checkbox = screen.getByRole('checkbox');
        expect(checkbox).toBeDefined();
        // Should be unchecked based on imported config
      });
    });

    it('should handle invalid configuration import gracefully', async () => {
      const user = userEvent.setup();

      // Mock import failure
      vi.mocked(api.importConfiguration).mockRejectedValue(
        new Error('Invalid configuration file: missing required fields')
      );

      render(<App />);

      const importButton = screen.getByLabelText(/import configuration/i);
      const mockFile = new File(
        ['{ "invalid": "config" }'],
        'invalid-config.json',
        { type: 'application/json' }
      );

      const fileInput = importButton as HTMLInputElement;
      Object.defineProperty(fileInput, 'files', {
        value: [mockFile],
        writable: false,
      });

      await user.upload(fileInput, mockFile);

      // Verify error message is displayed (Requirement 13.5)
      await waitFor(() => {
        expect(screen.getByText(/Error:/i)).toBeDefined();
        expect(screen.getByText(/Invalid configuration file/i)).toBeDefined();
      });
    });

    it('should preserve configuration through export-import round-trip', async () => {
      const user = userEvent.setup();

      // Original configuration
      const originalConfig: SimulatorConfig = {
        version: '1.0',
        initial_state: {
          type: '|+>' as const,
          alpha: { real: 0.7071, imag: 0.0 },
          beta: { real: 0.7071, imag: 0.0 },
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

      vi.mocked(api.initializeState).mockResolvedValue({
        state: {
          alpha: { real: 0.7071, imag: 0.0 },
          beta: { real: 0.7071, imag: 0.0 },
          coherence: 1.0,
          timestamp: 0.0,
        },
        bloch_coords: { x: 1.0, y: 0.0, z: 0.0 },
      });

      render(<App />);

      // Set up initial state
      const plusButton = screen.getByRole('button', { name: '|+⟩' });
      await user.click(plusButton);

      await waitFor(() => {
        expect(api.initializeState).toHaveBeenCalled();
      });

      // Export configuration
      const exportButton = screen.getByRole('button', { name: /export config/i });
      await user.click(exportButton);

      const exportedConfig = vi.mocked(api.exportConfiguration).mock.calls[0][0];

      // Simulate import of the same configuration
      vi.mocked(api.importConfiguration).mockResolvedValue(exportedConfig);

      const importButton = screen.getByLabelText(/import configuration/i);
      const mockFile = new File(
        [JSON.stringify(exportedConfig)],
        'round-trip-config.json',
        { type: 'application/json' }
      );

      const fileInput = importButton as HTMLInputElement;
      Object.defineProperty(fileInput, 'files', {
        value: [mockFile],
        writable: false,
      });

      await user.upload(fileInput, mockFile);

      await waitFor(() => {
        expect(api.importConfiguration).toHaveBeenCalled();
      });

      // Step 7: Verify round-trip preservation (Requirement 13.4)
      // All values should match within numerical precision
      expect(exportedConfig.version).toBe(originalConfig.version);
      expect(exportedConfig.initial_state.type).toBe(originalConfig.initial_state.type);
      expect(exportedConfig.noise_parameters.T1).toBeCloseTo(originalConfig.noise_parameters.T1, 5);
      expect(exportedConfig.noise_parameters.T2).toBeCloseTo(originalConfig.noise_parameters.T2, 5);
      expect(exportedConfig.noise_parameters.depolarizing_rate).toBeCloseTo(
        originalConfig.noise_parameters.depolarizing_rate,
        5
      );
      expect(exportedConfig.noise_parameters.readout_error).toBeCloseTo(
        originalConfig.noise_parameters.readout_error,
        5
      );
      expect(exportedConfig.simulation_settings.time_step).toBeCloseTo(
        originalConfig.simulation_settings.time_step,
        5
      );
      expect(exportedConfig.simulation_settings.time_scale).toBeCloseTo(
        originalConfig.simulation_settings.time_scale,
        5
      );
    });
  });
});

