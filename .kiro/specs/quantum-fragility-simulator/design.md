# Design Document: Q-FRAG Interactive Quantum Fragility Simulator

## Overview

Q-FRAG is a browser-based educational quantum simulator that demonstrates decoherence and noise effects on single-qubit quantum states. The system employs a lightweight three-tier architecture comprising a React frontend, Python Flask backend, and WebGL-based 3D visualization layer. The design prioritizes real-time interactivity over computational precision by employing simplified noise models based on probability-driven state updates rather than full density matrix evolution.

The core innovation is a rule-based quantum noise simulator that achieves sub-100ms response times while maintaining qualitatively correct physics behavior. This approach makes quantum fragility concepts accessible to students and researchers without requiring specialized quantum computing infrastructure or high-performance computing resources.

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                     Browser Environment                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              React UI Component                        │ │
│  │  - State preparation controls                          │ │
│  │  - Noise parameter sliders                             │ │
│  │  - Simulation controls (play/pause/reset)              │ │
│  │  - Educational tooltips                                │ │
│  └─────────────────┬──────────────────────────────────────┘ │
│                    │ REST API (JSON)                        │
│  ┌─────────────────▼──────────────────────────────────────┐ │
│  │         Three.js Visualization Module                  │ │
│  │  - 3D Bloch sphere rendering (WebGL)                   │ │
│  │  - State vector animation                              │ │
│  │  - Coherence visualization                             │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                           │
                           │ HTTP/WebSocket
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                   Python Flask Backend                       │
│  ┌────────────────────────────────────────────────────────┐ │
│  │           Simulation Engine Core                       │ │
│  │  ┌──────────────────────────────────────────────────┐ │ │
│  │  │  State Vector Manager                            │ │ │
│  │  │  - Complex amplitude storage                     │ │ │
│  │  │  - Normalization enforcement                     │ │ │
│  │  └──────────────────────────────────────────────────┘ │ │
│  │  ┌──────────────────────────────────────────────────┐ │ │
│  │  │  Noise Model Plugins                             │ │ │
│  │  │  - T1 Relaxation                                 │ │ │
│  │  │  - T2 Dephasing                                  │ │ │
│  │  │  - Depolarizing Noise                            │ │ │
│  │  │  - Readout Error                                 │ │ │
│  │  └──────────────────────────────────────────────────┘ │ │
│  │  ┌──────────────────────────────────────────────────┐ │ │
│  │  │  Time Evolution Engine                           │ │ │
│  │  │  - Discrete time stepping                        │ │ │
│  │  │  - Noise application sequencing                  │ │ │
│  │  └──────────────────────────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

- **Frontend**: React 18+ with TypeScript for type safety
- **Visualization**: Three.js for WebGL-based 3D rendering
- **Backend**: Python 3.9+ with Flask for lightweight API
- **Computation**: NumPy for efficient array operations
- **Communication**: REST API for state updates, WebSocket for real-time streaming (optional optimization)
- **Deployment**: Static frontend hosting (Vercel/Netlify) + serverless backend (AWS Lambda/Google Cloud Functions)

### Design Rationale

The architecture employs a three-layer separation of concerns:

1. **Presentation Layer (React UI)**: Manages user interaction, educational content delivery, and control interfaces
2. **Visualization Layer (Three.js)**: Handles 3D graphics rendering and animation independently of physics computation
3. **Computation Layer (Python Backend)**: Performs quantum state calculations and noise model applications

This architectural separation provides several key benefits:
- Horizontal scaling of computation resources independent of visualization workload
- Technology substitution flexibility (e.g., replacing visualization library without affecting physics engine)
- Future extensibility to multi-qubit systems through backend upgrades alone
- Isolated testing of simulation logic without UI dependencies
- Clear API contracts enabling independent development of frontend and backend components

## Components and Interfaces

### 1. State Vector Manager

**Purpose**: Maintains the quantum state representation and ensures physical validity.

**Data Structure**:
```python
class QuantumState:
    """Represents a single-qubit quantum state."""
    
    alpha: complex  # Amplitude of |0⟩ component
    beta: complex   # Amplitude of |1⟩ component
    coherence: float  # Purity measure [0, 1], 1 = pure state
    timestamp: float  # Simulation time in microseconds
    
    def normalize(self) -> None:
        """Ensure |alpha|² + |beta|² = 1"""
        
    def to_bloch_vector(self) -> tuple[float, float, float]:
        """Convert to (x, y, z) coordinates on Bloch sphere"""
        
    def measure(self, readout_error: float) -> int:
        """Perform measurement with optional readout error"""
```

**Interface**:
```python
def initialize_state(state_type: str, custom_params: dict = None) -> QuantumState:
    """
    Create initial quantum state.
    
    Args:
        state_type: One of '|0>', '|1>', '|+>', '|->', 'custom'
        custom_params: For custom states, dict with 'theta' and 'phi' angles
        
    Returns:
        Initialized QuantumState object
    """
```

### 2. Noise Model Plugins

Each noise type implements a common interface for modularity.

**Base Interface**:
```python
class NoiseModel(ABC):
    """Abstract base class for all noise models."""
    
    @abstractmethod
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """
        Apply noise to quantum state for time step dt.
        
        Args:
            state: Current quantum state
            dt: Time step duration in microseconds
            params: Noise-specific parameters
            
        Returns:
            Updated quantum state after noise application
        """
```

**T1 Relaxation Model**:
```python
class T1Relaxation(NoiseModel):
    """Models energy decay from excited state |1⟩ to ground state |0⟩."""
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """
        Apply T1 relaxation using exponential decay approximation.
        
        Simplified model approach:
        - Decay probability per time step: p = 1 - exp(-dt / T1)
        - Stochastic transition: |1⟩ → |0⟩ occurs with probability p
        - Coherence reduction through mixing with ground state population
        
        Args:
            params: {'T1': relaxation_time_in_microseconds}
            
        Returns:
            Updated quantum state after T1 relaxation
        """
```

**T2 Dephasing Model**:
```python
class T2Dephasing(NoiseModel):
    """Models phase coherence loss without energy exchange."""
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """
        Apply T2 dephasing using stochastic phase accumulation.
        
        Simplified model approach:
        - Random phase perturbation: φ ~ N(0, σ²) where σ² = dt / T2
        - Phase application: multiply β by exp(iφ)
        - Coherence decay: coherence *= exp(-dt / T2)
        
        Args:
            params: {'T2': dephasing_time_in_microseconds}
            
        Returns:
            Updated quantum state after T2 dephasing
        """
```

**Depolarizing Noise Model**:
```python
class DepolarizingNoise(NoiseModel):
    """Models random Pauli errors with uniform distribution."""
    
    def apply(self, state: QuantumState, dt: float, params: dict) -> QuantumState:
        """
        Apply depolarizing noise via stochastic Pauli operator selection.
        
        Simplified model approach:
        - Error occurrence: with probability p, apply random Pauli operator
        - Pauli X: swap α and β (bit flip)
        - Pauli Y: swap α and β with phase factor (bit-phase flip)
        - Pauli Z: negate β (phase flip)
        
        Args:
            params: {'depolarizing_rate': probability_per_timestep}
            
        Returns:
            Updated quantum state after depolarizing noise
        """
```

**Readout Error Model**:
```python
class ReadoutError(NoiseModel):
    """Models measurement inaccuracy."""
    
    def apply_to_measurement(self, measured_value: int, params: dict) -> int:
        """
        Flip measurement outcome with error probability.
        
        Args:
            measured_value: 0 or 1 from ideal measurement
            params: {'readout_error': flip_probability}
            
        Returns:
            Possibly flipped measurement outcome
        """
```

### 3. Time Evolution Engine

**Purpose**: Orchestrates the application of noise models over discrete time steps.

**Interface**:
```python
class TimeEvolutionEngine:
    """Manages simulation time progression and noise application."""
    
    def __init__(self, dt: float = 0.1):
        """
        Initialize evolution engine.
        
        Args:
            dt: Time step size in microseconds (default 0.1 μs)
        """
        self.dt = dt
        self.noise_models: list[NoiseModel] = []
        
    def register_noise(self, noise: NoiseModel) -> None:
        """Add a noise model to the simulation."""
        
    def evolve(self, state: QuantumState, noise_params: dict) -> QuantumState:
        """
        Evolve state forward by one time step.
        
        Args:
            state: Current quantum state
            noise_params: Dictionary of all noise parameters
            
        Returns:
            State after dt microseconds with all noise applied
        """
```

**Evolution Algorithm**:
```python
def evolve(self, state: QuantumState, noise_params: dict) -> QuantumState:
    """
    Apply sequential noise transformations for one discrete time step.
    
    Execution order:
    1. Apply T1 relaxation (energy decay toward ground state)
    2. Apply T2 dephasing (phase coherence degradation)
    3. Apply depolarizing noise (random Pauli errors)
    4. Update coherence metric based on state purity
    5. Renormalize state vector to maintain unit norm
    6. Increment simulation timestamp by dt
    
    Note: This sequential application is a computational approximation.
    True quantum evolution requires solving the Lindblad master equation
    with all noise channels applied simultaneously. We trade mathematical
    rigor for computational speed, which is acceptable for educational
    demonstrations in the weak noise regime.
    """
    new_state = state.copy()
    
    for noise_model in self.noise_models:
        new_state = noise_model.apply(new_state, self.dt, noise_params)
    
    new_state.normalize()
    new_state.timestamp += self.dt
    
    return new_state
```

### 4. REST API Endpoints

**State Initialization**:
```
POST /api/state/initialize
Request: {
    "state_type": "custom",
    "theta": 1.57,  // π/2 for equator
    "phi": 0.0      // azimuthal angle
}
Response: {
    "state": {
        "alpha": {"real": 0.707, "imag": 0.0},
        "beta": {"real": 0.707, "imag": 0.0},
        "coherence": 1.0,
        "timestamp": 0.0
    },
    "bloch_coords": {"x": 1.0, "y": 0.0, "z": 0.0}
}
```

**State Evolution**:
```
POST /api/state/evolve
Request: {
    "current_state": {...},
    "noise_params": {
        "T1": 50.0,           // microseconds
        "T2": 30.0,           // microseconds
        "depolarizing_rate": 0.01,  // per time step
        "readout_error": 0.05       // probability
    },
    "num_steps": 10
}
Response: {
    "final_state": {...},
    "trajectory": [  // Optional: full trajectory for visualization
        {"time": 0.0, "bloch_coords": {...}},
        {"time": 0.1, "bloch_coords": {...}},
        ...
    ]
}
```

**Measurement**:
```
POST /api/state/measure
Request: {
    "state": {...},
    "readout_error": 0.05,
    "num_shots": 1000
}
Response: {
    "outcomes": {"0": 523, "1": 477},
    "probabilities": {"0": 0.523, "1": 0.477}
}
```

### 5. Visualization Module

**Bloch Sphere Renderer**:
```typescript
class BlochSphereRenderer {
    private scene: THREE.Scene;
    private camera: THREE.PerspectiveCamera;
    private renderer: THREE.WebGLRenderer;
    private stateVector: THREE.ArrowHelper;
    
    constructor(container: HTMLElement) {
        // Initialize Three.js scene with sphere geometry
    }
    
    updateState(x: number, y: number, z: number, coherence: number): void {
        /**
         * Update the displayed quantum state.
         * 
         * @param x, y, z - Bloch sphere coordinates
         * @param coherence - Purity measure [0, 1]
         * 
         * Visual encoding:
         * - Arrow from origin to (x, y, z) shows state vector
         * - Arrow color: bright blue (high coherence) → gray (low coherence)
         * - Arrow length: 1.0 (pure) → 0.0 (maximally mixed)
         * - Sphere opacity: 0.3 for visibility
         */
    }
    
    animate(): void {
        // Render loop for smooth animation
    }
}
```

**Classical Comparison Panel**:
```typescript
class ClassicalComparisonView {
    renderComparison(quantumState: QuantumState, classicalBit: 0 | 1): void {
        /**
         * Display side-by-side comparison.
         * 
         * Quantum side:
         * - Bloch sphere with continuous state
         * - Coherence meter
         * - Superposition indicator
         * 
         * Classical side:
         * - Binary display (0 or 1)
         * - Stability indicator (always stable)
         * - No superposition
         */
    }
}
```

### 6. UI Component Structure

```typescript
interface SimulatorState {
    quantumState: QuantumState;
    noiseParams: NoiseParameters;
    isPlaying: boolean;
    simulationTime: number;
    timeScale: number;
}

interface NoiseParameters {
    T1: number;          // microseconds
    T2: number;          // microseconds
    depolarizingRate: number;  // [0, 1]
    readoutError: number;      // [0, 1]
}

const QuantumSimulator: React.FC = () => {
    const [state, setState] = useState<SimulatorState>(initialState);
    
    // Control handlers
    const handlePlay = () => { /* Start evolution loop */ };
    const handlePause = () => { /* Stop evolution loop */ };
    const handleReset = () => { /* Return to initial state */ };
    
    // Parameter handlers
    const handleNoiseChange = (param: string, value: number) => {
        /* Update noise parameters with validation */
    };
    
    // Evolution loop
    useEffect(() => {
        if (state.isPlaying) {
            const interval = setInterval(async () => {
                const response = await fetch('/api/state/evolve', {
                    method: 'POST',
                    body: JSON.stringify({
                        current_state: state.quantumState,
                        noise_params: state.noiseParams,
                        num_steps: 1
                    })
                });
                const data = await response.json();
                setState(prev => ({
                    ...prev,
                    quantumState: data.final_state,
                    simulationTime: data.final_state.timestamp
                }));
            }, 100 / state.timeScale);  // 100ms base update rate
            
            return () => clearInterval(interval);
        }
    }, [state.isPlaying, state.timeScale]);
    
    return (
        <div className="simulator-container">
            <StatePreparationPanel />
            <NoiseControlPanel params={state.noiseParams} onChange={handleNoiseChange} />
            <BlochSphereVisualization state={state.quantumState} />
            <SimulationControls onPlay={handlePlay} onPause={handlePause} onReset={handleReset} />
            <ClassicalComparisonPanel enabled={state.showComparison} />
            <EducationalTooltips />
        </div>
    );
};
```

## Data Models

### Quantum State Representation

The system employs a hybrid representation optimized for single-qubit visualization and computation:

**State Vector Form** (computational representation):
```
|ψ⟩ = α|0⟩ + β|1⟩
where α, β ∈ ℂ and |α|² + |β|² = 1
```

**Bloch Sphere Coordinates** (visualization representation):
```
x = 2 × Re(α* β)
y = 2 × Im(α* β)
z = |α|² - |β|²
```

**Coherence Metric** (purity measure):
```
coherence = √(x² + y² + z²)
```
- Pure quantum states: coherence = 1 (state vector lies on sphere surface)
- Mixed quantum states: coherence < 1 (state vector lies inside sphere)
- Maximally mixed state: coherence = 0 (state vector at sphere origin)

### Configuration File Format

```json
{
    "version": "1.0",
    "initial_state": {
        "type": "custom",
        "alpha": {"real": 0.707, "imag": 0.0},
        "beta": {"real": 0.707, "imag": 0.0}
    },
    "noise_parameters": {
        "T1": 50.0,
        "T2": 30.0,
        "depolarizing_rate": 0.01,
        "readout_error": 0.05
    },
    "simulation_settings": {
        "time_step": 0.1,
        "time_scale": 1.0,
        "max_time": 200.0
    },
    "visualization": {
        "show_classical_comparison": true,
        "color_scheme": "default"
    }
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: State Vector Normalization Invariant

*For any* quantum state after any sequence of noise operations, the state vector amplitudes must satisfy the normalization constraint |α|² + |β|² = 1.

**Validates: Requirements 4.4, 10.1, 10.2, 10.3**

### Property 2: Bloch Sphere Coordinate Validity

*For any* quantum state, when converted to Bloch sphere coordinates (x, y, z), the coordinates must satisfy x² + y² + z² ≤ 1, with equality holding for pure states.

**Validates: Requirements 6.2**

### Property 3: State Initialization Correctness

*For any* state type selection (|0⟩, |1⟩, |+⟩, |−⟩, or custom with parameters θ and φ), the initialized state vector must match the expected quantum state representation for that selection.

**Validates: Requirements 4.4**

### Property 4: T1 Relaxation Monotonic Decay

*For any* initial quantum state with non-zero excited state population (|β|² > 0), applying T1 relaxation over time must monotonically decrease the excited state population |β|² toward zero.

**Validates: Requirements 10.1**

### Property 5: T2 Dephasing Coherence Reduction

*For any* quantum state in superposition, applying T2 dephasing over time must monotonically decrease or maintain the coherence metric, never increasing it.

**Validates: Requirements 10.2, 6.6**

### Property 6: Depolarizing Noise Pauli Transformation

*For any* quantum state and depolarizing noise application, if an error occurs, the resulting state must be equivalent to applying exactly one of the three Pauli operators (X, Y, or Z) to the original state.

**Validates: Requirements 10.3**

### Property 7: Readout Error Probability Distribution

*For any* measurement outcome and readout error probability p, performing many measurements with readout error must flip the outcome with frequency approximately equal to p (within statistical bounds).

**Validates: Requirements 10.4**

### Property 8: T2-T1 Quantum Constraint

*For any* noise parameter configuration, if T2 > 2×T1, the system must either reject the configuration or automatically correct T2 to equal 2×T1.

**Validates: Requirements 10.5**

### Property 9: Independent Noise Composition

*For any* quantum state and any combination of active noise models, applying all noise models sequentially must produce a state that reflects the independent effects of each noise source (no unexpected interference between noise models).

**Validates: Requirements 3.5**

### Property 10: Configuration Export Completeness

*For any* simulator state, exporting the configuration must produce a JSON object containing all required fields: initial_state (with alpha and beta), noise_parameters (T1, T2, depolarizing_rate, readout_error), and simulation_settings (time_step, time_scale, max_time).

**Validates: Requirements 13.3**

### Property 11: Configuration Round-Trip Preservation

*For any* valid simulator configuration, exporting to JSON and then importing the JSON must restore a configuration equivalent to the original (all state vectors and parameters match within numerical precision).

**Validates: Requirements 13.4**

### Property 12: Bra-Ket Notation Formatting

*For any* quantum state, the display formatting function must produce a string containing valid bra-ket notation with the correct coefficients for |0⟩ and |1⟩ components.

**Validates: Requirements 4.5**

### Property 13: Classical Bit Noise Immunity

*For any* classical bit value (0 or 1) and any quantum noise parameters, applying the noise simulation to the classical bit must leave its value unchanged (demonstrating classical stability).

**Validates: Requirements 8.2**

## Error Handling

### Input Validation

**State Initialization Errors**:
- Invalid state type: Return error with list of valid options
- Custom state with invalid angles: Clamp θ to [0, π] and φ to [0, 2π]
- Non-normalized custom amplitudes: Automatically normalize before use

**Noise Parameter Errors**:
- T1 or T2 out of range: Clamp to valid range [0.1 μs, 1000 μs]
- T2 > 2×T1: Automatically set T2 = 2×T1 and log warning
- Negative probabilities: Clamp to 0
- Probabilities > 1: Clamp to 1
- Depolarizing rate > 0.1: Log warning about unphysical regime

**Configuration Import Errors**:
- Malformed JSON: Return error with line number and description
- Missing required fields: Return error listing missing fields
- Invalid field values: Return error with validation details
- Version mismatch: Attempt migration or return compatibility error

### Runtime Error Recovery

**Numerical Instability**:
- State vector norm drift: Renormalize after every operation
- Complex number overflow: Clamp magnitudes to reasonable bounds
- Division by zero in Bloch conversion: Handle zero-norm states as maximally mixed

**Backend Communication Errors**:
- API timeout: Retry up to 3 times with exponential backoff
- Network failure: Display error message and pause simulation
- Invalid response: Log error and maintain previous state

**Visualization Errors**:
- WebGL context loss: Attempt to restore context, fallback to 2D canvas
- Rendering failure: Log error and continue with previous frame
- Animation frame drop: Skip frame and continue (don't block simulation)

### User-Facing Error Messages

All error messages follow this format:
```
[Error Type] Brief description
Details: Specific information about what went wrong
Suggestion: What the user can do to fix it
```

Example:
```
[Configuration Error] Invalid T2 parameter
Details: T2 (50 μs) exceeds the maximum allowed value of 2×T1 (40 μs)
Suggestion: T2 has been automatically adjusted to 40 μs. You can decrease T1 or accept this value.
```

## Testing Strategy

### Dual Testing Approach

The Q-FRAG system requires both unit testing and property-based testing to achieve comprehensive validation coverage:

**Unit Tests** verify specific examples, edge cases, and error conditions:
- Specific state initializations (computational basis states |0⟩, |1⟩ and superposition states |+⟩, |−⟩)
- Boundary conditions (T1 = 0, T2 = 0, probability = 0 or 1)
- Error handling paths (invalid inputs, malformed JSON, out-of-range parameters)
- Integration points between components (API contract validation, data format consistency)

**Property-Based Tests** verify universal properties across the entire input space:
- State normalization preservation after arbitrary noise sequences
- Bloch sphere coordinate validity for randomly generated states
- T1/T2 monotonic decay behavior over extended time periods
- Configuration round-trip preservation (export-import equivalence)
- Noise model independence and composability

These complementary approaches provide comprehensive coverage: unit tests identify concrete bugs in specific scenarios, while property-based tests verify general correctness across the continuous input space through randomized testing.

### Property-Based Testing Configuration

**Framework Selection**:
- Python backend: Use `hypothesis` library for property-based testing
- TypeScript frontend: Use `fast-check` library for property-based testing

**Test Configuration**:
- Minimum 100 iterations per property test (due to randomization)
- Each property test must include a comment tag referencing the design document
- Tag format: `# Feature: quantum-fragility-simulator, Property N: [property description]`

**Example Property Test Structure**:
```python
from hypothesis import given, strategies as st
import numpy as np

@given(
    alpha=st.complex_numbers(min_magnitude=0, max_magnitude=1),
    beta=st.complex_numbers(min_magnitude=0, max_magnitude=1),
    T1=st.floats(min_value=1.0, max_value=1000.0),
    dt=st.floats(min_value=0.01, max_value=1.0)
)
def test_t1_relaxation_monotonic_decay(alpha, beta, T1, dt):
    """
    Feature: quantum-fragility-simulator, Property 4: T1 Relaxation Monotonic Decay
    
    For any initial quantum state with non-zero excited state population,
    applying T1 relaxation over time must monotonically decrease |beta|^2.
    """
    # Normalize initial state
    norm = np.sqrt(abs(alpha)**2 + abs(beta)**2)
    if norm < 1e-10:
        return  # Skip degenerate case
    
    alpha, beta = alpha / norm, beta / norm
    initial_excited_pop = abs(beta)**2
    
    # Apply T1 relaxation
    state = QuantumState(alpha, beta, coherence=1.0, timestamp=0.0)
    noise_model = T1Relaxation()
    final_state = noise_model.apply(state, dt, {'T1': T1})
    
    final_excited_pop = abs(final_state.beta)**2
    
    # Property: excited state population must decrease or stay the same
    assert final_excited_pop <= initial_excited_pop + 1e-10  # Small tolerance for numerical error
```

### Unit Test Coverage

**Core Simulation Engine** (target: 90% coverage):
- State initialization for all predefined states
- Each noise model with zero, small, and large parameters
- Time evolution with single and multiple noise sources
- Edge cases: pure states, maximally mixed states, basis states

**API Endpoints** (target: 85% coverage):
- Valid requests with typical parameters
- Invalid requests (malformed JSON, missing fields)
- Boundary values (min/max parameters)
- Error responses

**Visualization Module** (target: 70% coverage):
- Bloch coordinate conversion for known states
- Color mapping for coherence values
- State formatting for display

**Configuration Management** (target: 95% coverage):
- Export with various simulator states
- Import with valid and invalid JSON
- Round-trip preservation
- Version compatibility

### Integration Testing

**End-to-End Scenarios**:
1. User prepares |+⟩ state, applies T2 dephasing, observes coherence loss
2. User prepares |1⟩ state, applies T1 relaxation, observes decay to |0⟩
3. User enables demo mode, verifies all stages execute correctly
4. User exports configuration, modifies parameters, imports, verifies restoration

**Performance Testing**:
- Measure API response time for state evolution (target: <50ms)
- Measure frontend update latency (target: <100ms)
- Measure visualization frame rate (target: >30 FPS)
- Load testing: 100 concurrent users (if deployed as shared service)

### Test Data Generation

**Quantum State Generators**:
```python
def generate_random_pure_state():
    """Generate random pure state uniformly on Bloch sphere."""
    theta = np.random.uniform(0, np.pi)
    phi = np.random.uniform(0, 2 * np.pi)
    alpha = np.cos(theta / 2)
    beta = np.exp(1j * phi) * np.sin(theta / 2)
    return alpha, beta

def generate_random_mixed_state():
    """Generate random mixed state inside Bloch sphere."""
    alpha, beta = generate_random_pure_state()
    purity = np.random.uniform(0, 1)
    # Mix with maximally mixed state
    return alpha, beta, purity
```

**Noise Parameter Generators**:
```python
def generate_realistic_noise_params():
    """Generate physically realistic noise parameters."""
    T1 = np.random.uniform(10, 100)  # microseconds
    T2 = np.random.uniform(5, min(50, 2 * T1))  # Respect T2 <= 2*T1
    depolarizing_rate = np.random.uniform(0, 0.05)
    readout_error = np.random.uniform(0, 0.1)
    return {'T1': T1, 'T2': T2, 'depolarizing_rate': depolarizing_rate, 'readout_error': readout_error}
```

### Continuous Integration

**CI Pipeline**:
1. Lint and format check (Python: black, flake8; TypeScript: eslint, prettier)
2. Unit tests with coverage report
3. Property-based tests (100 iterations per property)
4. Integration tests
5. Build frontend and backend
6. Deploy to staging environment
7. Run smoke tests on staging

**Quality Gates**:
- All tests must pass
- Code coverage must be ≥80% overall
- No critical security vulnerabilities (run `npm audit`, `safety check`)
- Performance tests must meet latency targets

## Implementation Notes

### Accuracy vs. Performance Tradeoffs

**Computational Simplifications**:

1. **State Vector vs. Density Matrix Representation**: The system employs state vectors augmented with a coherence metric instead of full 2×2 density matrices. This reduces memory requirements from O(4) to O(2) complex numbers but restricts the simulator to single-qubit systems without classical mixtures.

2. **Discrete Time Stepping**: The simulator uses discrete time evolution with fixed time steps (dt = 0.1 μs) rather than continuous integration of differential equations. This introduces discretization error proportional to dt but enables deterministic real-time performance.

3. **Sequential Independent Noise Application**: Noise sources are applied sequentially and independently rather than solving the combined Lindblad master equation. This approximation is valid in the weak noise regime where noise channels do not significantly interfere.

4. **Probabilistic Sampling**: The system samples from noise probability distributions rather than computing exact quantum channel transformations. This introduces statistical variation but reduces computational complexity from O(n²) to O(n) for n-dimensional state spaces.

5. **Simplified T2 Dephasing Model**: T2 dephasing is modeled through stochastic phase perturbations rather than solving the full pure dephasing equation. This captures qualitative exponential decay behavior while remaining computationally inexpensive.

**Validity Regime and Limitations**:

These approximations break down under the following conditions:
- Strong noise regimes where depolarizing rate exceeds 10% per time step
- Ultra-short time scales where dt < 0.01 μs (discretization error dominates)
- Scenarios requiring precise quantitative predictions (use Qiskit Aer or QuTiP instead)
- Multi-qubit entangled systems (requires full density matrix formalism)
- Non-Markovian dynamics with memory effects

**Comparison to Production-Grade Simulators**:

- **Qiskit Aer**: Employs full density matrix simulation with exact quantum channel calculations. Supports multi-qubit systems up to ~30 qubits. Computational cost is 100-1000× higher but provides quantitative accuracy suitable for algorithm development.

- **QuTiP**: Solves the Lindblad master equation numerically for open quantum systems. Supports arbitrary Hamiltonians and time-dependent noise. Computational cost is 1000× higher but achieves research-grade accuracy for quantum optics and condensed matter physics.

- **Q-FRAG**: Uses rule-based approximations restricted to single-qubit systems. Achieves qualitatively correct behavior with real-time performance. Suitable for educational demonstrations and conceptual exploration, not for quantitative research or algorithm validation.

### Extension Points

**Future Multi-Qubit Support**:
- Replace `QuantumState` with `MultiQubitState` using full state vector
- Extend Bloch sphere visualization to multi-qubit representations (e.g., Q-sphere)
- Implement two-qubit gates (CNOT, CZ) and entanglement visualization
- Add noise models for crosstalk and correlated errors

**Qiskit Hardware Integration**:
- Add API endpoint to fetch real device noise parameters from IBM Quantum
- Map device calibration data to Q-FRAG noise parameters
- Display comparison: "Your simulation vs. real IBM quantum computer"
- Allow users to export circuits to Qiskit for execution on real hardware

**AI Tutor Module**:
- Integrate LLM-based tutor that explains quantum concepts
- Provide personalized learning paths based on user interactions
- Generate custom exercises and challenges
- Offer hints when users struggle with concepts

**Advanced Noise Models**:
- Non-Markovian noise (memory effects)
- Correlated noise between qubits
- 1/f noise and other realistic noise spectra
- Gate-dependent noise models

### Deployment Architecture

**Development Environment**:
```
Frontend: npm run dev (Vite dev server on localhost:5173)
Backend: python app.py (Flask dev server on localhost:5000)
```

**Production Deployment**:
```
Frontend: Static hosting on Vercel/Netlify
Backend: Serverless functions (AWS Lambda/Google Cloud Functions)
API Gateway: AWS API Gateway or Google Cloud Endpoints
CDN: CloudFlare for global distribution
```

**Scaling Considerations**:
- Backend is stateless, can scale horizontally
- Each simulation is independent, no shared state
- Consider caching common state evolutions
- For high traffic, add Redis cache for API responses

### Security Considerations

**Input Validation**:
- Sanitize all user inputs before processing
- Limit JSON payload size to prevent DoS
- Rate limit API requests (e.g., 100 requests/minute per IP)
- Validate all numerical inputs are finite and in valid ranges

**Data Privacy**:
- No user data is stored (stateless system)
- Configuration exports contain only simulation parameters
- No authentication required (public educational tool)
- HTTPS required for all API communication

**Dependency Security**:
- Regular updates of npm and pip packages
- Automated vulnerability scanning (Dependabot, Snyk)
- Pin dependency versions for reproducibility
- Review all third-party libraries before inclusion

## Conclusion

The Q-FRAG Interactive Quantum Fragility Simulator provides an accessible, browser-based platform for exploring quantum decoherence and noise effects in single-qubit systems. By prioritizing interactivity and educational value over computational precision, the system transforms abstract quantum mechanics concepts into tangible, visual experiences for students and researchers.

The design employs a modular three-tier architecture with clear separation between computation, visualization, and user interface layers. This architectural approach enables future extensions to multi-qubit systems and advanced noise models while preserving the core simplicity required for a rapid-development hackathon prototype.

**Key Technical Contributions**:
- Rule-based noise models achieving sub-100ms response times on standard laptop hardware
- Hybrid state vector plus coherence representation enabling efficient single-qubit simulation
- Plugin architecture supporting extensible noise model development
- Comprehensive property-based testing strategy ensuring correctness across the input space

**Appropriate Use Cases**:
- Educational demonstrations of quantum decoherence phenomena
- Classroom instruction on quantum error sources and mitigation strategies
- Initial exploration of quantum fragility concepts for newcomers to quantum computing
- Rapid prototyping of educational quantum mechanics visualizations

**Limitations and Transition Path**:
The system is explicitly designed for qualitative education rather than quantitative research. Users requiring precise numerical predictions, multi-qubit simulations, or quantum algorithm development should transition to production-grade simulators such as Qiskit Aer (for quantum circuit simulation) or QuTiP (for open quantum systems research). Q-FRAG serves as an accessible entry point that builds intuition before engaging with these more complex tools.
