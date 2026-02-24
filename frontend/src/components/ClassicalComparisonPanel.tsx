/**
 * ClassicalComparisonPanel Component
 * Feature: quantum-fragility-simulator
 * 
 * Displays side-by-side comparison of classical bit and quantum state behavior
 * to demonstrate the fundamental difference in stability under noise.
 * 
 * Classical bits remain stable (discrete 0 or 1) under noise conditions,
 * while quantum states degrade and lose coherence.
 * 
 * Validates: Requirements 8.1, 8.2, 8.3
 */

import { useMemo } from 'react';
import type { QuantumState } from '../types';
import styles from './ClassicalComparisonPanel.module.css';

interface ClassicalComparisonPanelProps {
  quantumState: QuantumState;
  enabled?: boolean;
}

/**
 * Determine the classical bit value based on quantum state
 * Classical bit is determined by which basis state has higher probability
 */
function getClassicalBit(state: QuantumState): 0 | 1 {
  const prob0 = state.alpha.real ** 2 + state.alpha.imag ** 2;
  const prob1 = state.beta.real ** 2 + state.beta.imag ** 2;
  return prob1 > prob0 ? 1 : 0;
}

/**
 * Check if quantum state is in superposition
 */
function isInSuperposition(state: QuantumState): boolean {
  const prob0 = state.alpha.real ** 2 + state.alpha.imag ** 2;
  const prob1 = state.beta.real ** 2 + state.beta.imag ** 2;
  // Consider superposition if both probabilities are significant (> 1%)
  return prob0 > 0.01 && prob1 > 0.01;
}

export function ClassicalComparisonPanel({ 
  quantumState, 
  enabled = true 
}: ClassicalComparisonPanelProps) {
  // Determine classical bit value
  const classicalBit = useMemo(() => getClassicalBit(quantumState), [quantumState]);
  
  // Check if quantum state is in superposition
  const inSuperposition = useMemo(() => isInSuperposition(quantumState), [quantumState]);
  
  // Calculate Bloch coordinates for mini visualization
  const blochCoords = useMemo(() => {
    const alpha = quantumState.alpha;
    const beta = quantumState.beta;
    const x = 2 * (alpha.real * beta.real + alpha.imag * beta.imag);
    const y = 2 * (alpha.imag * beta.real - alpha.real * beta.imag);
    const z = alpha.real * alpha.real + alpha.imag * alpha.imag - 
              beta.real * beta.real - beta.imag * beta.imag;
    return { x, y, z };
  }, [quantumState]);

  if (!enabled) {
    return null;
  }

  return (
    <div className={styles.container}>
      <h3 className={styles.title}>⚛️ Classical vs Quantum</h3>
      
      <div className={styles.comparisonGrid}>
        {/* Classical Bit Display */}
        <div className={styles.classicalSection}>
          <h4 className={styles.sectionTitle}>🔵 Classical Bit</h4>
          
          <div className={styles.bitDisplay}>
            <div className={styles.bitValue}>{classicalBit}</div>
            <div className={styles.bitLabel}>Discrete State</div>
          </div>

          <div className={styles.stabilityIndicator}>
            <div className={styles.stabilityIcon}>✓</div>
            <div className={styles.stabilityText}>
              <strong>Stable</strong>
              <p>Remains {classicalBit} under noise</p>
            </div>
          </div>

          <div className={styles.properties}>
            <div className={styles.propertyItem}>
              <span className={styles.propertyIcon}>⚫</span>
              <span>Two discrete states only</span>
            </div>
            <div className={styles.propertyItem}>
              <span className={styles.propertyIcon}>🛡️</span>
              <span>Noise resistant</span>
            </div>
            <div className={styles.propertyItem}>
              <span className={styles.propertyIcon}>❌</span>
              <span>No superposition</span>
            </div>
            <div className={styles.propertyItem}>
              <span className={styles.propertyIcon}>📊</span>
              <span>Deterministic measurement</span>
            </div>
          </div>
        </div>

        {/* Quantum State Display */}
        <div className={styles.quantumSection}>
          <h4 className={styles.sectionTitle}>🌀 Quantum State</h4>
          
          <div className={styles.stateDisplay}>
            <div className={styles.stateVisualization}>
              {/* Mini Bloch sphere representation */}
              <div className={styles.miniBloch}>
                <div className={styles.blochSphere}>
                  <div 
                    className={styles.statePoint}
                    style={{
                      opacity: quantumState.coherence,
                      transform: `scale(${0.5 + quantumState.coherence * 0.5})`,
                      background: quantumState.coherence > 0.7 
                        ? 'rgba(120, 255, 120, 1)' 
                        : quantumState.coherence > 0.3 
                        ? 'rgba(255, 200, 100, 1)' 
                        : 'rgba(255, 100, 100, 1)'
                    }}
                  />
                </div>
              </div>
              <div className={styles.stateLabel}>
                {inSuperposition ? '🌊 Superposition' : `📍 Basis State |${classicalBit}⟩`}
              </div>
              <div className={styles.stateCoords}>
                <div className={styles.coordItem}>
                  <span className={styles.coordLabel}>x:</span>
                  <span className={styles.coordValue}>{blochCoords.x.toFixed(3)}</span>
                </div>
                <div className={styles.coordItem}>
                  <span className={styles.coordLabel}>y:</span>
                  <span className={styles.coordValue}>{blochCoords.y.toFixed(3)}</span>
                </div>
                <div className={styles.coordItem}>
                  <span className={styles.coordLabel}>z:</span>
                  <span className={styles.coordValue}>{blochCoords.z.toFixed(3)}</span>
                </div>
              </div>
            </div>
          </div>

          <div className={styles.stabilityIndicator}>
            <div 
              className={styles.stabilityIcon}
              style={{ 
                opacity: quantumState.coherence,
                color: quantumState.coherence > 0.7 ? '#4ade80' : 
                       quantumState.coherence > 0.3 ? '#fbbf24' : '#ef4444'
              }}
            >
              {quantumState.coherence > 0.7 ? '✓' : 
               quantumState.coherence > 0.3 ? '⚠' : '✗'}
            </div>
            <div className={styles.stabilityText}>
              <strong>
                {quantumState.coherence > 0.7 ? 'Coherent' : 
                 quantumState.coherence > 0.3 ? 'Degrading' : 'Decoherent'}
              </strong>
              <p>Coherence: {(quantumState.coherence * 100).toFixed(1)}%</p>
            </div>
          </div>

          <div className={styles.properties}>
            <div className={styles.propertyItem}>
              <span className={styles.propertyIcon}>🌊</span>
              <span>Continuous state space</span>
            </div>
            <div className={styles.propertyItem}>
              <span className={styles.propertyIcon}>💨</span>
              <span>Fragile to noise</span>
            </div>
            <div className={styles.propertyItem}>
              <span className={styles.propertyIcon}>
                {inSuperposition ? '✓' : '❌'}
              </span>
              <span>
                {inSuperposition ? 'In superposition' : 'No superposition'}
              </span>
            </div>
            <div className={styles.propertyItem}>
              <span className={styles.propertyIcon}>🎲</span>
              <span>Probabilistic measurement</span>
            </div>
          </div>
        </div>
      </div>

      {/* Key Difference Explanation */}
      <div className={styles.explanationBox}>
        <h4 className={styles.explanationTitle}>💡 Why Quantum States Are Fragile</h4>
        <p className={styles.explanationText}>
          Classical bits occupy only two discrete states (0 or 1) and are inherently stable. 
          Quantum states exist in continuous superposition and are extremely sensitive to 
          environmental interactions. Any coupling to the environment causes <strong>decoherence</strong>, 
          destroying the quantum information. This fundamental fragility is why quantum 
          computers require extreme isolation (ultra-cold temperatures, vacuum chambers, 
          electromagnetic shielding).
        </p>
      </div>
    </div>
  );
}
