/**
 * AccuracyInfoPanel Component
 * 
 * Displays information about Q-FRAG's accuracy limitations and when to use
 * production-grade simulators. Helps users understand the educational vs
 * research use cases.
 * 
 * Requirements: 14.1, 14.2, 14.3, 14.4, 14.5
 */

import React, { useState } from 'react';
import styles from './AccuracyInfoPanel.module.css';

interface AccuracyInfoPanelProps {
  isOpen: boolean;
  onClose: () => void;
}

const AccuracyInfoPanel: React.FC<AccuracyInfoPanelProps> = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'limitations' | 'alternatives'>('overview');

  if (!isOpen) return null;

  return (
    <div className={styles.overlay} onClick={onClose}>
      <div className={styles.panel} onClick={(e) => e.stopPropagation()}>
        <div className={styles.header}>
          <h2>About Q-FRAG Accuracy</h2>
          <button className={styles.closeButton} onClick={onClose} aria-label="Close">
            ×
          </button>
        </div>

        <div className={styles.tabs}>
          <button
            className={`${styles.tab} ${activeTab === 'overview' ? styles.activeTab : ''}`}
            onClick={() => setActiveTab('overview')}
          >
            Overview
          </button>
          <button
            className={`${styles.tab} ${activeTab === 'limitations' ? styles.activeTab : ''}`}
            onClick={() => setActiveTab('limitations')}
          >
            Limitations
          </button>
          <button
            className={`${styles.tab} ${activeTab === 'alternatives' ? styles.activeTab : ''}`}
            onClick={() => setActiveTab('alternatives')}
          >
            Production Tools
          </button>
        </div>

        <div className={styles.content}>
          {activeTab === 'overview' && (
            <div className={styles.section}>
              <h3>Educational vs Research Simulator</h3>
              <p>
                Q-FRAG is an <strong>educational quantum simulator</strong> designed for learning and
                exploration. We prioritize real-time performance and intuitive understanding over
                computational precision.
              </p>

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

              <div className={styles.infoBox}>
                <h4>Why We Made These Choices</h4>
                <ul>
                  <li>
                    <strong>Real-Time Performance:</strong> Sub-100ms response time on standard laptops
                    without GPU acceleration
                  </li>
                  <li>
                    <strong>Educational Clarity:</strong> Rule-based models are easier to understand
                    than differential equations
                  </li>
                  <li>
                    <strong>Browser Compatibility:</strong> Runs smoothly in web browsers without
                    specialized infrastructure
                  </li>
                </ul>
              </div>

              <div className={styles.useCaseBox}>
                <div className={styles.goodUse}>
                  <h4>✓ Use Q-FRAG For:</h4>
                  <ul>
                    <li>Learning quantum mechanics basics</li>
                    <li>Understanding decoherence concepts</li>
                    <li>Visualizing Bloch sphere dynamics</li>
                    <li>Classroom demonstrations</li>
                    <li>Building intuition before complex algorithms</li>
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

          {activeTab === 'limitations' && (
            <div className={styles.section}>
              <h3>When Q-FRAG Breaks Down</h3>
              <p>
                Our approximations are valid in the weak noise regime for single-qubit systems. They
                become invalid under these conditions:
              </p>

              <div className={styles.limitationBox}>
                <h4>⚠️ Strong Noise Regimes</h4>
                <p>
                  <strong>Condition:</strong> Depolarizing rate &gt; 10% per time step
                </p>
                <p>
                  <strong>Problem:</strong> Sequential noise application breaks down; noise channels
                  interfere
                </p>
                <p>
                  <strong>Solution:</strong> Use Qiskit Aer or QuTiP with exact quantum channels
                </p>
              </div>

              <div className={styles.limitationBox}>
                <h4>⚠️ Ultra-Short Time Scales</h4>
                <p>
                  <strong>Condition:</strong> Time scales &lt; 0.01 μs
                </p>
                <p>
                  <strong>Problem:</strong> Discretization error dominates (dt = 0.1 μs)
                </p>
                <p>
                  <strong>Solution:</strong> Use continuous integration methods in QuTiP
                </p>
              </div>

              <div className={styles.limitationBox}>
                <h4>⚠️ Quantitative Predictions</h4>
                <p>
                  <strong>Condition:</strong> Need precise numerical results for research
                </p>
                <p>
                  <strong>Problem:</strong> Statistical sampling introduces 1-5% error
                </p>
                <p>
                  <strong>Solution:</strong> Use exact calculations in Qiskit Aer
                </p>
              </div>

              <div className={styles.limitationBox}>
                <h4>⚠️ Multi-Qubit Systems</h4>
                <p>
                  <strong>Condition:</strong> Need entanglement or two-qubit gates
                </p>
                <p>
                  <strong>Problem:</strong> State vector representation insufficient
                </p>
                <p>
                  <strong>Solution:</strong> Use full density matrix formalism in Qiskit or Cirq
                </p>
              </div>

              <div className={styles.limitationBox}>
                <h4>⚠️ Non-Markovian Dynamics</h4>
                <p>
                  <strong>Condition:</strong> Memory effects or correlated noise
                </p>
                <p>
                  <strong>Problem:</strong> Our models assume memoryless (Markovian) noise
                </p>
                <p>
                  <strong>Solution:</strong> Use QuTiP with non-Markovian solvers
                </p>
              </div>

              <div className={styles.accuracyNote}>
                <p>
                  <strong>Accuracy Estimate:</strong> Q-FRAG provides ~1-5% error in the weak noise
                  regime. Production simulators achieve machine precision (~10<sup>-15</sup>).
                </p>
              </div>
            </div>
          )}

          {activeTab === 'alternatives' && (
            <div className={styles.section}>
              <h3>Production-Grade Simulators</h3>
              <p>
                When you're ready to move beyond Q-FRAG, here are the industry-standard tools:
              </p>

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
                <p>
                  <strong>Use for:</strong> Developing quantum algorithms, testing circuits before
                  running on real hardware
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
                  <strong>Scale:</strong> Arbitrary Hamiltonians, time-dependent noise, non-Markovian
                  dynamics
                </p>
                <p>
                  <strong>Use for:</strong> Quantum optics, condensed matter physics, research-grade
                  simulations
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
                <p>
                  <strong>Use for:</strong> NISQ algorithm development, Google hardware integration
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

              <div className={styles.simulatorCard}>
                <h4>Q# (Microsoft Quantum)</h4>
                <p className={styles.purpose}>
                  <strong>Purpose:</strong> Full-stack quantum programming language
                </p>
                <p>
                  <strong>Accuracy:</strong> Multiple simulation backends (state vector, density
                  matrix, resource estimation)
                </p>
                <p>
                  <strong>Scale:</strong> Integrated development environment with debugging tools
                </p>
                <p>
                  <strong>Use for:</strong> Large-scale quantum algorithm development, resource
                  estimation
                </p>
                <a
                  href="https://azure.microsoft.com/en-us/products/quantum/"
                  target="_blank"
                  rel="noopener noreferrer"
                  className={styles.link}
                >
                  Learn more about Q# →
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
            <strong>Key Takeaway:</strong> Q-FRAG is your entry point to quantum computing, not your
            final destination. Use it to build intuition, then transition to production-grade
            simulators for algorithm development and research.
          </p>
        </div>
      </div>
    </div>
  );
};

export default AccuracyInfoPanel;
