/**
 * Type definitions for quantum state and visualization
 */

/**
 * Complex number representation
 */
export interface ComplexNumber {
  real: number;
  imag: number;
}

/**
 * Quantum state representation
 */
export interface QuantumState {
  alpha: ComplexNumber; // Amplitude of |0⟩ component
  beta: ComplexNumber;  // Amplitude of |1⟩ component
  coherence: number;    // Purity measure [0, 1]
  timestamp: number;    // Simulation time in microseconds
}

/**
 * Bloch sphere coordinates
 */
export interface BlochCoordinates {
  x: number; // [-1, 1]
  y: number; // [-1, 1]
  z: number; // [-1, 1]
}

/**
 * Noise parameters for quantum simulation
 */
export interface NoiseParameters {
  T1: number;              // T1 relaxation time in microseconds
  T2: number;              // T2 dephasing time in microseconds
  depolarizingRate: number; // Depolarizing noise rate [0, 1]
  readoutError: number;   // Readout error probability [0, 1]
}

/**
 * State type for initialization
 */
export type StateType = '|0>' | '|1>' | '|+>' | '|->' | 'custom';

/**
 * Custom state parameters (theta and phi angles)
 */
export interface CustomStateParams {
  theta: number; // [0, π]
  phi: number;   // [0, 2π]
}

/**
 * Overall simulator state
 */
export interface SimulatorState {
  quantumState: QuantumState;
  noiseParams: NoiseParameters;
  isPlaying: boolean;
  simulationTime: number;
  timeScale: number;
  showComparison: boolean;
}

/**
 * API Request/Response types
 */

/**
 * State initialization request
 */
export interface StateInitRequest {
  state_type: StateType;
  theta?: number;
  phi?: number;
}

/**
 * State initialization response
 */
export interface StateInitResponse {
  state: QuantumState;
  bloch_coords: BlochCoordinates;
}

/**
 * State evolution request
 */
export interface StateEvolveRequest {
  current_state: QuantumState;
  noise_params: {
    T1: number;
    T2: number;
    depolarizing_rate: number;
    readout_error: number;
  };
  num_steps: number;
}

/**
 * Trajectory point for visualization
 */
export interface TrajectoryPoint {
  time: number;
  bloch_coords: BlochCoordinates;
}

/**
 * State evolution response
 */
export interface StateEvolveResponse {
  final_state: QuantumState;
  bloch_coords: BlochCoordinates;
  trajectory?: TrajectoryPoint[];
  computation_time_ms?: number;
}

/**
 * Measurement request
 */
export interface MeasurementRequest {
  state: QuantumState;
  readout_error: number;
  num_shots: number;
}

/**
 * Measurement response
 */
export interface MeasurementResponse {
  outcomes: {
    '0': number;
    '1': number;
  };
  probabilities: {
    '0': number;
    '1': number;
  };
}

/**
 * Simulator configuration for export/import
 */
export interface SimulatorConfig {
  version: string;
  initial_state: {
    type: StateType;
    alpha: ComplexNumber;
    beta: ComplexNumber;
  };
  noise_parameters: {
    T1: number;
    T2: number;
    depolarizing_rate: number;
    readout_error: number;
  };
  simulation_settings: {
    time_step: number;
    time_scale: number;
    max_time: number;
  };
  visualization?: {
    show_classical_comparison: boolean;
    color_scheme: string;
  };
}
