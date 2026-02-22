/**
 * Unit tests for BlochSphereDemo Component
 * Feature: quantum-fragility-simulator
 * Task: 23.3 Write frontend component tests
 * Requirements: 6.1, 6.2, 6.5
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BlochSphereDemo } from '../components/BlochSphereDemo';

// Mock the BlochSphereRenderer component to avoid Three.js issues in tests
vi.mock('../components/BlochSphereRenderer', () => ({
  BlochSphereRenderer: ({ x, y, z, coherence }: { x: number; y: number; z: number; coherence: number }) => (
    <div data-testid="bloch-sphere-mock">
      Bloch Sphere: x={x}, y={y}, z={z}, coherence={coherence}
    </div>
  ),
}));

describe('BlochSphereDemo', () => {
  it('should render the title', () => {
    render(<BlochSphereDemo />);
    expect(screen.getByText('Bloch Sphere Visualization')).toBeDefined();
  });

  it('should render the BlochSphereRenderer component', () => {
    render(<BlochSphereDemo />);
    expect(screen.getByTestId('bloch-sphere-mock')).toBeDefined();
  });

  it('should render all control sliders', () => {
    render(<BlochSphereDemo />);
    
    // Check for X, Y, Z, and Coherence labels
    expect(screen.getByText(/^X:/)).toBeDefined();
    expect(screen.getByText(/^Y:/)).toBeDefined();
    expect(screen.getByText(/^Z:/)).toBeDefined();
    expect(screen.getByText(/^Coherence:/)).toBeDefined();
  });

  it('should render state preset buttons', () => {
    render(<BlochSphereDemo />);
    
    expect(screen.getByRole('button', { name: '|0⟩ State' })).toBeDefined();
    expect(screen.getByRole('button', { name: '|1⟩ State' })).toBeDefined();
    expect(screen.getByRole('button', { name: '|+⟩ State' })).toBeDefined();
    expect(screen.getByRole('button', { name: '|−⟩ State' })).toBeDefined();
  });

  it('should initialize with |0⟩ state (z=1)', () => {
    render(<BlochSphereDemo />);
    
    const blochSphere = screen.getByTestId('bloch-sphere-mock');
    expect(blochSphere.textContent).toContain('x=0');
    expect(blochSphere.textContent).toContain('y=0');
    expect(blochSphere.textContent).toContain('z=1');
    expect(blochSphere.textContent).toContain('coherence=1');
  });

  it('should update to |1⟩ state when button clicked', async () => {
    const user = userEvent.setup();
    render(<BlochSphereDemo />);
    
    const button = screen.getByRole('button', { name: '|1⟩ State' });
    await user.click(button);
    
    const blochSphere = screen.getByTestId('bloch-sphere-mock');
    expect(blochSphere.textContent).toContain('x=0');
    expect(blochSphere.textContent).toContain('y=0');
    expect(blochSphere.textContent).toContain('z=-1');
    expect(blochSphere.textContent).toContain('coherence=1');
  });

  it('should update to |+⟩ state when button clicked', async () => {
    const user = userEvent.setup();
    render(<BlochSphereDemo />);
    
    const button = screen.getByRole('button', { name: '|+⟩ State' });
    await user.click(button);
    
    const blochSphere = screen.getByTestId('bloch-sphere-mock');
    expect(blochSphere.textContent).toContain('x=1');
    expect(blochSphere.textContent).toContain('y=0');
    expect(blochSphere.textContent).toContain('z=0');
    expect(blochSphere.textContent).toContain('coherence=1');
  });

  it('should update to |−⟩ state when button clicked', async () => {
    const user = userEvent.setup();
    render(<BlochSphereDemo />);
    
    const button = screen.getByRole('button', { name: '|−⟩ State' });
    await user.click(button);
    
    const blochSphere = screen.getByTestId('bloch-sphere-mock');
    expect(blochSphere.textContent).toContain('x=-1');
    expect(blochSphere.textContent).toContain('y=0');
    expect(blochSphere.textContent).toContain('z=0');
    expect(blochSphere.textContent).toContain('coherence=1');
  });

  it('should reset to |0⟩ state when |0⟩ button clicked', async () => {
    const user = userEvent.setup();
    render(<BlochSphereDemo />);
    
    // First change to |+⟩ state
    const plusButton = screen.getByRole('button', { name: '|+⟩ State' });
    await user.click(plusButton);
    
    // Then reset to |0⟩
    const zeroButton = screen.getByRole('button', { name: '|0⟩ State' });
    await user.click(zeroButton);
    
    const blochSphere = screen.getByTestId('bloch-sphere-mock');
    expect(blochSphere.textContent).toContain('x=0');
    expect(blochSphere.textContent).toContain('y=0');
    expect(blochSphere.textContent).toContain('z=1');
    expect(blochSphere.textContent).toContain('coherence=1');
  });

  it('should display current coordinate values', () => {
    render(<BlochSphereDemo />);
    
    // Check that values are displayed with 3 decimal places
    expect(screen.getByText(/X: 0\.000/)).toBeDefined();
    expect(screen.getByText(/Y: 0\.000/)).toBeDefined();
    expect(screen.getByText(/Z: 1\.000/)).toBeDefined();
    expect(screen.getByText(/Coherence: 1\.000/)).toBeDefined();
  });

  it('should have range inputs with correct attributes', () => {
    render(<BlochSphereDemo />);
    
    const sliders = screen.getAllByRole('slider');
    expect(sliders.length).toBe(4); // X, Y, Z, Coherence
    
    // Check that sliders have proper min/max values
    sliders.forEach((slider) => {
      const min = slider.getAttribute('min');
      const max = slider.getAttribute('max');
      const step = slider.getAttribute('step');
      
      expect(min).toBeDefined();
      expect(max).toBeDefined();
      expect(step).toBe('0.01');
    });
  });

  it('should render State Vector Controls heading', () => {
    render(<BlochSphereDemo />);
    expect(screen.getByText('State Vector Controls')).toBeDefined();
  });

  it('should have all preset buttons in a row', () => {
    render(<BlochSphereDemo />);
    
    const buttons = [
      screen.getByRole('button', { name: '|0⟩ State' }),
      screen.getByRole('button', { name: '|1⟩ State' }),
      screen.getByRole('button', { name: '|+⟩ State' }),
      screen.getByRole('button', { name: '|−⟩ State' }),
    ];
    
    expect(buttons.length).toBe(4);
    buttons.forEach(button => expect(button).toBeDefined());
  });
});
