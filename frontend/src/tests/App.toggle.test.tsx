/**
 * Unit tests for App component - Classical Comparison Toggle
 * Feature: quantum-fragility-simulator
 * Task: 17.2 Add toggle control
 * 
 * Tests the toggle control for showing/hiding the classical comparison panel
 * Validates: Requirements 8.4
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from '../App';

// Mock the API service
vi.mock('../services/api', () => ({
  initializeState: vi.fn(() =>
    Promise.resolve({
      state: {
        alpha: { real: 1.0, imag: 0.0 },
        beta: { real: 0.0, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.0,
      },
      bloch_coords: { x: 0, y: 0, z: 1 },
    })
  ),
  evolveState: vi.fn(() =>
    Promise.resolve({
      final_state: {
        alpha: { real: 1.0, imag: 0.0 },
        beta: { real: 0.0, imag: 0.0 },
        coherence: 1.0,
        timestamp: 0.1,
      },
      bloch_coords: { x: 0, y: 0, z: 1 },
    })
  ),
}));

// Mock the BlochSphereRenderer component to avoid Three.js/ResizeObserver issues in tests
vi.mock('../components/BlochSphereRenderer', () => ({
  BlochSphereRenderer: () => <div data-testid="bloch-sphere-mock">Bloch Sphere</div>,
}));

describe('App - Classical Comparison Toggle', () => {
  it('should render the toggle control', () => {
    render(<App />);
    
    // Check for the toggle checkbox
    const checkbox = screen.getByRole('checkbox');
    expect(checkbox).toBeDefined();
    
    // Check for the "Show" label
    expect(screen.getByText('Show')).toBeDefined();
  });

  it('should have the toggle checked by default', () => {
    render(<App />);
    
    const checkbox = screen.getByRole('checkbox') as HTMLInputElement;
    expect(checkbox.checked).toBe(true);
  });

  it('should show the classical comparison panel when toggle is checked', () => {
    render(<App />);
    
    // The panel should be visible
    expect(screen.getByText('Classical vs Quantum')).toBeDefined();
  });

  it('should hide the classical comparison panel when toggle is unchecked', async () => {
    const user = userEvent.setup();
    render(<App />);
    
    // Initially, the panel should be visible
    expect(screen.getByText('Classical vs Quantum')).toBeDefined();
    
    // Click the toggle to uncheck it
    const checkbox = screen.getByRole('checkbox');
    await user.click(checkbox);
    
    // Wait for the panel to be removed
    await waitFor(() => {
      expect(screen.queryByText('Classical vs Quantum')).toBeNull();
    });
  });

  it('should show the classical comparison panel when toggle is checked again', async () => {
    const user = userEvent.setup();
    render(<App />);
    
    // Click the toggle to uncheck it
    const checkbox = screen.getByRole('checkbox');
    await user.click(checkbox);
    
    // Wait for the panel to be removed
    await waitFor(() => {
      expect(screen.queryByText('Classical vs Quantum')).toBeNull();
    });
    
    // Click the toggle again to check it
    await user.click(checkbox);
    
    // Wait for the panel to be visible again
    await waitFor(() => {
      expect(screen.getByText('Classical vs Quantum')).toBeDefined();
    });
  });

  it('should update checkbox state when clicked', async () => {
    const user = userEvent.setup();
    render(<App />);
    
    const checkbox = screen.getByRole('checkbox') as HTMLInputElement;
    
    // Initially checked
    expect(checkbox.checked).toBe(true);
    
    // Click to uncheck
    await user.click(checkbox);
    expect(checkbox.checked).toBe(false);
    
    // Click to check again
    await user.click(checkbox);
    expect(checkbox.checked).toBe(true);
  });
});
