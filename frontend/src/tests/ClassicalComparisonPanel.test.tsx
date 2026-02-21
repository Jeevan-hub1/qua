/**
 * Unit tests for ClassicalComparisonPanel component
 * Feature: quantum-fragility-simulator
 * 
 * Tests the classical vs quantum comparison display component
 * Validates: Requirements 8.1, 8.2, 8.3
 */

import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { ClassicalComparisonPanel } from '../components/ClassicalComparisonPanel';
import type { QuantumState } from '../types';

describe('ClassicalComparisonPanel', () => {
  const createQuantumState = (
    alphaReal: number,
    alphaImag: number,
    betaReal: number,
    betaImag: number,
    coherence: number
  ): QuantumState => ({
    alpha: { real: alphaReal, imag: alphaImag },
    beta: { real: betaReal, imag: betaImag },
    coherence,
    timestamp: 0,
  });

  it('should render when enabled', () => {
    const state = createQuantumState(1, 0, 0, 0, 1.0);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText('Classical vs Quantum')).toBeDefined();
  });

  it('should not render when disabled', () => {
    const state = createQuantumState(1, 0, 0, 0, 1.0);
    const { container } = render(<ClassicalComparisonPanel quantumState={state} enabled={false} />);
    
    expect(container.firstChild).toBeNull();
  });

  it('should display classical bit as 0 for |0⟩ state', () => {
    const state = createQuantumState(1, 0, 0, 0, 1.0);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    // Check for classical bit value 0
    const bitDisplay = screen.getByText('0');
    expect(bitDisplay).toBeDefined();
  });

  it('should display classical bit as 1 for |1⟩ state', () => {
    const state = createQuantumState(0, 0, 1, 0, 1.0);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    // Check for classical bit value 1
    const bitDisplay = screen.getByText('1');
    expect(bitDisplay).toBeDefined();
  });

  it('should show "Stable" for classical bit', () => {
    const state = createQuantumState(1, 0, 0, 0, 1.0);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText('Stable')).toBeDefined();
  });

  it('should show "Coherent" for high coherence quantum state', () => {
    const state = createQuantumState(1, 0, 0, 0, 0.9);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText('Coherent')).toBeDefined();
  });

  it('should show "Degrading" for medium coherence quantum state', () => {
    const state = createQuantumState(1, 0, 0, 0, 0.5);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText('Degrading')).toBeDefined();
  });

  it('should show "Decoherent" for low coherence quantum state', () => {
    const state = createQuantumState(1, 0, 0, 0, 0.2);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText('Decoherent')).toBeDefined();
  });

  it('should detect superposition state', () => {
    // |+⟩ state: (|0⟩ + |1⟩)/√2
    const state = createQuantumState(0.707, 0, 0.707, 0, 1.0);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText('Superposition')).toBeDefined();
    expect(screen.getByText('In superposition')).toBeDefined();
  });

  it('should detect basis state (not in superposition)', () => {
    const state = createQuantumState(1, 0, 0, 0, 1.0);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText('Basis State |0⟩')).toBeDefined();
  });

  it('should display coherence percentage', () => {
    const state = createQuantumState(1, 0, 0, 0, 0.753);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText(/Coherence: 75\.3%/)).toBeDefined();
  });

  it('should show classical properties', () => {
    const state = createQuantumState(1, 0, 0, 0, 1.0);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText('Two discrete states only')).toBeDefined();
    expect(screen.getByText('Noise resistant')).toBeDefined();
    expect(screen.getAllByText('No superposition').length).toBeGreaterThan(0);
  });

  it('should show quantum properties', () => {
    const state = createQuantumState(1, 0, 0, 0, 1.0);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText('Continuous state space')).toBeDefined();
    expect(screen.getByText('Fragile to noise')).toBeDefined();
  });

  it('should display explanation text', () => {
    const state = createQuantumState(1, 0, 0, 0, 1.0);
    render(<ClassicalComparisonPanel quantumState={state} enabled={true} />);
    
    expect(screen.getByText('Why Quantum States Are Fragile')).toBeDefined();
    expect(screen.getByText(/Classical bits occupy only two discrete states/)).toBeDefined();
  });
});
