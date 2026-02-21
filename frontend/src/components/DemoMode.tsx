import { useState, useEffect, useCallback } from 'react';
import styles from './DemoMode.module.css';
import type { NoiseParameters, StateType } from '../types';

/**
 * Demo stage configuration
 */
interface DemoStage {
  id: number;
  title: string;
  description: string;
  stateType: StateType;
  noiseParams: NoiseParameters;
  duration: number; // Duration in milliseconds
}

/**
 * Demo mode stages
 * Requirements: 12.2, 12.3, 12.4, 12.5
 */
const DEMO_STAGES: DemoStage[] = [
  {
    id: 1,
    title: 'Stage 1: Ideal Quantum State',
    description: 'Starting with a perfect superposition state |+⟩ with zero noise. Notice the state vector points along the X-axis with maximum coherence (1.0).',
    stateType: '|+>',
    noiseParams: {
      T1: 1000.0,  // Very long T1 (effectively no relaxation)
      T2: 1000.0,  // Very long T2 (effectively no dephasing)
      depolarizingRate: 0.0,
      readoutError: 0.0,
    },
    duration: 15000, // 15 seconds
  },
  {
    id: 2,
    title: 'Stage 2: T1 Energy Relaxation',
    description: 'Introducing T1 relaxation (50 μs). Watch as the excited state decays toward the ground state |0⟩, causing the state vector to move toward the north pole of the Bloch sphere.',
    stateType: '|1>',
    noiseParams: {
      T1: 50.0,    // Short T1 for visible decay
      T2: 1000.0,  // Long T2 (no dephasing yet)
      depolarizingRate: 0.0,
      readoutError: 0.0,
    },
    duration: 20000, // 20 seconds
  },
  {
    id: 3,
    title: 'Stage 3: T2 Phase Decoherence',
    description: 'Introducing T2 dephasing (30 μs) to a superposition state. Observe how phase coherence is lost, causing the state vector to shrink toward the center while maintaining its direction.',
    stateType: '|+>',
    noiseParams: {
      T1: 1000.0,  // Long T1 (no relaxation)
      T2: 30.0,    // Short T2 for visible dephasing
      depolarizingRate: 0.0,
      readoutError: 0.0,
    },
    duration: 20000, // 20 seconds
  },
  {
    id: 4,
    title: 'Stage 4: Combined Noise Sources',
    description: 'Applying all noise sources simultaneously: T1 relaxation, T2 dephasing, depolarizing noise, and readout errors. This represents realistic quantum computer conditions where multiple error sources degrade quantum information.',
    stateType: '|+>',
    noiseParams: {
      T1: 50.0,
      T2: 30.0,
      depolarizingRate: 0.02,
      readoutError: 0.05,
    },
    duration: 25000, // 25 seconds
  },
];

interface DemoModeProps {
  onStageChange: (stateType: StateType, noiseParams: NoiseParameters) => void;
  onDemoComplete: () => void;
  onDemoExit: () => void;
}

/**
 * DemoMode Component
 * 
 * Provides a guided demo mode that automatically sequences through predefined
 * educational scenarios demonstrating quantum fragility concepts.
 * 
 * Requirements: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6, 12.7
 */
export function DemoMode({ onStageChange, onDemoComplete, onDemoExit }: DemoModeProps) {
  const [currentStageIndex, setCurrentStageIndex] = useState(0);
  const [timeRemaining, setTimeRemaining] = useState(DEMO_STAGES[0].duration);
  const [isPaused, setIsPaused] = useState(false);

  const currentStage = DEMO_STAGES[currentStageIndex];
  const progress = ((currentStage.duration - timeRemaining) / currentStage.duration) * 100;

  /**
   * Advance to the next stage
   */
  const advanceStage = useCallback(() => {
    if (currentStageIndex < DEMO_STAGES.length - 1) {
      const nextIndex = currentStageIndex + 1;
      setCurrentStageIndex(nextIndex);
      setTimeRemaining(DEMO_STAGES[nextIndex].duration);
      
      // Notify parent of stage change
      const nextStage = DEMO_STAGES[nextIndex];
      onStageChange(nextStage.stateType, nextStage.noiseParams);
    } else {
      // Demo complete
      onDemoComplete();
    }
  }, [currentStageIndex, onStageChange, onDemoComplete]);

  /**
   * Go to previous stage
   */
  const previousStage = () => {
    if (currentStageIndex > 0) {
      const prevIndex = currentStageIndex - 1;
      setCurrentStageIndex(prevIndex);
      setTimeRemaining(DEMO_STAGES[prevIndex].duration);
      
      // Notify parent of stage change
      const prevStage = DEMO_STAGES[prevIndex];
      onStageChange(prevStage.stateType, prevStage.noiseParams);
    }
  };

  /**
   * Skip to a specific stage
   */
  const goToStage = (stageIndex: number) => {
    if (stageIndex >= 0 && stageIndex < DEMO_STAGES.length) {
      setCurrentStageIndex(stageIndex);
      setTimeRemaining(DEMO_STAGES[stageIndex].duration);
      
      // Notify parent of stage change
      const stage = DEMO_STAGES[stageIndex];
      onStageChange(stage.stateType, stage.noiseParams);
    }
  };

  /**
   * Toggle pause/resume
   */
  const togglePause = () => {
    setIsPaused(!isPaused);
  };

  /**
   * Initialize demo with first stage
   */
  useEffect(() => {
    const firstStage = DEMO_STAGES[0];
    onStageChange(firstStage.stateType, firstStage.noiseParams);
  }, []); // Run only once on mount

  /**
   * Timer for automatic stage progression
   * Requirements: 12.1, 12.7
   */
  useEffect(() => {
    if (isPaused) {
      return;
    }

    const interval = setInterval(() => {
      setTimeRemaining((prev) => {
        if (prev <= 100) {
          // Stage complete, advance to next
          advanceStage();
          return DEMO_STAGES[Math.min(currentStageIndex + 1, DEMO_STAGES.length - 1)].duration;
        }
        return prev - 100;
      });
    }, 100); // Update every 100ms

    return () => clearInterval(interval);
  }, [isPaused, currentStageIndex, advanceStage]);

  return (
    <div className={styles.demoMode}>
      <div className={styles.header}>
        <h2 className={styles.title}>Demo Mode</h2>
        <button 
          className={styles.exitButton}
          onClick={onDemoExit}
          aria-label="Exit demo mode"
        >
          ✕ Exit Demo
        </button>
      </div>

      <div className={styles.stageInfo} key={currentStage.id}>
        <h3 className={styles.stageTitle}>{currentStage.title}</h3>
        <p className={styles.stageDescription}>{currentStage.description}</p>
      </div>

      <div className={styles.progressContainer}>
        <div className={styles.progressBar}>
          <div 
            className={styles.progressFill}
            style={{ width: `${progress}%` }}
          />
        </div>
        <div className={styles.timeInfo}>
          <span>Stage {currentStage.id} of {DEMO_STAGES.length}</span>
          <span>{(timeRemaining / 1000).toFixed(1)}s remaining</span>
        </div>
      </div>

      <div className={styles.controls}>
        <button
          className={styles.controlButton}
          onClick={previousStage}
          disabled={currentStageIndex === 0}
          aria-label="Previous stage"
        >
          ← Previous
        </button>
        
        <button
          className={styles.controlButton}
          onClick={togglePause}
          aria-label={isPaused ? 'Resume' : 'Pause'}
        >
          {isPaused ? '▶ Resume' : '⏸ Pause'}
        </button>
        
        <button
          className={styles.controlButton}
          onClick={advanceStage}
          disabled={currentStageIndex === DEMO_STAGES.length - 1}
          aria-label="Next stage"
        >
          Next →
        </button>
      </div>

      <div className={styles.stageIndicators}>
        {DEMO_STAGES.map((stage, index) => (
          <button
            key={stage.id}
            className={`${styles.stageIndicator} ${
              index === currentStageIndex ? styles.active : ''
            } ${index < currentStageIndex ? styles.completed : ''}`}
            onClick={() => goToStage(index)}
            aria-label={`Go to ${stage.title}`}
            title={stage.title}
          >
            {stage.id}
          </button>
        ))}
      </div>

      <div className={styles.noiseDisplay}>
        <h4 className={styles.noiseTitle}>Current Noise Parameters:</h4>
        <div className={styles.noiseParams}>
          <div className={styles.noiseParam}>
            <span className={styles.paramLabel}>T1:</span>
            <span className={styles.paramValue}>{currentStage.noiseParams.T1.toFixed(1)} μs</span>
          </div>
          <div className={styles.noiseParam}>
            <span className={styles.paramLabel}>T2:</span>
            <span className={styles.paramValue}>{currentStage.noiseParams.T2.toFixed(1)} μs</span>
          </div>
          <div className={styles.noiseParam}>
            <span className={styles.paramLabel}>Depolarizing:</span>
            <span className={styles.paramValue}>{(currentStage.noiseParams.depolarizingRate * 100).toFixed(1)}%</span>
          </div>
          <div className={styles.noiseParam}>
            <span className={styles.paramLabel}>Readout Error:</span>
            <span className={styles.paramValue}>{(currentStage.noiseParams.readoutError * 100).toFixed(1)}%</span>
          </div>
        </div>
      </div>
    </div>
  );
}
