/**
 * Unit tests for SimulationControls component
 * Feature: quantum-fragility-simulator
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { SimulationControls } from '../components/SimulationControls';

describe('SimulationControls', () => {
  const defaultProps = {
    isPlaying: false,
    simulationTime: 0,
    timeScale: 1.0,
    onPlay: vi.fn(),
    onPause: vi.fn(),
    onReset: vi.fn(),
    onTimeScaleChange: vi.fn(),
  };

  it('should render play button when not playing', () => {
    render(<SimulationControls {...defaultProps} />);
    
    const playButton = screen.getByRole('button', { name: /play simulation/i });
    expect(playButton).toBeDefined();
    expect(playButton.textContent).toContain('Play');
  });

  it('should render pause button when playing', () => {
    render(<SimulationControls {...defaultProps} isPlaying={true} />);
    
    const pauseButton = screen.getByRole('button', { name: /pause simulation/i });
    expect(pauseButton).toBeDefined();
    expect(pauseButton.textContent).toContain('Pause');
  });

  it('should render reset button', () => {
    render(<SimulationControls {...defaultProps} />);
    
    const resetButton = screen.getByRole('button', { name: /reset simulation/i });
    expect(resetButton).toBeDefined();
    expect(resetButton.textContent).toContain('Reset');
  });

  it('should display current simulation time', () => {
    render(<SimulationControls {...defaultProps} simulationTime={42.5} />);
    
    const timeDisplay = screen.getByText('42.50 μs');
    expect(timeDisplay).toBeDefined();
  });

  it('should display time scale value', () => {
    render(<SimulationControls {...defaultProps} timeScale={2.5} />);
    
    const timeScaleDisplay = screen.getByText('2.5×');
    expect(timeScaleDisplay).toBeDefined();
  });

  it('should call onPlay when play button is clicked', () => {
    const onPlay = vi.fn();
    render(<SimulationControls {...defaultProps} onPlay={onPlay} />);
    
    const playButton = screen.getByRole('button', { name: /play simulation/i });
    fireEvent.click(playButton);
    
    expect(onPlay).toHaveBeenCalledTimes(1);
  });

  it('should call onPause when pause button is clicked', () => {
    const onPause = vi.fn();
    render(<SimulationControls {...defaultProps} isPlaying={true} onPause={onPause} />);
    
    const pauseButton = screen.getByRole('button', { name: /pause simulation/i });
    fireEvent.click(pauseButton);
    
    expect(onPause).toHaveBeenCalledTimes(1);
  });

  it('should call onReset when reset button is clicked', () => {
    const onReset = vi.fn();
    render(<SimulationControls {...defaultProps} onReset={onReset} />);
    
    const resetButton = screen.getByRole('button', { name: /reset simulation/i });
    fireEvent.click(resetButton);
    
    expect(onReset).toHaveBeenCalledTimes(1);
  });

  it('should render time scale slider', () => {
    render(<SimulationControls {...defaultProps} />);
    
    const slider = screen.getByRole('slider', { name: /time scale control/i });
    expect(slider).toBeDefined();
  });

  it('should call onTimeScaleChange when slider is released', () => {
    const onTimeScaleChange = vi.fn();
    render(<SimulationControls {...defaultProps} onTimeScaleChange={onTimeScaleChange} />);
    
    const slider = screen.getByRole('slider', { name: /time scale control/i });
    
    // Change slider value
    fireEvent.change(slider, { target: { value: '75' } }); // Should map to ~3.16×
    fireEvent.mouseUp(slider);
    
    expect(onTimeScaleChange).toHaveBeenCalledTimes(1);
    // Verify the scale is approximately correct (75 maps to log scale ~3.16)
    const calledScale = onTimeScaleChange.mock.calls[0][0];
    expect(calledScale).toBeGreaterThan(3.0);
    expect(calledScale).toBeLessThan(3.5);
  });

  it('should disable all controls when disabled prop is true', () => {
    render(<SimulationControls {...defaultProps} disabled={true} />);
    
    const playButton = screen.getByRole('button', { name: /play simulation/i });
    const resetButton = screen.getByRole('button', { name: /reset simulation/i });
    const slider = screen.getByRole('slider', { name: /time scale control/i });
    
    expect(playButton.hasAttribute('disabled')).toBe(true);
    expect(resetButton.hasAttribute('disabled')).toBe(true);
    expect(slider.hasAttribute('disabled')).toBe(true);
  });

  it('should format time with 2 decimal places', () => {
    render(<SimulationControls {...defaultProps} simulationTime={123.456789} />);
    
    const timeDisplay = screen.getByText('123.46 μs');
    expect(timeDisplay).toBeDefined();
  });

  it('should format time scale correctly for values < 1', () => {
    render(<SimulationControls {...defaultProps} timeScale={0.5} />);
    
    const timeScaleDisplay = screen.getByText('0.5×');
    expect(timeScaleDisplay).toBeDefined();
  });

  it('should format time scale correctly for values >= 10', () => {
    render(<SimulationControls {...defaultProps} timeScale={10.0} />);
    
    // Use getAllByText since "10×" appears both in the display and scale marks
    const timeScaleDisplays = screen.getAllByText('10×');
    expect(timeScaleDisplays.length).toBeGreaterThan(0);
    // Verify at least one has the correct class
    const hasCorrectClass = timeScaleDisplays.some(el => 
      el.className.includes('timeScaleValue')
    );
    expect(hasCorrectClass).toBe(true);
  });

  it('should show scale marks for 0.1×, 1×, and 10×', () => {
    render(<SimulationControls {...defaultProps} />);
    
    expect(screen.getByText('0.1×')).toBeDefined();
    expect(screen.getByText('1×')).toBeDefined();
    expect(screen.getByText('10×')).toBeDefined();
  });

  it('should handle time scale change on touch devices', () => {
    const onTimeScaleChange = vi.fn();
    render(<SimulationControls {...defaultProps} onTimeScaleChange={onTimeScaleChange} />);
    
    const slider = screen.getByRole('slider', { name: /time scale control/i });
    
    // Change slider value
    fireEvent.change(slider, { target: { value: '25' } }); // Should map to ~0.316×
    fireEvent.touchEnd(slider);
    
    expect(onTimeScaleChange).toHaveBeenCalledTimes(1);
    const calledScale = onTimeScaleChange.mock.calls[0][0];
    expect(calledScale).toBeGreaterThan(0.3);
    expect(calledScale).toBeLessThan(0.35);
  });

  it('should update local time scale state when slider changes', () => {
    render(<SimulationControls {...defaultProps} timeScale={1.0} />);
    
    const slider = screen.getByRole('slider', { name: /time scale control/i });
    
    // Change slider to a different value
    fireEvent.change(slider, { target: { value: '60' } }); // Should map to ~1.6×
    
    // The displayed value should update (60 maps to log scale of 0.2, which is 10^0.2 ≈ 1.58)
    const timeScaleDisplay = screen.getByText('1.6×');
    expect(timeScaleDisplay).toBeDefined();
  });

  it('should handle edge case: minimum time scale (0.1×)', () => {
    render(<SimulationControls {...defaultProps} timeScale={0.1} />);
    
    // Use getAllByText since "0.1×" appears both in the display and scale marks
    const timeScaleDisplays = screen.getAllByText('0.1×');
    expect(timeScaleDisplays.length).toBeGreaterThan(0);
    // Verify at least one has the correct class
    const hasCorrectClass = timeScaleDisplays.some(el => 
      el.className.includes('timeScaleValue')
    );
    expect(hasCorrectClass).toBe(true);
  });

  it('should handle edge case: maximum time scale (10×)', () => {
    render(<SimulationControls {...defaultProps} timeScale={10.0} />);
    
    // Use getAllByText since "10×" appears both in the display and scale marks
    const timeScaleDisplays = screen.getAllByText('10×');
    expect(timeScaleDisplays.length).toBeGreaterThan(0);
    // Verify at least one has the correct class
    const hasCorrectClass = timeScaleDisplays.some(el => 
      el.className.includes('timeScaleValue')
    );
    expect(hasCorrectClass).toBe(true);
  });

  it('should handle edge case: zero simulation time', () => {
    render(<SimulationControls {...defaultProps} simulationTime={0} />);
    
    const timeDisplay = screen.getByText('0.00 μs');
    expect(timeDisplay).toBeDefined();
  });

  it('should not call onPlay when disabled', () => {
    const onPlay = vi.fn();
    render(<SimulationControls {...defaultProps} onPlay={onPlay} disabled={true} />);
    
    const playButton = screen.getByRole('button', { name: /play simulation/i });
    fireEvent.click(playButton);
    
    // Button is disabled, so click should not trigger callback
    expect(onPlay).not.toHaveBeenCalled();
  });
});
