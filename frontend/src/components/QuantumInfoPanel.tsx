/**
 * QuantumInfoPanel Component
 * 
 * Comprehensive information panel with:
 * - Basic quantum mechanics equations
 * - Advanced physics formulas
 * - Q-FRAG accuracy and limitations
 * - Production simulator recommendations
 */

import React, { useState } from 'react';
import styles from './AccuracyInfoPanel.module.css';

interface QuantumInfoPanelProps {
  isOpen: boolean;
  onClose: () => void;
}

const QuantumInfoPanel: React.FC<QuantumInfoPanelProps> = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState<'basic' | 'advanced' | 'accuracy' | 'tools'>('basic');

  if (!isOpen) return null;

  return (
    <div className={styles.overlay} onClick={onClose}>
      <div className={styles.panel} onClick={(e) => e.stopPropagation()}>
        <div className={styles.header}>
          <h2>Q-FRAG Information</h2>
          <button className={styles.closeButton} onClick={onClose} aria-label="Close">
            ×
          </button>
        </div>

        <div className={styles.tabs}>
          <button
            className={`${styles.tab} ${activeTab === 'basic' ? styles.activeTab : ''}`}
            onClick={() => setActiveTab('basic')}
          >
            Basic Equations
          </button>
          <button
            className={`${styles.tab} ${activeTab === 'advanced' ? styles.activeTab : ''}`}
            onClick={() => setActiveTab('advanced')}
          >
            Advanced Physics
          </button>
          <button
            className={`${styles.tab} ${activeTab === 'accuracy' ? styles.activeTab : ''}`}
            onClick={() => setActiveTab('accuracy')}
          >
            Accuracy & Limits
          </button>
          <button
            className={`${styles.tab} ${activeTab === 'tools' ? styles.activeTab : ''}`}
            onClick={() => setActiveTab('tools')}
          >
            Production Tools
          </button>
        </div>

        <div className={styles.content}>
          {activeTab === 'basic' && (
            <div className={styles.section}>
              <h3>Basic Quantum Mechanics</h3>
              
              <div className={styles.equationBox}>
                <h4>1. Quantum State Representation</h4>
                <p className={styles.equation}>
                  |ψ⟩ = α|0⟩ + β|1⟩
                </p>
                <p className={styles.explanation}>
                  A qubit is a superposition of basis states |0⟩ and |1⟩ with complex amplitudes α and β.
                </p>
                <ul className={styles.details}>
                  <li><strong>α</strong> = amplitude for state |0⟩ (complex number)</li>
                  <li><strong>β</strong> = amplitude for state |1⟩ (complex number)</li>
                  <li><strong>Normalization:</strong> |α|² + |β|² = 1</li>
                </ul>
              </div>

              <div className={styles.equationBox}>
                <h4>2. Measurement Probabilities</h4>
                <p className={styles.equation}>
                  P(0) = |α|²
                </p>
                <p className={styles.equation}>
                  P(1) = |β|²
                </p>
                <p className={styles.explanation}>
                  The Born rule: probability of measuring outcome is the squared magnitude of its amplitude.
                </p>
                <ul className={styles.details}>
                  <li>Measurement collapses superposition to definite state</li>
                  <li>Probabilities always sum to 1: P(0) + P(1) = 1</li>
                  <li>Cannot predict individual outcome, only probabilities</li>
                </ul>
              </div>

              <div className={styles.equationBox}>
                <h4>3. Bloch Sphere Coordinates</h4>
                <p className={styles.equation}>
                  x = 2 Re(α*β)
                </p>
                <p className={styles.equation}>
                  y = 2 Im(α*β)
                </p>
                <p className={styles.equation}>
                  z = |α|² - |β|²
                </p>
                <p className={styles.explanation}>
                  Any single-qubit state maps to a point on the Bloch sphere (unit sphere in 3D).
                </p>
                <ul className={styles.details}>
                  <li><strong>North pole (0,0,1):</strong> |0⟩ state</li>
                  <li><strong>South pole (0,0,-1):</strong> |1⟩ state</li>
                  <li><strong>Equator:</strong> Equal superposition states</li>
                  <li><strong>Interior points:</strong> Mixed (decoherent) states</li>
                </ul>
              </div>

              <div className={styles.equationBox}>
                <h4>4. Common Quantum States</h4>
                <div className={styles.stateGrid}>
                  <div className={styles.stateItem}>
                    <p className={styles.equation}>|0⟩ = (1, 0)</p>
                    <p className={styles.stateDesc}>Ground state</p>
                  </div>
                  <div className={styles.stateItem}>
                    <p className={styles.equation}>|1⟩ = (0, 1)</p>
                    <p className={styles.stateDesc}>Excited state</p>
                  </div>
                  <div className={styles.stateItem}>
                    <p className={styles.equation}>|+⟩ = (|0⟩ + |1⟩)/√2</p>
                    <p className={styles.stateDesc}>Plus state</p>
                  </div>
                  <div className={styles.stateItem}>
                    <p className={styles.equation}>|−⟩ = (|0⟩ − |1⟩)/√2</p>
                    <p className={styles.stateDesc}>Minus state</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'advanced' && (
            <div className={styles.section}>
              <h3>Advanced Quantum Physics</h3>
              
              <div className={styles.equationBox}>
                <h4>1. T₁ Relaxation (Energy Decay)</h4>
                <p className={styles.equation}>
                  P(t) = P(0) e^(-t/T₁)
                </p>
                <p className={styles.explanation}>
                  Population of excited state |1⟩ decays exponentially with time constant T₁.
                </p>
                <ul className={styles.details}>
                  <li><strong>Physical process:</strong> Energy loss to environment</li>
                  <li><strong>Effect:</strong> |1⟩ → |0⟩ transition</li>
                  <li><strong>Time scale:</strong> After time T₁, ~63% has decayed</li>
                  <li><strong>Typical values:</strong> 10-100 μs for superconducting qubits</li>
                </ul>
                <p className={styles.equation}>
                  Decay probability per step: P_decay = 1 - e^(-dt/T₁)
                </p>
              </div>

              <div className={styles.equationBox}>
                <h4>2. T₂ Dephasing (Phase Coherence Loss)</h4>
                <p className={styles.equation}>
                  Coherence(t) = Coherence(0) × e^(-t/T₂)
                </p>
                <p className={styles.explanation}>
                  Off-diagonal density matrix elements decay exponentially with time constant T₂.
                </p>
                <ul className={styles.details}>
                  <li><strong>Physical process:</strong> Random phase fluctuations</li>
                  <li><strong>Effect:</strong> Superposition → classical mixture</li>
                  <li><strong>Constraint:</strong> T₂ ≤ 2×T₁ (quantum mechanics requirement)</li>
                  <li><strong>Relationship:</strong> 1/T₂ = 1/(2T₁) + 1/T_φ</li>
                </ul>
                <p className={styles.equation}>
                  T_φ = pure dephasing time (must be positive)
                </p>
              </div>

              <div className={styles.equationBox}>
                <h4>3. Depolarizing Channel</h4>
                <p className={styles.equation}>
                  ρ → (1-p)ρ + p/3(XρX + YρY + ZρZ)
                </p>
                <p className={styles.explanation}>
                  Random Pauli errors applied with probability p per time step.
                </p>
                <ul className={styles.details}>
                  <li><strong>X (bit flip):</strong> |0⟩ ↔ |1⟩</li>
                  <li><strong>Y (bit+phase flip):</strong> |0⟩ → i|1⟩, |1⟩ → -i|0⟩</li>
                  <li><strong>Z (phase flip):</strong> |1⟩ → -|1⟩</li>
                  <li><strong>Effect:</strong> State becomes maximally mixed</li>
                </ul>
              </div>

              <div className={styles.equationBox}>
                <h4>4. Readout Error Model</h4>
                <p className={styles.equation}>
                  P(report 1 | actual 0) = ε
                </p>
                <p className={styles.equation}>
                  P(report 0 | actual 1) = ε
                </p>
                <p className={styles.explanation}>
                  Measurement device incorrectly reports qubit state with probability ε.
                </p>
                <ul className={styles.details}>
                  <li><strong>ε</strong> = readout error probability</li>
                  <li><strong>Note:</strong> Does not affect quantum state, only measurement</li>
                  <li><strong>Typical values:</strong> 1-5% for superconducting qubits</li>
                </ul>
              </div>

              <div className={styles.equationBox}>
                <h4>5. Lindblad Master Equation (Exact Evolution)</h4>
                <p className={styles.equation}>
                  dρ/dt = -i[H, ρ] + Σᵢ(LᵢρLᵢ† - ½{'{'}Lᵢ†Lᵢ, ρ{'}'})
                </p>
                <p className={styles.explanation}>
                  Exact equation governing open quantum system evolution.
                </p>
                <ul className={styles.details}>
                  <li><strong>H:</strong> System Hamiltonian (energy operator)</li>
                  <li><strong>Lᵢ:</strong> Lindblad operators (noise channels)</li>
                  <li><strong>ρ:</strong> Density matrix (complete state description)</li>
                  <li><strong>Q-FRAG approximation:</strong> Sequential discrete noise application</li>
                </ul>
              </div>

              <div className={styles.equationBox}>
                <h4>6. Density Matrix Formalism</h4>
                <p className={styles.equation}>
                  ρ = |ψ⟩⟨ψ| (pure state)
                </p>
                <p className={styles.equation}>
                  ρ = Σᵢ pᵢ|ψᵢ⟩⟨ψᵢ| (mixed state)
                </p>
                <p className={styles.explanation}>
                  Density matrices describe both pure and mixed quantum states.
                </p>
                <ul className={styles.details}>
                  <li><strong>Pure state:</strong> Tr(ρ²) = 1</li>
                  <li><strong>Mixed state:</strong> Tr(ρ²) &lt; 1</li>
                  <li><strong>Coherence metric:</strong> Related to purity</li>
                  <li><strong>Q-FRAG:</strong> Uses state vector + coherence instead of full ρ</li>
                </ul>
              </div>
            </div>
          )}

          {activeTab === 'accuracy' && (
            <div className={styles.section}>
              <h3>Q-FRAG Accuracy & Limitations</h3>
              
              <div className={styles.infoBox}>
                <h4>Educational vs Research Simulator</h4>
                <p>
                  Q-FRAG is an <strong>educational quantum simulator</strong> designed for learning and
                  exploration. We prioritize real-time performance and intuitive understanding over
                  computational precision.
                </p>
              </div>

              <div className={styles.infoBox}>
                <h4>What We Simplified</h4>
                <ul>
                  <li>
                    <strong>State Representation:</strong> State vector + coherence metric instead of
                    full density matrices
                  </li>
                  <li>
                    <strong>Time Evolution:</strong> Discrete time steps (0.1 μs) instead of continuous
                    integration
                  </li>
                  <li>
                    <strong>Noise Models:</strong> Sequential rule-based approximations instead of
                    solving the Lindblad master equation
                  </li>
                  <li>
                    <strong>Computation:</strong> Probabilistic sampling instead of exact quantum
                    channel calculations
                  </li>
                </ul>
              </div>

              <div className={styles.limitationBox}>
                <h4>⚠️ When Q-FRAG Breaks Down</h4>
                <ul>
                  <li><strong>Strong noise:</strong> Depolarizing rate &gt; 10% per step</li>
                  <li><strong>Ultra-short times:</strong> Time scales &lt; 0.01 μs</li>
                  <li><strong>Multi-qubit systems:</strong> Need entanglement or two-qubit gates</li>
                  <li><strong>Non-Markovian dynamics:</strong> Memory effects or correlated noise</li>
                  <li><strong>Quantitative predictions:</strong> Need precise numerical results</li>
                </ul>
              </div>

              <div className={styles.accuracyNote}>
                <p>
                  <strong>Accuracy Estimate:</strong> Q-FRAG provides ~1-5% error in the weak noise
                  regime. Production simulators achieve machine precision (~10<sup>-15</sup>).
                </p>
              </div>

              <div className={styles.useCaseBox}>
                <div className={styles.goodUse}>
                  <h4>✓ Use Q-FRAG For:</h4>
                  <ul>
                    <li>Learning quantum mechanics basics</li>
                    <li>Understanding decoherence concepts</li>
                    <li>Visualizing Bloch sphere dynamics</li>
                    <li>Classroom demonstrations</li>
                    <li>Building intuition</li>
                  </ul>
                </div>
                <div className={styles.badUse}>
                  <h4>✗ Don't Use Q-FRAG For:</h4>
                  <ul>
                    <li>Quantum algorithm development</li>
                    <li>Research publications</li>
                    <li>Hardware calibration</li>
                    <li>Multi-qubit circuits</li>
                    <li>Precise error rate analysis</li>
                  </ul>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'tools' && (
            <div className={styles.section}>
              <h3>Production-Grade Simulators</h3>
              
              <div className={styles.simulatorCard}>
                <h4>Qiskit Aer (IBM Quantum)</h4>
                <p className={styles.purpose}>
                  <strong>Purpose:</strong> Quantum circuit simulation for algorithm development
                </p>
                <p>
                  <strong>Accuracy:</strong> Exact quantum channel calculations with full density
                  matrices
                </p>
                <p>
                  <strong>Scale:</strong> Up to ~30 qubits on high-end hardware
                </p>
                <a
                  href="https://qiskit.org/ecosystem/aer/"
                  target="_blank"
                  rel="noopener noreferrer"
                  className={styles.link}
                >
                  Learn more about Qiskit Aer →
                </a>
              </div>

              <div className={styles.simulatorCard}>
                <h4>QuTiP (Quantum Toolbox in Python)</h4>
                <p className={styles.purpose}>
                  <strong>Purpose:</strong> Open quantum systems research
                </p>
                <p>
                  <strong>Accuracy:</strong> Numerically solves Lindblad master equation
                </p>
                <p>
                  <strong>Scale:</strong> Arbitrary Hamiltonians, time-dependent noise
                </p>
                <a
                  href="https://qutip.org/"
                  target="_blank"
                  rel="noopener noreferrer"
                  className={styles.link}
                >
                  Learn more about QuTiP →
                </a>
              </div>

              <div className={styles.simulatorCard}>
                <h4>Cirq (Google Quantum AI)</h4>
                <p className={styles.purpose}>
                  <strong>Purpose:</strong> Quantum circuit design and simulation
                </p>
                <p>
                  <strong>Accuracy:</strong> Exact state vector and density matrix simulation
                </p>
                <p>
                  <strong>Scale:</strong> Optimized for Google's quantum processors
                </p>
                <a
                  href="https://quantumai.google/cirq"
                  target="_blank"
                  rel="noopener noreferrer"
                  className={styles.link}
                >
                  Learn more about Cirq →
                </a>
              </div>

              <div className={styles.transitionPath}>
                <h4>Recommended Learning Path</h4>
                <ol>
                  <li>
                    <strong>Start with Q-FRAG</strong> (you are here!) - Build intuition about quantum
                    fragility
                  </li>
                  <li>
                    <strong>Move to Qiskit Tutorials</strong> - Learn quantum circuits and implement
                    simple algorithms
                  </li>
                  <li>
                    <strong>Explore Advanced Topics</strong> - QuTiP for open systems, error
                    correction, NISQ optimization
                  </li>
                </ol>
              </div>
            </div>
          )}
        </div>

        <div className={styles.footer}>
          <p>
            <strong>Key Takeaway:</strong> Q-FRAG is your entry point to quantum computing. Use it to
            build intuition, then transition to production-grade simulators for research and development.
          </p>
        </div>
      </div>
    </div>
  );
};

export default QuantumInfoPanel;
