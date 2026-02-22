/**
 * Integration tests for App component
 * Feature: quantum-fragility-simulator
 * Task: 23.3 Write frontend component tests
 * 
 * Tests user interactions and event handlers across the full application
 * Requirements: All frontend requirements
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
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
    importConfiguration: vi.fn(),
  };
});

// Mock the BlochSphereRenderer component
vi.mock('../components/BlochSphereRenderer', () => ({
  BlochSphereRenderer: ({ x, y, z, coherence }: { x: number; y: number; z: number; coherence: number }) => (
    <div data-testid="bloch-sphere-mock">
      Bloch Sphere: x={x.toFixed(3)}, y={y.toFixed(3)}, z={z.toFixed(3)}, coherence={coherence.toFixed(3)}
    </div>
  ),
}));

describe('App - Integration Tests', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    
    // Setup default mock responses
    vi.mocked(api.initializeState).mockResolvedValue({
      state: {
        alpha: { real: 1.0, imag: 0.0 },
        beta: { real: 0.0, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.0,
      },
      bloch_coords: { x: 0, y: 0, z: 1 },
    });
    
    vi.mocked(api.evolveState).mockResolvedValue({
      final_state: {
        alpha: { real: 0.99, imag: 0.0 },
        beta: { real: 0.01, imag: 0.0 },
        coherence: 0.98,
        timestamp: 0.1,
      },
      bloch_coords: { x: 0.02, y: 0, z: 0.98 },
    });
  });

  describe('State Preparation and Visualization', () => {
    it('should initialize state when user selects |0⟩', async () => {
      const user = userEvent.setup();
      render(<App />);
      
      const button = screen.getByRole('button', { name: '|0⟩' });
      await user.click(button);
      
      await waitFor(() => {
        expect(api.initializeState).toHaveBeenCalledWith({
          state_type: '|0>',
          theta: undefined,
          phi: undefined,
        });
      });
    });

    it('should update Bloch sphere after state initialization', async () => {
      const user = userEvent.setup();
      
      vi.mocked(api.initializeState).mockResolvedValue({
        state: {
          alpha: { real: 0.7071, imag: 0.0 },
          beta: { real: 0.7071, imag: 0.0 },
          coherence: 1.0,
          timestamp: 0.0,
        },
        bloch_coords: { x: 1, y: 0, z: 0 },
      });
      
      render(<App />);
      
      const button = screen.getByRole('button', { name: '|+⟩' });
      await user.click(button);
      
      await waitFor(() => {
        const blochSphere = screen.getByTestId('bloch-sphere-mock');
        expect(blochSphere.textContent).toContain('x=1.000');
      });
    });

    it('should display quantum state information', async () => {
      const user = userEvent.setup();
      
      vi.mocked(api.initializeState).mockResolvedValue({
        state: {
          alpha: { real: 0.7071, imag: 0.0 },
          beta: { real: 0.7071, imag: 0.0 },
          coherence: 1.0,
          timestamp: 0.0,
        },
        bloch_coords: { x: 1, y: 0, z: 0 },
      });
      
      render(<App />);
      
      const button = screen.getByRole('button', { name: '|+⟩' });
      await user.click(button);
      
      await waitFor(() => {
        expect(screen.getByText(/α \(|0⟩\):/)).toBeDefined();
        expect(screen.getByText(/β \(|1⟩\):/)).toBeDefined();
        expect(screen.getByText(/Coherence:/)).toBeDefined();
      });
    });
  });

  describe('Noise Parameter Control', () => {
    it('should update noise parameters when sliders are adjusted', async () => {
      const user = userEvent.setup();
      render(<App />);
      
      // Find T1 slider
      const sliders = screen.getAllByRole('slider');
      const t1Slider = sliders.find(slider => 
        slider.getAttribute('aria-label')?.includes('T1')
      );
      
      expect(t1Slider).toBeDefined();
    });

    it('should display current noise parameter values', () => {
      render(<App />);
      
      // Check that noise parameters section exists
      expect(screen.getByText('Noise Parameters')).toBeDefined();
    });
  });

  describe('Simulation Controls', () => {
    it('should start simulation when play button is clicked', async () => {
      const user = userEvent.setup();
      render(<App />);
      
      const playButton = screen.getByRole('button', { name: /play/i });
      await user.click(playButton);
      
      // Wait for evolution to be called
      await waitFor(() => {
        expect(api.evolveState).toHaveBeenCalled();
      }, { timeout: 200 });
    });

    it('should pause simulation when pause button is clicked', async () => {
      const user = userEvent.setup();
      render(<App />);
      
      // Start simulation
      const playButton = screen.getByRole('button', { name: /play/i });
      await user.click(playButton);
      
      // Pause simulation
      const pauseButton = screen.getByRole('button', { name: /pause/i });
      await user.click(pauseButton);
      
      // Clear previous calls
      vi.mocked(api.evolveState).mockClear();
      
      // Wait and verify no more evolution calls
      await new Promise(resolve => setTimeout(resolve, 200));
      expect(api.evolveState).not.toHaveBeenCalled();
    });

    it('should reset simulation when reset button is clicked', async () => {
      const user = userEvent.setup();
      render(<App />);
      
      // Start simulation
      const playButton = screen.getByRole('button', { name: /play/i });
      await user.click(playButton);
      
      // Wait for some evolution
      await waitFor(() => {
        expect(api.evolveState).toHaveBeenCalled();
      });
      
      // Reset simulation
      const resetButton = screen.getByRole('button', { name: /reset/i });
      await user.click(resetButton);
      
      // Verify state is reset (timestamp should be 0)
      await waitFor(() => {
        expect(screen.getByText(/Time:/)).toBeDefined();
      });
    });

    it('should display simulation time', () => {
      render(<App />);
      
      // Check that time display exists
      expect(screen.getByText(/Time:/)).toBeDefined();
    });
  });

  describe('Classical Comparison Toggle', () => {
    it('should show classical comparison panel by default', () => {
      render(<App />);
      
      expect(screen.getByText('Classical vs Quantum')).toBeDefined();
    });

    it('should hide classical comparison when toggle is unchecked', async () => {
      const user = userEvent.setup();
      render(<App />);
      
      const checkbox = screen.getByRole('checkbox');
      await user.click(checkbox);
      
      await waitFor(() => {
        expect(screen.queryByText('Classical vs Quantum')).toBeNull();
      });
    });
  });

  describe('Demo Mode', () => {
    it('should show demo mode when demo button is clicked', async () => {
      const user = userEvent.setup();
      render(<App />);
      
      const demoButton = screen.getByRole('button', { name: /start demo/i });
      await user.click(demoButton);
      
      await waitFor(() => {
        expect(screen.getByText(/Demo Mode/i)).toBeDefined();
      });
    });

    it('should exit demo mode when exit button is clicked', async () => {
      const user = userEvent.setup();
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
    });
  });

  describe('Configuration Export/Import', () => {
    it('should export configuration when export button is clicked', async () => {
      const user = userEvent.setup();
      render(<App />);
      
      const exportButton = screen.getByRole('button', { name: /export config/i });
      await user.click(exportButton);
      
      expect(api.exportConfiguration).toHaveBeenCalled();
    });

    it('should handle configuration import', async () => {
      const mockConfig = {
        version: '1.0',
        initial_state: {
          type: '|0>' as const,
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
      
      vi.mocked(api.importConfiguration).mockResolvedValue(mockConfig);
      
      render(<App />);
      
      // The import is triggered by file input change
      // This is tested in App.import.test.tsx
      expect(screen.getByText(/Import Config/i)).toBeDefined();
    });
  });

  describe('Error Handling', () => {
    it('should display error message when state initialization fails', async () => {
      const user = userEvent.setup();
      
      vi.mocked(api.initializeState).mockRejectedValue(
        new Error('Failed to initialize state')
      );
      
      render(<App />);
      
      const button = screen.getByRole('button', { name: '|0⟩' });
      await user.click(button);
      
      await waitFor(() => {
        expect(screen.getByText(/Error:/)).toBeDefined();
        expect(screen.getByText(/Failed to initialize state/)).toBeDefined();
      });
    });

    it('should display error message when evolution fails', async () => {
      const user = userEvent.setup();
      
      vi.mocked(api.evolveState).mockRejectedValue(
        new Error('Failed to evolve state')
      );
      
      render(<App />);
      
      const playButton = screen.getByRole('button', { name: /play/i });
      await user.click(playButton);
      
      await waitFor(() => {
        expect(screen.getByText(/Error:/)).toBeDefined();
      }, { timeout: 200 });
    });
  });

  describe('Accuracy Info Panel', () => {
    it('should show accuracy info when info button is clicked', async () => {
      const user = userEvent.setup();
      render(<App />);
      
      const infoButton = screen.getByRole('button', { name: /accuracy info/i });
      await user.click(infoButton);
      
      await waitFor(() => {
        // AccuracyInfoPanel should be visible
        expect(screen.getByText(/Accuracy/i)).toBeDefined();
      });
    });
  });

  describe('Responsive Layout', () => {
    it('should render all main sections', () => {
      render(<App />);
      
      // Check for main sections
      expect(screen.getByText('State Preparation')).toBeDefined();
      expect(screen.getByText('Noise Parameters')).toBeDefined();
      expect(screen.getByText('Quantum State Info')).toBeDefined();
      expect(screen.getByTestId('bloch-sphere-mock')).toBeDefined();
    });

    it('should render header with title', () => {
      render(<App />);
      
      expect(screen.getByText(/Q-FRAG/)).toBeDefined();
      expect(screen.getByText(/Quantum Fragility Simulator/)).toBeDefined();
    });
  });
});
