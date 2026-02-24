import { useState, useEffect, useRef } from 'react';
import styles from './App.module.css';
import type { SimulatorState, NoiseParameters, QuantumState, StateType, CustomStateParams } from './types';
import { BlochSphereRenderer } from './components/BlochSphereRenderer';
import { StatePreparationPanel } from './components/StatePreparationPanel';
import { NoiseControlPanel } from './components/NoiseControlPanel';
import { SimulationControls } from './components/SimulationControls';
import { ClassicalComparisonPanel } from './components/ClassicalComparisonPanel';
import { DemoMode } from './components/DemoMode';
import AccuracyInfoPanel from './components/QuantumInfoPanel';
import { initializeState, evolveState, exportConfiguration, importConfiguration } from './services/api';
import {
  saveNoiseParams,
  loadNoiseParams,
  saveTimeScale,
  loadTimeScale,
  saveShowComparison,
  loadShowComparison,
  saveInitialState,
  loadInitialState,
} from './utils/localStorage';

// Initial state values with realistic noise for educational visualization
const initialNoiseParams: NoiseParameters = {
  T1: 100.0,  // Increased from 20.0 for slower decoherence
  T2: 50.0,   // Increased from 10.0 for slower dephasing (T2 ≤ 2*T1)
  depolarizingRate: 0.005,  // Reduced from 0.02
  readoutError: 0.05,
};

const initialQuantumState: QuantumState = {
  alpha: { real: 0.7071067811865476, imag: 0.0 },  // |+⟩ state for visible decoherence
  beta: { real: 0.7071067811865476, imag: 0.0 },
  coherence: 1.0,
  timestamp: 0.0,
};

function App() {
  // Load persisted state from localStorage on mount
  const loadedNoiseParams = loadNoiseParams();
  const loadedTimeScale = loadTimeScale();
  const loadedShowComparison = loadShowComparison();
  const loadedInitialState = loadInitialState();

  // State management with localStorage persistence
  const [quantumState, setQuantumState] = useState<QuantumState>(
    loadedInitialState || initialQuantumState
  );
  const [blochCoords, setBlochCoords] = useState(() => {
    // Calculate initial Bloch coordinates from loaded or default state
    const state = loadedInitialState || initialQuantumState;
    const alpha = state.alpha;
    const beta = state.beta;
    const x = 2 * (alpha.real * beta.real + alpha.imag * beta.imag);
    const y = 2 * (alpha.imag * beta.real - alpha.real * beta.imag);
    const z = alpha.real * alpha.real + alpha.imag * alpha.imag - 
              beta.real * beta.real - beta.imag * beta.imag;
    return { x, y, z };
  });
  const [noiseParams, setNoiseParams] = useState<NoiseParameters>(
    loadedNoiseParams || initialNoiseParams
  );
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [timeScale, setTimeScale] = useState(loadedTimeScale ?? 1.0);
  const [initialState, setInitialState] = useState<QuantumState>(
    loadedInitialState || initialQuantumState
  );
  const [showComparison, setShowComparison] = useState(loadedShowComparison ?? true);
  const [isDemoMode, setIsDemoMode] = useState(false);
  const [showCompletionModal, setShowCompletionModal] = useState(false);
  const [showAccuracyInfo, setShowAccuracyInfo] = useState(false);
  const [completionStats, setCompletionStats] = useState({
    finalTime: 0,
    initialCoherence: 1.0,
    finalCoherence: 0,
    stateType: '|+⟩'
  });
  
  // Resizable panel state
  const [rightPanelWidth, setRightPanelWidth] = useState(300);
  const [isResizing, setIsResizing] = useState(false);
  const resizeRef = useRef<HTMLDivElement>(null);

  // Use ref to track latest state for the interval callback
  const quantumStateRef = useRef(quantumState);
  const noiseParamsRef = useRef(noiseParams);
  
  // Update refs when state changes
  useEffect(() => {
    quantumStateRef.current = quantumState;
  }, [quantumState]);
  
  useEffect(() => {
    noiseParamsRef.current = noiseParams;
  }, [noiseParams]);

  // Persist noise parameters to localStorage whenever they change
  useEffect(() => {
    saveNoiseParams(noiseParams);
  }, [noiseParams]);

  // Persist time scale to localStorage whenever it changes
  useEffect(() => {
    saveTimeScale(timeScale);
  }, [timeScale]);

  // Persist show comparison toggle to localStorage whenever it changes
  useEffect(() => {
    saveShowComparison(showComparison);
  }, [showComparison]);

  // Persist initial state to localStorage whenever it changes (optional)
  useEffect(() => {
    saveInitialState(initialState);
  }, [initialState]);
  
  // Handle panel resize
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (!isResizing) return;
      
      const container = resizeRef.current?.parentElement;
      if (!container) return;
      
      const containerRect = container.getBoundingClientRect();
      const newWidth = containerRect.right - e.clientX;
      
      // Constrain width between 250px and 500px
      const constrainedWidth = Math.max(250, Math.min(500, newWidth));
      setRightPanelWidth(constrainedWidth);
    };
    
    const handleMouseUp = () => {
      setIsResizing(false);
      document.body.style.cursor = '';
      document.body.style.userSelect = '';
    };
    
    if (isResizing) {
      document.body.style.cursor = 'ew-resize';
      document.body.style.userSelect = 'none';
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
    }
    
    return () => {
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
    };
  }, [isResizing]);

  // Keeping the initial state definitions for reference
  const _initialState: SimulatorState = {
    quantumState: initialQuantumState,
    noiseParams: initialNoiseParams,
    isPlaying: false,
    simulationTime: 0,
    timeScale: 1.0,
    showComparison: false,
  };

  // Suppress unused variable warning - this will be used when components are implemented
  void _initialState;

  /**
   * Handle state selection from StatePreparationPanel
   */
  const handleStateSelect = async (stateType: StateType, customParams?: CustomStateParams) => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await initializeState({
        state_type: stateType,
        theta: customParams?.theta,
        phi: customParams?.phi,
      });

      setQuantumState(response.state);
      setBlochCoords(response.bloch_coords);
      setInitialState(response.state); // Store initial state for reset
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to initialize state';
      setError(errorMessage);
      console.error('State initialization error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Handle noise parameter changes from NoiseControlPanel
   */
  const handleNoiseChange = (params: NoiseParameters) => {
    setNoiseParams(params);
  };

  /**
   * Handle play button click
   */
  const handlePlay = () => {
    setIsPlaying(true);
  };

  /**
   * Handle pause button click
   */
  const handlePause = () => {
    setIsPlaying(false);
  };

  /**
   * Handle reset button click
   */
  const handleReset = () => {
    setIsPlaying(false);
    setQuantumState(initialState);
    // Convert initial state to Bloch coordinates
    const alpha = initialState.alpha;
    const beta = initialState.beta;
    const x = 2 * (alpha.real * beta.real + alpha.imag * beta.imag);
    const y = 2 * (alpha.imag * beta.real - alpha.real * beta.imag);
    const z = alpha.real * alpha.real + alpha.imag * alpha.imag - 
              beta.real * beta.real - beta.imag * beta.imag;
    setBlochCoords({ x, y, z });
  };

  /**
   * Handle time scale change
   */
  const handleTimeScaleChange = (scale: number) => {
    setTimeScale(scale);
  };

  /**
   * Handle demo mode stage changes
   * Requirements: 12.1, 12.2, 12.3, 12.4, 12.5
   */
  const handleDemoStageChange = async (stateType: StateType, demoNoiseParams: NoiseParameters) => {
    // Update noise parameters
    setNoiseParams(demoNoiseParams);
    
    // Initialize the state for this stage
    await handleStateSelect(stateType);
    
    // Start playing the simulation
    setIsPlaying(true);
  };

  /**
   * Handle demo mode completion
   */
  const handleDemoComplete = () => {
    setIsPlaying(false);
    // Keep demo mode active to show final stage
  };

  /**
   * Handle demo mode exit
   */
  const handleDemoExit = () => {
    setIsDemoMode(false);
    setIsPlaying(false);
  };

  /**
   * Toggle demo mode
   */
  const handleToggleDemoMode = () => {
    setIsDemoMode(!isDemoMode);
    if (!isDemoMode) {
      // Starting demo mode - pause any running simulation
      setIsPlaying(false);
    }
  };

  /**
   * Handle configuration export
   * Requirements: 13.1, 13.3
   */
  const handleExportConfig = () => {
    // Create configuration object with all current state and parameters
    const config = {
      version: '1.0',
      initial_state: {
        type: '|0>' as StateType, // Default to |0> for simplicity
        alpha: initialState.alpha,
        beta: initialState.beta,
      },
      noise_parameters: {
        T1: noiseParams.T1,
        T2: noiseParams.T2,
        depolarizing_rate: noiseParams.depolarizingRate,
        readout_error: noiseParams.readoutError,
      },
      simulation_settings: {
        time_step: 0.1, // Default time step from design
        time_scale: timeScale,
        max_time: 200.0, // Default max time from design
      },
      visualization: {
        show_classical_comparison: showComparison,
        color_scheme: 'default',
      },
    };

    // Trigger download
    exportConfiguration(config);
  };

  /**
   * Handle configuration import
   * Requirements: 13.2, 13.4, 13.5
   */
  const handleImportConfig = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      // Load and validate configuration
      const config = await importConfiguration(file);

      // Restore noise parameters
      setNoiseParams({
        T1: config.noise_parameters.T1,
        T2: config.noise_parameters.T2,
        depolarizingRate: config.noise_parameters.depolarizing_rate,
        readoutError: config.noise_parameters.readout_error,
      });

      // Restore time scale
      setTimeScale(config.simulation_settings.time_scale);

      // Restore visualization settings
      if (config.visualization) {
        setShowComparison(config.visualization.show_classical_comparison);
      }

      // Restore initial state
      const restoredState: QuantumState = {
        alpha: config.initial_state.alpha,
        beta: config.initial_state.beta,
        coherence: 1.0, // Assume pure state on import
        timestamp: 0.0,
      };
      
      setQuantumState(restoredState);
      setInitialState(restoredState);

      // Convert to Bloch coordinates
      const alpha = restoredState.alpha;
      const beta = restoredState.beta;
      const x = 2 * (alpha.real * beta.real + alpha.imag * beta.imag);
      const y = 2 * (alpha.imag * beta.real - alpha.real * beta.imag);
      const z = alpha.real * alpha.real + alpha.imag * alpha.imag - 
                beta.real * beta.real - beta.imag * beta.imag;
      setBlochCoords({ x, y, z });

      // Stop any running simulation
      setIsPlaying(false);
    } catch (err) {
      // Display error messages for invalid files
      const errorMessage = err instanceof Error ? err.message : 'Failed to import configuration';
      setError(errorMessage);
      console.error('Configuration import error:', err);
    } finally {
      setIsLoading(false);
      // Reset the file input so the same file can be imported again
      event.target.value = '';
    }
  };

  /**
   * Simulation loop - evolves quantum state when playing
   * Implements Requirements 2.1, 2.2, 2.5
   * Optimized for smooth animation and visible decoherence
   */
  useEffect(() => {
    if (!isPlaying) {
      return; // Don't run evolution when paused
    }

    // Calculate interval based on time scale
    // Base update rate: 100ms (10 updates per second) for smooth animation
    // Adjusted by timeScale: faster timeScale = shorter interval
    const updateInterval = 100 / timeScale;

    const intervalId = setInterval(async () => {
      try {
        // Use refs to get latest state without causing re-renders
        const response = await evolveState({
          current_state: quantumStateRef.current,
          noise_params: {
            T1: noiseParamsRef.current.T1,
            T2: noiseParamsRef.current.T2,
            depolarizing_rate: noiseParamsRef.current.depolarizingRate,
            readout_error: noiseParamsRef.current.readoutError,
          },
          num_steps: 1, // Evolve 1 step at a time for smoother animation
        });

        // Check if coherence is getting too low (< 5%) - simulation complete
        if (response.final_state.coherence < 0.05) {
          // Stop the simulation
          setIsPlaying(false);
          
          // Store completion statistics
          setCompletionStats({
            finalTime: response.final_state.timestamp,
            initialCoherence: 1.0,
            finalCoherence: response.final_state.coherence,
            stateType: '|+⟩' // You can track this from initial state
          });
          
          // Show completion modal
          setShowCompletionModal(true);
        } else {
          // Update quantum state with the evolved state
          setQuantumState(response.final_state);
          
          // Update Bloch sphere coordinates
          setBlochCoords(response.bloch_coords);
        }
        
        // Clear any previous errors
        if (error) {
          setError(null);
        }
      } catch (err) {
        // Handle evolution errors
        const errorMessage = err instanceof Error ? err.message : 'Failed to evolve state';
        setError(errorMessage);
        console.error('State evolution error:', err);
        
        // Pause simulation on error
        setIsPlaying(false);
      }
    }, updateInterval);

    // Cleanup: clear interval when component unmounts or dependencies change
    return () => {
      clearInterval(intervalId);
    };
  }, [isPlaying, timeScale, error, initialState]); // Only depend on isPlaying and timeScale

  return (
    <div className={styles.app}>
      <header className={styles.header}>
        <h1 className={styles.title}>Q-FRAG - Quantum Fragility Simulator</h1>
        <p className={styles.subtitle}>Watch quantum states decohere and auto-reset for continuous visualization</p>
        <div className={styles.headerButtons}>
          <button 
            className={styles.infoButton}
            onClick={() => setShowAccuracyInfo(true)}
            aria-label="About Q-FRAG information"
            title="Learn about quantum mechanics, equations, and Q-FRAG's capabilities"
          >
             Info
          </button>
          <button 
            className={styles.demoButton}
            onClick={handleToggleDemoMode}
            aria-label={isDemoMode ? 'Exit demo mode' : 'Start demo mode'}
          >
            {isDemoMode ? 'Exit Demo' : 'Start Demo'}
          </button>
          <button 
            className={styles.exportButton}
            onClick={handleExportConfig}
            aria-label="Export configuration"
            title="Export current configuration to JSON file"
          >
            Export Config
          </button>
          <label className={styles.importButton}>
            <input
              type="file"
              accept=".json"
              onChange={handleImportConfig}
              style={{ display: 'none' }}
              aria-label="Import configuration"
            />
            <span title="Import configuration from JSON file">   Import Config</span>
          </label>
        </div>
      </header>

      <main className={styles.mainContent}>
        {/* Demo Mode Panel - shown when demo mode is active */}
        {isDemoMode && (
          <div className={styles.demoModeContainer}>
            <DemoMode
              onStageChange={handleDemoStageChange}
              onDemoComplete={handleDemoComplete}
              onDemoExit={handleDemoExit}
            />
          </div>
        )}

        {/* Left Panel - State Preparation & Noise Controls */}
        <aside className={styles.leftPanel}>
          <h2 className={styles.panelTitle}>State Preparation</h2>
          <StatePreparationPanel onStateSelect={handleStateSelect} disabled={isLoading} />
          
          {error && (
            <div className={styles.errorMessage}>
              <strong>Error:</strong> {error}
            </div>
          )}

          <h2 className={styles.panelTitle} style={{ marginTop: '2rem' }}>
            Noise Parameters
          </h2>
          <NoiseControlPanel 
            initialParams={noiseParams}
            onChange={handleNoiseChange}
            disabled={isLoading}
          />
        </aside>

        {/* Center Panel - Bloch Sphere Visualization */}
        <section className={styles.centerPanel}>
          <div className={styles.visualizationContainer}>
            <BlochSphereRenderer 
              x={blochCoords.x} 
              y={blochCoords.y} 
              z={blochCoords.z} 
              coherence={quantumState.coherence} 
            />
          </div>

          <div className={styles.controlsContainer}>
            <SimulationControls
              isPlaying={isPlaying}
              simulationTime={quantumState.timestamp}
              timeScale={timeScale}
              onPlay={handlePlay}
              onPause={handlePause}
              onReset={handleReset}
              onTimeScaleChange={handleTimeScaleChange}
              disabled={isLoading}
            />
          </div>
        </section>

        {/* Right Panel - Information & Classical Comparison */}
        <aside 
          className={styles.rightPanel} 
          style={{ width: `${rightPanelWidth}px` }}
          ref={resizeRef}
        >
          <div 
            className={styles.resizeHandle}
            onMouseDown={() => setIsResizing(true)}
            title="Drag to resize panel"
          >
            <div className={styles.resizeIndicator}>⋮</div>
          </div>
          <h2 className={styles.panelTitle}>Quantum State Info</h2>
          <div className={styles.stateInfo}>
            <div className={styles.infoRow}>
              <span className={styles.infoLabel}>α (|0⟩):</span>
              <span className={styles.infoValue}>
                {quantumState.alpha.real.toFixed(3)} + {quantumState.alpha.imag.toFixed(3)}i
              </span>
            </div>
            <div className={styles.infoRow}>
              <span className={styles.infoLabel}>β (|1⟩):</span>
              <span className={styles.infoValue}>
                {quantumState.beta.real.toFixed(3)} + {quantumState.beta.imag.toFixed(3)}i
              </span>
            </div>
            <div className={styles.infoRow}>
              <span className={styles.infoLabel}>Coherence:</span>
              <span className={styles.infoValue}>{quantumState.coherence.toFixed(3)}</span>
            </div>
            <div className={styles.infoRow}>
              <span className={styles.infoLabel}>Time:</span>
              <span className={styles.infoValue}>{quantumState.timestamp.toFixed(2)} μs</span>
            </div>
          </div>

          <div className={styles.comparisonHeader}>
            <h2 className={styles.panelTitle} style={{ marginTop: '2rem' }}>
              Classical Comparison
            </h2>
            <label className={styles.toggleLabel}>
              <input
                type="checkbox"
                checked={showComparison}
                onChange={(e) => setShowComparison(e.target.checked)}
                className={styles.toggleCheckbox}
              />
              <span className={styles.toggleText}>Show</span>
            </label>
          </div>
          <ClassicalComparisonPanel quantumState={quantumState} enabled={showComparison} />
        </aside>
      </main>

      {/* Accuracy Info Panel */}
      <AccuracyInfoPanel 
        isOpen={showAccuracyInfo}
        onClose={() => setShowAccuracyInfo(false)}
      />

      {/* Completion Modal */}
      {showCompletionModal && (
        <div className={styles.modalOverlay} onClick={() => setShowCompletionModal(false)}>
          <div className={styles.modalContent} onClick={(e) => e.stopPropagation()}>
            <h2 className={styles.modalTitle}>🎉 Simulation Complete!</h2>
            
            <div className={styles.modalStats}>
              <div className={styles.statRow}>
                <span className={styles.statLabel}>Total Time:</span>
                <span className={styles.statValue}>{completionStats.finalTime.toFixed(2)} μs</span>
              </div>
              <div className={styles.statRow}>
                <span className={styles.statLabel}>Initial State:</span>
                <span className={styles.statValue}>{completionStats.stateType}</span>
              </div>
              <div className={styles.statRow}>
                <span className={styles.statLabel}>Initial Coherence:</span>
                <span className={styles.statValue}>{(completionStats.initialCoherence * 100).toFixed(1)}%</span>
              </div>
              <div className={styles.statRow}>
                <span className={styles.statLabel}>Final Coherence:</span>
                <span className={styles.statValue}>{(completionStats.finalCoherence * 100).toFixed(2)}%</span>
              </div>
            </div>

            <div className={styles.modalExplanation}>
              <h3>What Happened?</h3>
              <p>
                Your quantum state started as a pure superposition <strong>{completionStats.stateType}</strong> with 100% coherence.
                Due to environmental noise (T1 relaxation and T2 dephasing), the quantum information gradually leaked into the environment.
              </p>
              <p>
                After <strong>{completionStats.finalTime.toFixed(2)} microseconds</strong>, the coherence dropped to nearly zero,
                meaning the quantum state has become a classical mixture. This process is called <strong>quantum decoherence</strong> - 
                the fundamental reason why we don't see quantum effects in everyday life!
              </p>
              <p>
                <strong>Key Insight:</strong> Quantum computers must operate faster than this decoherence time to perform useful computations.
                That's why maintaining low-noise environments and fast gate operations are critical for quantum computing.
              </p>
            </div>

            <div className={styles.modalButtons}>
              <button 
                className={styles.modalButton}
                onClick={() => {
                  setShowCompletionModal(false);
                  // Reset to initial state
                  setQuantumState(initialState);
                  const alpha = initialState.alpha;
                  const beta = initialState.beta;
                  const x = 2 * (alpha.real * beta.real + alpha.imag * beta.imag);
                  const y = 2 * (alpha.imag * beta.real - alpha.real * beta.imag);
                  const z = alpha.real * alpha.real + alpha.imag * alpha.imag - 
                            beta.real * beta.real - beta.imag * beta.imag;
                  setBlochCoords({ x, y, z });
                }}
              >
                Reset & Run Again
              </button>
              <button 
                className={styles.modalButtonSecondary}
                onClick={() => setShowCompletionModal(false)}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
