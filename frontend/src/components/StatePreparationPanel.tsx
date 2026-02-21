/**
 * StatePreparationPanel Component
 * Feature: quantum-fragility-simulator
 * 
 * Provides UI controls for preparing different quantum states:
 * - Computational basis states: |0⟩, |1⟩
 * - Superposition states: |+⟩, |−⟩
 * - Custom states with theta and phi parameters
 * 
 * Validates: Requirements 4.1, 4.2, 4.3, 4.5
 */

import { useState } from 'react';
import type { StateType, CustomStateParams } from '../types';
import styles from './StatePreparationPanel.module.css';

interface StatePreparationPanelProps {
  onStateSelect: (stateType: StateType, customParams?: CustomStateParams) => void;
  disabled?: boolean;
}

/**
 * Format quantum state in bra-ket notation
 */
function formatBraKetNotation(stateType: StateType, customParams?: CustomStateParams): string {
  switch (stateType) {
    case '|0>':
      return '|0⟩';
    case '|1>':
      return '|1⟩';
    case '|+>':
      return '|+⟩ = (|0⟩ + |1⟩)/√2';
    case '|->':
      return '|−⟩ = (|0⟩ − |1⟩)/√2';
    case 'custom':
      if (customParams) {
        const { theta, phi } = customParams;
        const alpha = Math.cos(theta / 2);
        const betaReal = Math.sin(theta / 2) * Math.cos(phi);
        const betaImag = Math.sin(theta / 2) * Math.sin(phi);
        
        // Format complex numbers nicely
        const alphaStr = alpha.toFixed(3);
        let betaStr = '';
        
        if (Math.abs(betaImag) < 0.001) {
          // Real only
          betaStr = betaReal.toFixed(3);
        } else if (Math.abs(betaReal) < 0.001) {
          // Imaginary only
          betaStr = `${betaImag.toFixed(3)}i`;
        } else {
          // Complex
          const sign = betaImag >= 0 ? '+' : '';
          betaStr = `${betaReal.toFixed(3)}${sign}${betaImag.toFixed(3)}i`;
        }
        
        return `|ψ⟩ = ${alphaStr}|0⟩ + (${betaStr})|1⟩`;
      }
      return '|ψ⟩ = α|0⟩ + β|1⟩';
    default:
      return '';
  }
}

export function StatePreparationPanel({ onStateSelect, disabled = false }: StatePreparationPanelProps) {
  const [selectedState, setSelectedState] = useState<StateType>('|0>');
  const [theta, setTheta] = useState<number>(Math.PI / 2); // Default to equator
  const [phi, setPhi] = useState<number>(0); // Default azimuthal angle
  const [showCustom, setShowCustom] = useState<boolean>(false);

  const handleStateButtonClick = (stateType: StateType) => {
    setSelectedState(stateType);
    setShowCustom(false);
    onStateSelect(stateType);
  };

  const handleCustomStateClick = () => {
    setSelectedState('custom');
    setShowCustom(true);
    onStateSelect('custom', { theta, phi });
  };

  const handleThetaChange = (value: number) => {
    setTheta(value);
    if (showCustom) {
      onStateSelect('custom', { theta: value, phi });
    }
  };

  const handlePhiChange = (value: number) => {
    setPhi(value);
    if (showCustom) {
      onStateSelect('custom', { theta, phi: value });
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.stateButtons}>
        <button
          className={`${styles.stateButton} ${selectedState === '|0>' ? styles.active : ''}`}
          onClick={() => handleStateButtonClick('|0>')}
          disabled={disabled}
          title="Ground state - qubit in state 0"
        >
          |0⟩
        </button>
        
        <button
          className={`${styles.stateButton} ${selectedState === '|1>' ? styles.active : ''}`}
          onClick={() => handleStateButtonClick('|1>')}
          disabled={disabled}
          title="Excited state - qubit in state 1"
        >
          |1⟩
        </button>
        
        <button
          className={`${styles.stateButton} ${selectedState === '|+>' ? styles.active : ''}`}
          onClick={() => handleStateButtonClick('|+>')}
          disabled={disabled}
          title="Plus state - equal superposition with positive phase"
        >
          |+⟩
        </button>
        
        <button
          className={`${styles.stateButton} ${selectedState === '|->' ? styles.active : ''}`}
          onClick={() => handleStateButtonClick('|->')}
          disabled={disabled}
          title="Minus state - equal superposition with negative phase"
        >
          |−⟩
        </button>
        
        <button
          className={`${styles.stateButton} ${styles.customButton} ${selectedState === 'custom' ? styles.active : ''}`}
          onClick={handleCustomStateClick}
          disabled={disabled}
          title="Custom state - define your own quantum state"
        >
          Custom
        </button>
      </div>

      {showCustom && (
        <div className={styles.customControls}>
          <div className={styles.sliderGroup}>
            <label htmlFor="theta-slider" className={styles.sliderLabel}>
              θ (theta): {theta.toFixed(3)} rad
              <span className={styles.sliderHint}>Polar angle [0, π]</span>
            </label>
            <input
              id="theta-slider"
              type="range"
              min="0"
              max={Math.PI}
              step="0.01"
              value={theta}
              onChange={(e) => handleThetaChange(parseFloat(e.target.value))}
              disabled={disabled}
              className={styles.slider}
            />
            <div className={styles.sliderTicks}>
              <span>0</span>
              <span>π/2</span>
              <span>π</span>
            </div>
          </div>

          <div className={styles.sliderGroup}>
            <label htmlFor="phi-slider" className={styles.sliderLabel}>
              φ (phi): {phi.toFixed(3)} rad
              <span className={styles.sliderHint}>Azimuthal angle [0, 2π]</span>
            </label>
            <input
              id="phi-slider"
              type="range"
              min="0"
              max={2 * Math.PI}
              step="0.01"
              value={phi}
              onChange={(e) => handlePhiChange(parseFloat(e.target.value))}
              disabled={disabled}
              className={styles.slider}
            />
            <div className={styles.sliderTicks}>
              <span>0</span>
              <span>π</span>
              <span>2π</span>
            </div>
          </div>
        </div>
      )}

      <div className={styles.stateDisplay}>
        <div className={styles.stateDisplayLabel}>Current State:</div>
        <div className={styles.stateDisplayValue}>
          {formatBraKetNotation(selectedState, showCustom ? { theta, phi } : undefined)}
        </div>
      </div>
    </div>
  );
}
