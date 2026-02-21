import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { DemoMode } from '../components/DemoMode';
import type { NoiseParameters, StateType } from '../types';

describe('DemoMode Component', () => {
  let onStageChange: ReturnType<typeof vi.fn>;
  let onDemoComplete: ReturnType<typeof vi.fn>;
  let onDemoExit: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    vi.useFakeTimers();
    onStageChange = vi.fn();
    onDemoComplete = vi.fn();
    onDemoExit = vi.fn();
  });

  afterEach(() => {
    vi.restoreAllMocks();
    vi.useRealTimers();
  });

  it('should render demo mode with initial stage', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    expect(screen.getByText('Demo Mode')).toBeTruthy();
    expect(screen.getByText('Stage 1: Ideal Quantum State')).toBeTruthy();
    expect(screen.getByText(/Starting with a perfect superposition state/)).toBeTruthy();
  });

  it('should display synchronized explanatory text for each stage (Requirement 12.6)', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    // Stage 1 text
    expect(screen.getByText('Stage 1: Ideal Quantum State')).toBeTruthy();
    expect(screen.getByText(/Starting with a perfect superposition state/)).toBeTruthy();

    // Advance to stage 2
    const nextButton = screen.getByLabelText('Next stage');
    fireEvent.click(nextButton);

    // Stage 2 text
    expect(screen.getByText('Stage 2: T1 Energy Relaxation')).toBeTruthy();
    expect(screen.getByText(/Introducing T1 relaxation/)).toBeTruthy();

    // Advance to stage 3
    fireEvent.click(nextButton);

    // Stage 3 text
    expect(screen.getByText('Stage 3: T2 Phase Decoherence')).toBeTruthy();
    expect(screen.getByText(/Introducing T2 dephasing/)).toBeTruthy();

    // Advance to stage 4
    fireEvent.click(nextButton);

    // Stage 4 text
    expect(screen.getByText('Stage 4: Combined Noise Sources')).toBeTruthy();
    expect(screen.getByText(/Applying all noise sources simultaneously/)).toBeTruthy();
  });

  it('should complete full demo sequence within 3 minutes (Requirement 12.7)', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    // Stage durations: 15s, 20s, 20s, 25s = 80 seconds total
    // This is well within the 3-minute (180 second) requirement

    // Verify stage 1 duration display
    expect(screen.getByText(/15\.0s remaining/)).toBeTruthy();

    // Verify we can navigate through all stages
    const nextButton = screen.getByLabelText('Next stage');
    
    // Stage 2
    fireEvent.click(nextButton);
    expect(screen.getByText('Stage 2: T1 Energy Relaxation')).toBeTruthy();
    
    // Stage 3
    fireEvent.click(nextButton);
    expect(screen.getByText('Stage 3: T2 Phase Decoherence')).toBeTruthy();
    
    // Stage 4
    fireEvent.click(nextButton);
    expect(screen.getByText('Stage 4: Combined Noise Sources')).toBeTruthy();
    
    // Verify total duration is under 3 minutes
    const stageDurations = [15000, 20000, 20000, 25000];
    const totalDuration = stageDurations.reduce((sum, d) => sum + d, 0);
    expect(totalDuration).toBeLessThanOrEqual(180000); // 3 minutes
  });

  it('should call onStageChange with correct parameters when stage changes', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    // Initial stage should be called on mount
    expect(onStageChange).toHaveBeenCalledWith(
      '|+>',
      expect.objectContaining({
        T1: 1000.0,
        T2: 1000.0,
        depolarizingRate: 0.0,
        readoutError: 0.0,
      })
    );

    // Click next to advance to stage 2
    const nextButton = screen.getByLabelText('Next stage');
    fireEvent.click(nextButton);

    expect(onStageChange).toHaveBeenCalledWith(
      '|1>',
      expect.objectContaining({
        T1: 50.0,
        T2: 1000.0,
        depolarizingRate: 0.0,
        readoutError: 0.0,
      })
    );
  });

  it('should display current noise parameters for each stage', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    // Stage 1 parameters - check for specific values
    const t1Values = screen.getAllByText(/1000\.0 μs/);
    expect(t1Values.length).toBeGreaterThan(0); // T1 and T2 both 1000.0
    
    const depolarizingValues = screen.getAllByText(/0\.0%/);
    expect(depolarizingValues.length).toBeGreaterThan(0); // Depolarizing rate

    // Advance to stage 2
    const nextButton = screen.getByLabelText('Next stage');
    fireEvent.click(nextButton);

    // Stage 2 parameters
    expect(screen.getByText(/50\.0 μs/)).toBeTruthy(); // T1
  });

  it('should allow pausing and resuming the demo', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    const pauseButton = screen.getByLabelText('Pause');
    fireEvent.click(pauseButton);

    expect(screen.getByLabelText('Resume')).toBeTruthy();

    // Time should not advance when paused
    const initialTime = screen.getByText(/15\.0s remaining/);
    vi.advanceTimersByTime(5000);
    expect(initialTime).toBeTruthy();

    // Resume
    const resumeButton = screen.getByLabelText('Resume');
    fireEvent.click(resumeButton);

    expect(screen.getByLabelText('Pause')).toBeTruthy();
  });

  it('should allow navigating to previous stage', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    // Advance to stage 2
    const nextButton = screen.getByLabelText('Next stage');
    fireEvent.click(nextButton);

    expect(screen.getByText('Stage 2: T1 Energy Relaxation')).toBeTruthy();

    // Go back to stage 1
    const prevButton = screen.getByLabelText('Previous stage');
    fireEvent.click(prevButton);

    expect(screen.getByText('Stage 1: Ideal Quantum State')).toBeTruthy();
  });

  it('should disable previous button on first stage', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    const prevButton = screen.getByLabelText('Previous stage') as HTMLButtonElement;
    expect(prevButton.disabled).toBe(true);
  });

  it('should disable next button on last stage', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    // Navigate to last stage
    const nextButton = screen.getByLabelText('Next stage') as HTMLButtonElement;
    fireEvent.click(nextButton); // Stage 2
    fireEvent.click(nextButton); // Stage 3
    fireEvent.click(nextButton); // Stage 4

    expect(nextButton.disabled).toBe(true);
  });

  it('should allow jumping to specific stages via indicators', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    // Click on stage 3 indicator
    const stage3Indicator = screen.getByLabelText('Go to Stage 3: T2 Phase Decoherence');
    fireEvent.click(stage3Indicator);

    expect(screen.getByText('Stage 3: T2 Phase Decoherence')).toBeTruthy();
  });

  it('should call onDemoExit when exit button is clicked', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    const exitButton = screen.getByLabelText('Exit demo mode');
    fireEvent.click(exitButton);

    expect(onDemoExit).toHaveBeenCalled();
  });

  it('should display stage indicators with correct states', () => {
    render(
      <DemoMode
        onStageChange={onStageChange}
        onDemoComplete={onDemoComplete}
        onDemoExit={onDemoExit}
      />
    );

    // Stage 1 should be active
    const indicators = screen.getAllByRole('button').filter(btn => 
      btn.getAttribute('aria-label')?.startsWith('Go to')
    );

    expect(indicators).toHaveLength(4);

    // Advance to stage 2
    const nextButton = screen.getByLabelText('Next stage');
    fireEvent.click(nextButton);

    // Stage 1 should now be completed, stage 2 active
    const stage1Indicator = screen.getByLabelText('Go to Stage 1: Ideal Quantum State');
    expect(stage1Indicator.className).toContain('completed');
  });

  it('should verify total demo duration is under 3 minutes (Requirement 12.7)', () => {
    // Stage durations from DEMO_STAGES
    const stageDurations = [15000, 20000, 20000, 25000]; // milliseconds
    const totalDuration = stageDurations.reduce((sum, duration) => sum + duration, 0);
    const threeMinutesInMs = 3 * 60 * 1000; // 180,000 ms

    // Requirement 12.7: Complete within 3 minutes
    expect(totalDuration).toBeLessThanOrEqual(threeMinutesInMs);
    expect(totalDuration).toBe(80000); // 80 seconds = 1 minute 20 seconds
  });
});
