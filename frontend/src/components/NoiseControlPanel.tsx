/**
 * NoiseControlPanel Component
 * Feature: quantum-fragility-simulator
 * 
 * Provides UI controls for adjusting quantum noise parameters:
 * - T1 relaxation time (1 μs to 1 ms)
 * - T2 dephasing time (0.5 μs to 1 ms)
 * - Depolarizing noise rate (0% to 10%)
 * - Readout error probability (0% to 20%)
 * 
 * Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.6
 */

import { useState, useEffect } from 'react';
import type { NoiseParameters } from '../types';
import { Tooltip } from './Tooltip';
import { InfoPanel } from './InfoPanel';
import styles from './NoiseControlPanel.module.css';

interface NoiseControlPanelProps {
  initialParams?: NoiseParameters;
  onChange: (params: NoiseParameters) => void;
  disabled?: boolean;
}

/**
 * Default noise parameters
 */
const DEFAULT_PARAMS: NoiseParameters = {
  T1: 50.0,              // 50 microseconds
  T2: 30.0,              // 30 microseconds
  depolarizingRate: 0.01, // 1%
  readoutError: 0.05,    // 5%
};

/**
 * Parameter validation ranges
 */
const PARAM_RANGES = {
  T1: { min: 1, max: 1000 },
  T2: { min: 0.5, max: 1000 },
  depolarizingRate: { min: 0, max: 0.1 },
  readoutError: { min: 0, max: 0.2 },
};

/**
 * Warning thresholds for unphysical parameters
 */
const WARNING_THRESHOLDS = {
  depolarizingRate: 0.1, // Warn if at or above 10%
};

export function NoiseControlPanel({ 
  initialParams = DEFAULT_PARAMS, 
  onChange, 
  disabled = false 
}: NoiseControlPanelProps) {
  const [T1, setT1] = useState<number>(initialParams.T1);
  const [T2, setT2] = useState<number>(initialParams.T2);
  const [depolarizingRate, setDepolarizingRate] = useState<number>(initialParams.depolarizingRate);
  const [readoutError, setReadoutError] = useState<number>(initialParams.readoutError);
  const [warnings, setWarnings] = useState<string[]>([]);

  // Validate and update warnings
  useEffect(() => {
    const newWarnings: string[] = [];

    // Check T2 <= 2*T1 constraint
    if (T2 > 2 * T1) {
      newWarnings.push(`T₂ (${T2.toFixed(1)} μs) exceeds 2×T₁ (${(2 * T1).toFixed(1)} μs). This violates quantum mechanical constraints.`);
    }

    // Check for unphysical depolarizing rate
    if (depolarizingRate >= WARNING_THRESHOLDS.depolarizingRate) {
      newWarnings.push(`Depolarizing rate (${(depolarizingRate * 100).toFixed(1)}%) is at or above 10%. This is an unphysical regime for this simplified model.`);
    }

    setWarnings(newWarnings);
  }, [T1, T2, depolarizingRate]);

  // Notify parent of parameter changes with validation
  useEffect(() => {
    // Clamp values to valid ranges
    const clampedT1 = Math.max(PARAM_RANGES.T1.min, Math.min(PARAM_RANGES.T1.max, T1));
    const clampedT2 = Math.max(PARAM_RANGES.T2.min, Math.min(PARAM_RANGES.T2.max, Math.min(T2, 2 * clampedT1)));
    const clampedDepolarizingRate = Math.max(PARAM_RANGES.depolarizingRate.min, Math.min(PARAM_RANGES.depolarizingRate.max, depolarizingRate));
    const clampedReadoutError = Math.max(PARAM_RANGES.readoutError.min, Math.min(PARAM_RANGES.readoutError.max, readoutError));

    onChange({
      T1: clampedT1,
      T2: clampedT2,
      depolarizingRate: clampedDepolarizingRate,
      readoutError: clampedReadoutError,
    });
  }, [T1, T2, depolarizingRate, readoutError, onChange]);

  const handleT1Change = (value: number) => {
    const clampedValue = Math.max(PARAM_RANGES.T1.min, Math.min(PARAM_RANGES.T1.max, value));
    setT1(clampedValue);
    
    // Automatically adjust T2 if it violates the constraint
    if (T2 > 2 * clampedValue) {
      setT2(2 * clampedValue);
    }
  };

  const handleT2Change = (value: number) => {
    const clampedValue = Math.max(PARAM_RANGES.T2.min, Math.min(PARAM_RANGES.T2.max, value));
    
    // Enforce T2 <= 2*T1 constraint
    const maxT2 = 2 * T1;
    const constrainedValue = Math.min(clampedValue, maxT2);
    
    setT2(constrainedValue);
  };

  const handleDepolarizingRateChange = (value: number) => {
    const clampedValue = Math.max(PARAM_RANGES.depolarizingRate.min, Math.min(PARAM_RANGES.depolarizingRate.max, value));
    setDepolarizingRate(clampedValue);
  };

  const handleReadoutErrorChange = (value: number) => {
    const clampedValue = Math.max(PARAM_RANGES.readoutError.min, Math.min(PARAM_RANGES.readoutError.max, value));
    setReadoutError(clampedValue);
  };

  return (
    <div className={styles.container}>
      <h3 className={styles.title}>Noise Parameters</h3>

      {/* Warnings Section */}
      {warnings.length > 0 && (
        <div className={styles.warningsContainer}>
          {warnings.map((warning, index) => (
            <div key={index} className={styles.warning}>
              <span className={styles.warningIcon}>⚠️</span>
              <span className={styles.warningText}>{warning}</span>
            </div>
          ))}
        </div>
      )}

      {/* T1 Relaxation Time */}
      <div className={styles.parameterGroup}>
        <Tooltip
          content={
            <div>
              <strong>T₁ Relaxation Time</strong>
              <p>
                T₁ represents the <em>energy decay</em> time constant. It measures how quickly an excited quantum state <code>|1⟩</code> loses energy and returns to the ground state <code>|0⟩</code>.
              </p>
              <p>
                <strong>Physical meaning:</strong> If a qubit starts in state <code>|1⟩</code>, after time T₁, approximately 63% of the population will have decayed to <code>|0⟩</code>.
              </p>
              <p>
                <strong>Effect:</strong> Shorter T₁ → faster energy loss → qubit quickly collapses to ground state.
              </p>
            </div>
          }
          position="right"
          maxWidth={350}
        >
          <div className={styles.parameterHeader}>
            <span className={styles.parameterName}>T₁ Relaxation Time</span>
            <div className={styles.inlineControls}>
              <button
                className={styles.decrementButton}
                onClick={() => handleT1Change(T1 - 50)}
                disabled={disabled || T1 <= PARAM_RANGES.T1.min}
                aria-label="Decrease T1"
                title="Decrease T1 by 50 μs"
              >
                −
              </button>
              <span className={styles.parameterValue}>{T1.toFixed(1)} μs</span>
              <button
                className={styles.incrementButton}
                onClick={() => handleT1Change(T1 + 50)}
                disabled={disabled || T1 >= PARAM_RANGES.T1.max}
                aria-label="Increase T1"
                title="Increase T1 by 50 μs"
              >
                +
              </button>
            </div>
          </div>
        </Tooltip>
        <input
          id="t1-slider"
          type="range"
          min="1"
          max="1000"
          step="1"
          value={T1}
          onChange={(e) => handleT1Change(parseFloat(e.target.value))}
          disabled={disabled}
          className={styles.slider}
          aria-label="T1 relaxation time slider"
        />
        <div className={styles.sliderTicks}>
          <span>1 μs</span>
          <span>500 μs</span>
          <span>1 ms</span>
        </div>
      </div>

      {/* T2 Dephasing Time */}
      <div className={styles.parameterGroup}>
        <Tooltip
          content={
            <div>
              <strong>T₂ Dephasing Time</strong>
              <p>
                T₂ represents the <em>phase coherence</em> time constant. It measures how quickly a quantum superposition loses its phase relationship, causing the state to lose its "quantumness."
              </p>
              <p>
                <strong>Physical meaning:</strong> T₂ determines how long a qubit can maintain superposition states like <code>|+⟩ = (|0⟩ + |1⟩)/√2</code> before dephasing destroys the coherence.
              </p>
              <p>
                <strong>Effect:</strong> Shorter T₂ → faster phase randomization → superposition quickly becomes a classical mixture.
              </p>
              <p>
                <strong>Constraint:</strong> Quantum mechanics requires T₂ ≤ 2×T₁ because energy decay also causes dephasing.
              </p>
            </div>
          }
          position="right"
          maxWidth={350}
        >
          <div className={styles.parameterHeader}>
            <span className={styles.parameterName}>T₂ Dephasing Time</span>
            <div className={styles.inlineControls}>
              <button
                className={styles.decrementButton}
                onClick={() => handleT2Change(T2 - 50)}
                disabled={disabled || T2 <= PARAM_RANGES.T2.min}
                aria-label="Decrease T2"
                title="Decrease T2 by 50 μs"
              >
                −
              </button>
              <span className={styles.parameterValue}>{T2.toFixed(1)} μs</span>
              <button
                className={styles.incrementButton}
                onClick={() => handleT2Change(T2 + 50)}
                disabled={disabled || T2 >= Math.min(PARAM_RANGES.T2.max, 2 * T1)}
                aria-label="Increase T2"
                title="Increase T2 by 50 μs"
              >
                +
              </button>
            </div>
          </div>
        </Tooltip>
        <input
          id="t2-slider"
          type="range"
          min="0.5"
          max="1000"
          step="0.5"
          value={T2}
          onChange={(e) => handleT2Change(parseFloat(e.target.value))}
          disabled={disabled}
          className={styles.slider}
          aria-label="T2 dephasing time slider"
        />
        <div className={styles.sliderTicks}>
          <span>0.5 μs</span>
          <span>500 μs</span>
          <span>1 ms</span>
        </div>
      </div>

      {/* Depolarizing Noise Rate */}
      <div className={styles.parameterGroup}>
        <Tooltip
          content={
            <div>
              <strong>Depolarizing Noise Rate</strong>
              <p>
                Depolarizing noise represents <em>random quantum errors</em> that can flip the qubit state or change its phase unpredictably.
              </p>
              <p>
                <strong>Physical meaning:</strong> At each time step, there's a probability (the depolarizing rate) that a random Pauli operator (X, Y, or Z) is applied to the qubit, causing bit flips, phase flips, or both.
              </p>
              <p>
                <strong>Effect:</strong> Higher rate → more frequent random errors → state becomes increasingly mixed and unpredictable.
              </p>
              <p>
                <strong>Real-world analogy:</strong> Like cosmic rays randomly hitting your quantum computer and causing errors.
              </p>
            </div>
          }
          position="right"
          maxWidth={350}
        >
          <div className={styles.parameterHeader}>
            <span className={styles.parameterName}>Depolarizing Rate</span>
            <div className={styles.inlineControls}>
              <button
                className={styles.decrementButton}
                onClick={() => handleDepolarizingRateChange(depolarizingRate - 0.01)}
                disabled={disabled || depolarizingRate <= PARAM_RANGES.depolarizingRate.min}
                aria-label="Decrease depolarizing rate"
                title="Decrease by 1%"
              >
                −
              </button>
              <span className={styles.parameterValue}>{(depolarizingRate * 100).toFixed(2)}%</span>
              <button
                className={styles.incrementButton}
                onClick={() => handleDepolarizingRateChange(depolarizingRate + 0.01)}
                disabled={disabled || depolarizingRate >= PARAM_RANGES.depolarizingRate.max}
                aria-label="Increase depolarizing rate"
                title="Increase by 1%"
              >
                +
              </button>
            </div>
          </div>
        </Tooltip>
        <input
          id="depolarizing-slider"
          type="range"
          min="0"
          max="0.1"
          step="0.001"
          value={depolarizingRate}
          onChange={(e) => handleDepolarizingRateChange(parseFloat(e.target.value))}
          disabled={disabled}
          className={styles.slider}
          aria-label="Depolarizing noise rate slider"
        />
        <div className={styles.sliderTicks}>
          <span>0%</span>
          <span>5%</span>
          <span>10%</span>
        </div>
      </div>

      {/* Readout Error */}
      <div className={styles.parameterGroup}>
        <Tooltip
          content={
            <div>
              <strong>Readout Error</strong>
              <p>
                Readout error represents <em>measurement inaccuracy</em> - the probability that when you measure the qubit, you get the wrong answer.
              </p>
              <p>
                <strong>Physical meaning:</strong> Even if the qubit is in state <code>|0⟩</code>, the measurement device might incorrectly report <code>|1⟩</code> (and vice versa) with probability equal to the readout error.
              </p>
              <p>
                <strong>Effect:</strong> Higher error → less reliable measurements → harder to determine the true quantum state.
              </p>
              <p>
                <strong>Important:</strong> This is a measurement problem, not a state problem. The quantum state itself is correct, but our ability to read it is imperfect.
              </p>
            </div>
          }
          position="right"
          maxWidth={350}
        >
          <div className={styles.parameterHeader}>
            <span className={styles.parameterName}>Readout Error</span>
            <div className={styles.inlineControls}>
              <button
                className={styles.decrementButton}
                onClick={() => handleReadoutErrorChange(readoutError - 0.02)}
                disabled={disabled || readoutError <= PARAM_RANGES.readoutError.min}
                aria-label="Decrease readout error"
                title="Decrease by 2%"
              >
                −
              </button>
              <span className={styles.parameterValue}>{(readoutError * 100).toFixed(2)}%</span>
              <button
                className={styles.incrementButton}
                onClick={() => handleReadoutErrorChange(readoutError + 0.02)}
                disabled={disabled || readoutError >= PARAM_RANGES.readoutError.max}
                aria-label="Increase readout error"
                title="Increase by 2%"
              >
                +
              </button>
            </div>
          </div>
        </Tooltip>
        <input
          id="readout-slider"
          type="range"
          min="0"
          max="0.2"
          step="0.001"
          value={readoutError}
          onChange={(e) => handleReadoutErrorChange(parseFloat(e.target.value))}
          disabled={disabled}
          className={styles.slider}
          aria-label="Readout error probability slider"
        />
        <div className={styles.sliderTicks}>
          <span>0%</span>
          <span>10%</span>
          <span>20%</span>
        </div>
      </div>

      {/* Educational Information Panel */}
      <InfoPanel title="Understanding T₁ and T₂" defaultExpanded={false}>
        <p>
          <strong>T₁ (Energy Relaxation)</strong> and <strong>T₂ (Phase Coherence)</strong> are the two fundamental time scales that determine how long quantum information survives.
        </p>
        
        <p>
          <strong>The Relationship:</strong>
        </p>
        <ul>
          <li>
            <strong>T₁</strong> measures how long it takes for an excited state <code>|1⟩</code> to decay to the ground state <code>|0⟩</code> through energy loss.
          </li>
          <li>
            <strong>T₂</strong> measures how long a superposition state maintains its phase coherence before becoming a classical mixture.
          </li>
          <li>
            <em>Key constraint:</em> T₂ ≤ 2×T₁ always, because energy decay (T₁) also causes dephasing.
          </li>
        </ul>

        <p>
          <strong>Overall Coherence Time:</strong>
        </p>
        <p>
          The effective coherence time is determined by whichever is shorter. If T₂ ≈ T₁, then pure dephasing (phase noise without energy loss) is the dominant effect. If T₂ ≈ 2×T₁, then energy relaxation is the main source of decoherence.
        </p>

        <p>
          <strong>Why Quantum States Are Fragile:</strong>
        </p>
        <p>
          Unlike classical bits that are stable in states 0 or 1, quantum states exist in superposition and are extremely sensitive to environmental interactions. Any coupling to the environment causes decoherence, destroying the quantum information. This is why quantum computers require extreme isolation (ultra-cold temperatures, vacuum chambers, electromagnetic shielding).
        </p>
      </InfoPanel>
    </div>
  );
}
