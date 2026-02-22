/**
 * SimulationControls component
 * Feature: quantum-fragility-simulator
 * 
 * Provides controls for managing quantum state simulation:
 * - Play/Pause/Reset buttons for simulation control
 * - Current simulation time display
 * - Time scale control (0.1× to 10× speed)
 * 
 * Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6
 */

import { useState, useEffect } from 'react';
import styles from './SimulationControls.module.css';

export interface SimulationControlsProps {
  /** Whether the simulation is currently playing */
  isPlaying: boolean;
  /** Current simulation time in microseconds */
  simulationTime: number;
  /** Time scale multiplier (0.1 to 10) */
  timeScale: number;
  /** Callback when play button is clicked */
  onPlay: () => void;
  /** Callback when pause button is clicked */
  onPause: () => void;
  /** Callback when reset button is clicked */
  onReset: () => void;
  /** Callback when time scale changes */
  onTimeScaleChange: (scale: number) => void;
  /** Whether controls should be disabled */
  disabled?: boolean;
}

/**
 * SimulationControls component for managing quantum simulation playback
 * 
 * Validates: Requirements 7.1, 7.2, 7.3, 7.4, 7.5, 7.6
 */
export function SimulationControls({
  isPlaying,
  simulationTime,
  timeScale,
  onPlay,
  onPause,
  onReset,
  onTimeScaleChange,
  disabled = false,
}: SimulationControlsProps) {
  // Local state for slider to enable smooth dragging
  const [localTimeScale, setLocalTimeScale] = useState(timeScale);

  // Sync local state with prop when it changes externally
  useEffect(() => {
    setLocalTimeScale(timeScale);
  }, [timeScale]);

  /**
   * Handle time scale slider change
   * Uses logarithmic scale for better control across wide range (0.1× to 10×)
   */
  const handleTimeScaleChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const sliderValue = parseFloat(event.target.value);
    // Convert linear slider (0-100) to logarithmic scale (0.1-10)
    // log10(0.1) = -1, log10(10) = 1, so we map 0-100 to -1 to 1
    const logScale = (sliderValue / 50) - 1; // Maps 0-100 to -1 to 1
    const scale = Math.pow(10, logScale); // 10^(-1) = 0.1, 10^1 = 10
    setLocalTimeScale(scale);
    // Immediately apply the change for real-time feedback
    onTimeScaleChange(scale);
  };

  /**
   * Handle slider release - commit the change (now redundant but kept for compatibility)
   */
  const handleTimeScaleCommit = () => {
    onTimeScaleChange(localTimeScale);
  };

  /**
   * Convert time scale to slider position (0-100)
   */
  const timeScaleToSlider = (scale: number): number => {
    const logScale = Math.log10(scale); // -1 to 1
    return (logScale + 1) * 50; // 0 to 100
  };

  /**
   * Format time for display
   */
  const formatTime = (time: number): string => {
    return time.toFixed(2);
  };

  /**
   * Format time scale for display
   */
  const formatTimeScale = (scale: number): string => {
    if (scale < 1) {
      return `${scale.toFixed(1)}×`;
    } else if (scale >= 10) {
      return `${scale.toFixed(0)}×`;
    } else {
      return `${scale.toFixed(1)}×`;
    }
  };

  return (
    <div className={styles.container}>
      {/* Play/Pause/Reset Buttons */}
      <div className={styles.buttonGroup}>
        {!isPlaying ? (
          <button
            className={`${styles.button} ${styles.playButton}`}
            onClick={onPlay}
            disabled={disabled}
            aria-label="Play simulation"
            title="Start simulation (Requirement 7.1)"
          >
            ▶ Play
          </button>
        ) : (
          <button
            className={`${styles.button} ${styles.pauseButton}`}
            onClick={onPause}
            disabled={disabled}
            aria-label="Pause simulation"
            title="Pause simulation (Requirement 7.2)"
          >
            ⏸ Pause
          </button>
        )}
        
        <button
          className={`${styles.button} ${styles.resetButton}`}
          onClick={onReset}
          disabled={disabled}
          aria-label="Reset simulation"
          title="Reset to initial state (Requirement 7.3)"
        >
          ⟲ Reset
        </button>
      </div>

      {/* Simulation Time Display */}
      <div className={styles.timeDisplay}>
        <span className={styles.timeLabel}>Simulation Time</span>
        <span className={styles.timeValue} title="Current simulation time (Requirement 7.5)">
          {formatTime(simulationTime)} μs
        </span>
      </div>

      {/* Time Scale Control */}
      <div className={styles.timeScaleControl}>
        <div className={styles.timeScaleLabel}>
          <span>Time Scale</span>
          <span className={styles.timeScaleValue} title="Simulation speed multiplier (Requirement 7.6)">
            {formatTimeScale(localTimeScale)}
          </span>
        </div>
        
        <input
          type="range"
          min="0"
          max="100"
          step="1"
          value={timeScaleToSlider(localTimeScale)}
          onChange={handleTimeScaleChange}
          onMouseUp={handleTimeScaleCommit}
          onTouchEnd={handleTimeScaleCommit}
          className={styles.slider}
          disabled={disabled}
          aria-label="Time scale control"
          title="Adjust simulation speed from 0.1× to 10× (Requirement 7.6)"
        />
        
        <div className={styles.scaleMarks}>
          <span>0.1×</span>
          <span>1×</span>
          <span>10×</span>
        </div>
      </div>
    </div>
  );
}
