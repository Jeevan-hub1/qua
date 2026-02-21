/**
 * Unit tests for NoiseControlPanel component
 * Feature: quantum-fragility-simulator
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import { NoiseControlPanel } from '../components/NoiseControlPanel';
import type { NoiseParameters } from '../types';

describe('NoiseControlPanel', () => {
  it('renders all noise parameter controls', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    // Check for title
    expect(screen.getByText('Noise Parameters')).toBeInTheDocument();

    // Check for all parameter labels
    expect(screen.getByText('T₁ Relaxation Time')).toBeInTheDocument();
    expect(screen.getByText('T₂ Dephasing Time')).toBeInTheDocument();
    expect(screen.getByText('Depolarizing Rate')).toBeInTheDocument();
    expect(screen.getByText('Readout Error')).toBeInTheDocument();

    // Check for all sliders
    expect(screen.getByTitle(/Energy decay time/)).toBeInTheDocument();
    expect(screen.getByTitle(/Phase coherence loss/)).toBeInTheDocument();
    expect(screen.getByTitle(/Random Pauli error/)).toBeInTheDocument();
    expect(screen.getByTitle(/Measurement outcome flip/)).toBeInTheDocument();
  });

  it('displays default parameter values', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    // Check default values are displayed
    expect(screen.getByText('50.0 μs')).toBeInTheDocument(); // T1
    expect(screen.getByText('30.0 μs')).toBeInTheDocument(); // T2
    expect(screen.getByText('1.00%')).toBeInTheDocument();   // Depolarizing rate
    expect(screen.getByText('5.00%')).toBeInTheDocument();   // Readout error
  });

  it('displays custom initial parameter values', () => {
    const mockOnChange = vi.fn();
    const customParams: NoiseParameters = {
      T1: 100.0,
      T2: 50.0,
      depolarizingRate: 0.05,
      readoutError: 0.1,
    };

    render(<NoiseControlPanel initialParams={customParams} onChange={mockOnChange} />);

    expect(screen.getByText('100.0 μs')).toBeInTheDocument();
    expect(screen.getByText('50.0 μs')).toBeInTheDocument();
    expect(screen.getByText('5.00%')).toBeInTheDocument();
    expect(screen.getByText('10.00%')).toBeInTheDocument();
  });

  it('calls onChange when T1 slider is adjusted', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const t1Slider = screen.getByTitle(/Energy decay time/) as HTMLInputElement;
    fireEvent.change(t1Slider, { target: { value: '200' } });

    // Should be called with updated T1 value
    expect(mockOnChange).toHaveBeenCalled();
    const lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.T1).toBe(200);
  });

  it('calls onChange when T2 slider is adjusted', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const t2Slider = screen.getByTitle(/Phase coherence loss/) as HTMLInputElement;
    fireEvent.change(t2Slider, { target: { value: '100' } });

    expect(mockOnChange).toHaveBeenCalled();
    const lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.T2).toBe(100);
  });

  it('calls onChange when depolarizing rate slider is adjusted', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const depolarizingSlider = screen.getByTitle(/Random Pauli error/) as HTMLInputElement;
    fireEvent.change(depolarizingSlider, { target: { value: '0.05' } });

    expect(mockOnChange).toHaveBeenCalled();
    const lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.depolarizingRate).toBe(0.05);
  });

  it('calls onChange when readout error slider is adjusted', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const readoutSlider = screen.getByTitle(/Measurement outcome flip/) as HTMLInputElement;
    fireEvent.change(readoutSlider, { target: { value: '0.15' } });

    expect(mockOnChange).toHaveBeenCalled();
    const lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.readoutError).toBe(0.15);
  });

  it('disables all sliders when disabled prop is true', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} disabled={true} />);

    const t1Slider = screen.getByTitle(/Energy decay time/) as HTMLInputElement;
    const t2Slider = screen.getByTitle(/Phase coherence loss/) as HTMLInputElement;
    const depolarizingSlider = screen.getByTitle(/Random Pauli error/) as HTMLInputElement;
    const readoutSlider = screen.getByTitle(/Measurement outcome flip/) as HTMLInputElement;

    expect(t1Slider.disabled).toBe(true);
    expect(t2Slider.disabled).toBe(true);
    expect(depolarizingSlider.disabled).toBe(true);
    expect(readoutSlider.disabled).toBe(true);
  });

  it('respects T1 slider range (1 μs to 1000 μs)', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const t1Slider = screen.getByTitle(/Energy decay time/) as HTMLInputElement;
    
    expect(t1Slider.min).toBe('1');
    expect(t1Slider.max).toBe('1000');
  });

  it('respects T2 slider range (0.5 μs to 1000 μs)', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const t2Slider = screen.getByTitle(/Phase coherence loss/) as HTMLInputElement;
    
    expect(t2Slider.min).toBe('0.5');
    expect(t2Slider.max).toBe('1000');
  });

  it('respects depolarizing rate range (0% to 10%)', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const depolarizingSlider = screen.getByTitle(/Random Pauli error/) as HTMLInputElement;
    
    expect(depolarizingSlider.min).toBe('0');
    expect(depolarizingSlider.max).toBe('0.1');
  });

  it('respects readout error range (0% to 20%)', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const readoutSlider = screen.getByTitle(/Measurement outcome flip/) as HTMLInputElement;
    
    expect(readoutSlider.min).toBe('0');
    expect(readoutSlider.max).toBe('0.2');
  });

  it('formats percentage values correctly', () => {
    const mockOnChange = vi.fn();
    const customParams: NoiseParameters = {
      T1: 50.0,
      T2: 30.0,
      depolarizingRate: 0.0123,
      readoutError: 0.0789,
    };

    render(<NoiseControlPanel initialParams={customParams} onChange={mockOnChange} />);

    expect(screen.getByText('1.23%')).toBeInTheDocument();
    expect(screen.getByText('7.89%')).toBeInTheDocument();
  });
});

describe('NoiseControlPanel - Parameter Validation', () => {
  it('enforces T2 <= 2*T1 constraint when T2 is adjusted', () => {
    const mockOnChange = vi.fn();
    const initialParams: NoiseParameters = {
      T1: 50.0,
      T2: 30.0,
      depolarizingRate: 0.01,
      readoutError: 0.05,
    };

    render(<NoiseControlPanel initialParams={initialParams} onChange={mockOnChange} />);

    const t2Slider = screen.getByTitle(/Phase coherence loss/) as HTMLInputElement;
    
    // Try to set T2 to 150 (which exceeds 2*T1 = 100)
    fireEvent.change(t2Slider, { target: { value: '150' } });

    // T2 should be clamped to 2*T1 = 100
    const lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.T2).toBe(100);
  });

  it('automatically adjusts T2 when T1 is decreased below T2/2', () => {
    const mockOnChange = vi.fn();
    const initialParams: NoiseParameters = {
      T1: 100.0,
      T2: 150.0,
      depolarizingRate: 0.01,
      readoutError: 0.05,
    };

    render(<NoiseControlPanel initialParams={initialParams} onChange={mockOnChange} />);

    const t1Slider = screen.getByTitle(/Energy decay time/) as HTMLInputElement;
    
    // Decrease T1 to 50, which means T2 should be adjusted to 100 (2*50)
    fireEvent.change(t1Slider, { target: { value: '50' } });

    // T2 should be automatically adjusted to 2*T1 = 100
    const lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.T1).toBe(50);
    expect(lastCall.T2).toBe(100);
  });

  it('displays warning when T2 exceeds 2*T1', () => {
    const mockOnChange = vi.fn();
    const initialParams: NoiseParameters = {
      T1: 50.0,
      T2: 120.0, // Exceeds 2*T1 = 100
      depolarizingRate: 0.01,
      readoutError: 0.05,
    };

    render(<NoiseControlPanel initialParams={initialParams} onChange={mockOnChange} />);

    // Should display warning about T2 constraint violation
    expect(screen.getByText(/T₂.*exceeds 2×T₁/)).toBeInTheDocument();
    expect(screen.getByText(/violates quantum mechanical constraints/)).toBeInTheDocument();
  });

  it('displays warning when depolarizing rate is at or above 10%', () => {
    const mockOnChange = vi.fn();
    const initialParams: NoiseParameters = {
      T1: 50.0,
      T2: 30.0,
      depolarizingRate: 0.1, // 10%
      readoutError: 0.05,
    };

    render(<NoiseControlPanel initialParams={initialParams} onChange={mockOnChange} />);

    // Should display warning about unphysical depolarizing rate
    expect(screen.getByText(/Depolarizing rate.*10%/)).toBeInTheDocument();
    expect(screen.getByText(/unphysical regime/)).toBeInTheDocument();
  });

  it('does not display warnings when parameters are valid', () => {
    const mockOnChange = vi.fn();
    const validParams: NoiseParameters = {
      T1: 50.0,
      T2: 30.0,
      depolarizingRate: 0.05,
      readoutError: 0.05,
    };

    render(<NoiseControlPanel initialParams={validParams} onChange={mockOnChange} />);

    // Should not display any warnings
    expect(screen.queryByText(/⚠️/)).not.toBeInTheDocument();
  });

  it('clamps T1 to valid range', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const t1Slider = screen.getByTitle(/Energy decay time/) as HTMLInputElement;
    
    // Try to set T1 below minimum (1)
    fireEvent.change(t1Slider, { target: { value: '0.5' } });
    let lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.T1).toBe(1);

    // Try to set T1 above maximum (1000)
    fireEvent.change(t1Slider, { target: { value: '1500' } });
    lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.T1).toBe(1000);
  });

  it('clamps depolarizing rate to valid range', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const depolarizingSlider = screen.getByTitle(/Random Pauli error/) as HTMLInputElement;
    
    // Try to set depolarizing rate below minimum (0)
    fireEvent.change(depolarizingSlider, { target: { value: '-0.01' } });
    let lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.depolarizingRate).toBe(0);

    // Try to set depolarizing rate above maximum (0.1)
    fireEvent.change(depolarizingSlider, { target: { value: '0.15' } });
    lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.depolarizingRate).toBe(0.1);
  });

  it('clamps readout error to valid range', () => {
    const mockOnChange = vi.fn();
    render(<NoiseControlPanel onChange={mockOnChange} />);

    const readoutSlider = screen.getByTitle(/Measurement outcome flip/) as HTMLInputElement;
    
    // Try to set readout error below minimum (0)
    fireEvent.change(readoutSlider, { target: { value: '-0.05' } });
    let lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.readoutError).toBe(0);

    // Try to set readout error above maximum (0.2)
    fireEvent.change(readoutSlider, { target: { value: '0.3' } });
    lastCall = mockOnChange.mock.calls[mockOnChange.mock.calls.length - 1][0];
    expect(lastCall.readoutError).toBe(0.2);
  });

  it('displays multiple warnings simultaneously', () => {
    const mockOnChange = vi.fn();
    const problematicParams: NoiseParameters = {
      T1: 50.0,
      T2: 120.0, // Exceeds 2*T1
      depolarizingRate: 0.1, // At 10%
      readoutError: 0.05,
    };

    render(<NoiseControlPanel initialParams={problematicParams} onChange={mockOnChange} />);

    // Should display both warnings
    expect(screen.getByText(/T₂.*exceeds 2×T₁/)).toBeInTheDocument();
    expect(screen.getByText(/Depolarizing rate.*10%/)).toBeInTheDocument();
  });
});
