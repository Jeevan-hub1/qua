/**
 * Unit tests for StatePreparationPanel component
 * Feature: quantum-fragility-simulator
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import { StatePreparationPanel } from '../components/StatePreparationPanel';
import type { StateType, CustomStateParams } from '../types';

describe('StatePreparationPanel', () => {
  it('renders all state selection buttons', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    // Check that all state buttons are present using their text content
    expect(screen.getByRole('button', { name: '|0⟩' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '|1⟩' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '|+⟩' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '|−⟩' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Custom' })).toBeInTheDocument();
  });

  it('calls onStateSelect when |0⟩ button is clicked', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    const button = screen.getByRole('button', { name: '|0⟩' });
    fireEvent.click(button);

    expect(mockOnStateSelect).toHaveBeenCalledWith('|0>');
  });

  it('calls onStateSelect when |1⟩ button is clicked', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    const button = screen.getByText('|1⟩');
    fireEvent.click(button);

    expect(mockOnStateSelect).toHaveBeenCalledWith('|1>');
  });

  it('calls onStateSelect when |+⟩ button is clicked', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    const button = screen.getByText('|+⟩');
    fireEvent.click(button);

    expect(mockOnStateSelect).toHaveBeenCalledWith('|+>');
  });

  it('calls onStateSelect when |−⟩ button is clicked', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    const button = screen.getByText('|−⟩');
    fireEvent.click(button);

    expect(mockOnStateSelect).toHaveBeenCalledWith('|->');
  });

  it('shows custom controls when Custom button is clicked', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    const customButton = screen.getByText('Custom');
    fireEvent.click(customButton);

    // Check that theta and phi sliders appear
    expect(screen.getByLabelText(/θ \(theta\)/)).toBeInTheDocument();
    expect(screen.getByLabelText(/φ \(phi\)/)).toBeInTheDocument();
  });

  it('calls onStateSelect with custom parameters when Custom is clicked', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    const customButton = screen.getByText('Custom');
    fireEvent.click(customButton);

    expect(mockOnStateSelect).toHaveBeenCalledWith('custom', {
      theta: Math.PI / 2,
      phi: 0,
    });
  });

  it('updates theta value when slider is moved', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    // Click Custom to show sliders
    const customButton = screen.getByText('Custom');
    fireEvent.click(customButton);

    // Clear previous calls
    mockOnStateSelect.mockClear();

    // Change theta slider
    const thetaSlider = screen.getByLabelText(/θ \(theta\)/) as HTMLInputElement;
    fireEvent.change(thetaSlider, { target: { value: '1.0' } });

    expect(mockOnStateSelect).toHaveBeenCalledWith('custom', {
      theta: 1.0,
      phi: 0,
    });
  });

  it('updates phi value when slider is moved', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    // Click Custom to show sliders
    const customButton = screen.getByText('Custom');
    fireEvent.click(customButton);

    // Clear previous calls
    mockOnStateSelect.mockClear();

    // Change phi slider
    const phiSlider = screen.getByLabelText(/φ \(phi\)/) as HTMLInputElement;
    fireEvent.change(phiSlider, { target: { value: '3.14' } });

    expect(mockOnStateSelect).toHaveBeenCalledWith('custom', {
      theta: Math.PI / 2,
      phi: 3.14,
    });
  });

  it('displays bra-ket notation for |0⟩ state', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    const button = screen.getByRole('button', { name: '|0⟩' });
    fireEvent.click(button);

    // Check the state display area contains the notation
    expect(screen.getByText('Current State:')).toBeInTheDocument();
  });

  it('displays bra-ket notation for |+⟩ state', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    const button = screen.getByRole('button', { name: '|+⟩' });
    fireEvent.click(button);

    expect(screen.getByText(/\|\+⟩ = \(\|0⟩ \+ \|1⟩\)\/√2/)).toBeInTheDocument();
  });

  it('disables all buttons when disabled prop is true', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} disabled={true} />);

    const buttons = screen.getAllByRole('button');
    buttons.forEach((button) => {
      expect(button).toBeDisabled();
    });
  });

  it('highlights the selected state button', () => {
    const mockOnStateSelect = vi.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);

    const button = screen.getByRole('button', { name: '|1⟩' });
    fireEvent.click(button);

    // Check that the button has the active class (CSS module generates unique class names)
    expect(button.className).toContain('active');
  });
});
