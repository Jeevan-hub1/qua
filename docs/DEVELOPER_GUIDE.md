# Q-FRAG Developer Guide

## Interactive Quantum Fragility Simulator

This guide provides technical documentation for developers who want to understand, modify, or extend the Q-FRAG quantum fragility simulator.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Development Setup](#development-setup)
3. [Project Structure](#project-structure)
4. [Backend Architecture](#backend-architecture)
5. [Frontend Architecture](#frontend-architecture)
6. [API Documentation](#api-documentation)
7. [Testing Strategy](#testing-strategy)
8. [Extension Points](#extension-points)
9. [Performance Optimization](#performance-optimization)
10. [Deployment](#deployment)
11. [Contributing Guidelines](#contributing-guidelines)

## Architecture Overview

### System Design

Q-FRAG employs a three-tier architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                     Browser Environment                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              React UI Component                        │ │
│  │  - State preparation controls                          │ │
│  │  - Noise parameter sliders                             │ │
│  │  - Simulation controls (play/pause/reset)              │ │
│  └─────────────────┬──────────────────────────────────────┘ │
│                    │ REST API (JSON)                        │
│  ┌─────────────────▼──────────────────────────────────────┐ │
│  │         Three.js Visualization Module                  │ │
│  │  - 3D Bloch sphere rendering (WebGL)                   │ │
│  │  - State vector animation                              │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                           │
                           │ HTTP
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                   Python Flask Backend                       │
│  ┌────────────────────────────────────────────────────────┐ │
│  │           Simulation Engine Core                       │ │
│  │  - State Vector Manager                                │ │
│  │  - Noise Model Plugins                                 │ │
│  │  - Time Evolution Engine                               │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

**Frontend**
- React 18+ with TypeScript
- Three.js for 3D visualization
- Vite for build tooling
- CSS Modules for styling

**Backend**
- Python 3.9+
- Flask for REST API
- NumPy for numerical computation
- Hypothesis for property-based testing

**Testing**
- Backend: pytest, hypothesis
- Frontend: Vitest, React Testing Library, fast-check


## Development Setup

### Prerequisites

- Node.js 16+ and npm
- Python 3.9+
- Git
- Modern web browser with WebGL support

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run development server
python app.py
```

The backend will start on `http://localhost:5000`

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will start on `http://localhost:5173`

### Running Tests

**Backend Tests**
```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_quantum_state.py

# Run property-based tests with statistics
pytest --hypothesis-show-statistics
```

**Frontend Tests**
```bash
cd frontend

# Run all tests
npm test

# Run with coverage
npm run test:coverage

# Run specific test file
npm test -- src/tests/BlochSphereRenderer.test.tsx
```


## Project Structure

### Backend Structure

```
backend/
├── app.py                      # Flask application entry point
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Pytest configuration
├── app/
│   ├── __init__.py
│   ├── state_initialization.py # State preparation functions
│   ├── time_evolution_engine.py # Time evolution orchestration
│   ├── configuration.py        # Config export/import
│   ├── state_cache.py          # Response caching
│   └── optimized_evolution.py  # Performance optimizations
├── models/
│   ├── __init__.py
│   └── quantum_state.py        # QuantumState class
├── noise/
│   ├── __init__.py
│   ├── noise_model.py          # Abstract base class
│   ├── noise_registry.py       # Plugin registration
│   ├── t1_relaxation.py        # T1 noise model
│   ├── t2_dephasing.py         # T2 noise model
│   ├── depolarizing_noise.py   # Depolarizing noise model
│   ├── readout_error.py        # Readout error model
│   └── noise_config.json       # Noise model configuration
├── api/
│   ├── __init__.py
│   ├── state_endpoints.py      # REST API endpoints
│   ├── rate_limiter.py         # Rate limiting middleware
│   └── logging_middleware.py   # Request logging
└── tests/
    ├── __init__.py
    ├── conftest.py             # Pytest fixtures
    ├── test_quantum_state.py
    ├── test_state_initialization.py
    ├── test_t1_relaxation.py
    ├── test_t2_dephasing.py
    ├── test_depolarizing_noise.py
    ├── test_readout_error.py
    ├── test_time_evolution_engine.py
    ├── test_configuration.py
    ├── test_configuration_import.py
    └── test_state_endpoints.py
```

### Frontend Structure

```
frontend/
├── package.json                # npm dependencies
├── vite.config.ts              # Vite configuration
├── tsconfig.json               # TypeScript configuration
├── index.html                  # HTML entry point
├── src/
│   ├── main.tsx                # React entry point
│   ├── App.tsx                 # Main application component
│   ├── App.module.css          # Application styles
│   ├── components/
│   │   ├── BlochSphereRenderer.tsx
│   │   ├── StatePreparationPanel.tsx
│   │   ├── NoiseControlPanel.tsx
│   │   ├── SimulationControls.tsx
│   │   ├── ClassicalComparisonPanel.tsx
│   │   ├── DemoMode.tsx
│   │   ├── InfoPanel.tsx
│   │   ├── AccuracyInfoPanel.tsx
│   │   ├── Tooltip.tsx
│   │   └── *.module.css        # Component-specific styles
│   ├── services/
│   │   ├── api.ts              # Backend API client
│   │   └── index.ts
│   ├── types/
│   │   └── index.ts            # TypeScript type definitions
│   └── tests/
│       ├── BlochSphereRenderer.test.tsx
│       ├── StatePreparationPanel.test.tsx
│       ├── NoiseControlPanel.test.tsx
│       ├── SimulationControls.test.tsx
│       ├── ClassicalComparisonPanel.test.tsx
│       ├── DemoMode.test.tsx
│       ├── api.test.ts
│       └── api.property.test.ts
└── docs/
    ├── state-vector-animation.md
    └── accuracy-and-limitations.md
```


## Backend Architecture

### Core Components

#### QuantumState Class

The fundamental data structure representing a single-qubit quantum state:

```python
class QuantumState:
    """Represents a single-qubit quantum state."""
    
    def __init__(self, alpha: complex, beta: complex, 
                 coherence: float = 1.0, timestamp: float = 0.0):
        """
        Initialize quantum state.
        
        Args:
            alpha: Amplitude of |0⟩ component
            beta: Amplitude of |1⟩ component
            coherence: Purity measure [0, 1]
            timestamp: Simulation time in microseconds
        """
        self.alpha = alpha
        self.beta = beta
        self.coherence = coherence
        self.timestamp = timestamp
        self.normalize()
    
    def normalize(self) -> None:
        """Ensure |alpha|² + |beta|² = 1"""
        norm = np.sqrt(abs(self.alpha)**2 + abs(self.beta)**2)
        if norm > 1e-10:
            self.alpha /= norm
            self.beta /= norm
    
    def to_bloch_vector(self) -> tuple[float, float, float]:
        """Convert to Bloch sphere coordinates (x, y, z)"""
        x = 2 * (self.alpha.conjugate() * self.beta).real
        y = 2 * (self.alpha.conjugate() * self.beta).imag
        z = abs(self.alpha)**2 - abs(self.beta)**2
        return (x, y, z)
    
    def measure(self, readout_error: float = 0.0) -> int:
        """Perform measurement with optional readout error"""
        prob_zero = abs(self.alpha)**2
        outcome = 0 if np.random.random() < prob_zero else 1
        
        # Apply readout error
        if np.random.random() < readout_error:
            outcome = 1 - outcome
        
        return outcome
    
    def copy(self) -> 'QuantumState':
        """Create a deep copy of the state"""
        return QuantumState(self.alpha, self.beta, 
                          self.coherence, self.timestamp)
```

#### Noise Model Plugin Architecture

All noise models implement the `NoiseModel` abstract base class:

```python
from abc import ABC, abstractmethod

class NoiseModel(ABC):
    """Abstract base class for all noise models."""
    
    @abstractmethod
    def apply(self, state: QuantumState, dt: float, 
              params: dict) -> QuantumState:
        """
        Apply noise to quantum state for time step dt.
        
        Args:
            state: Current quantum state
            dt: Time step duration in microseconds
            params: Noise-specific parameters
            
        Returns:
            Updated quantum state after noise application
        """
        pass
```

**Example: T1 Relaxation**

```python
class T1Relaxation(NoiseModel):
    """Models energy decay from |1⟩ to |0⟩."""
    
    def apply(self, state: QuantumState, dt: float, 
              params: dict) -> QuantumState:
        T1 = params.get('T1', float('inf'))
        
        if T1 == float('inf'):
            return state
        
        # Decay probability
        p_decay = 1 - np.exp(-dt / T1)
        
        # Stochastic transition
        if np.random.random() < p_decay:
            # Transfer some population from |1⟩ to |0⟩
            transfer = abs(state.beta)**2 * p_decay
            state.alpha += np.sqrt(transfer)
            state.beta *= np.sqrt(1 - p_decay)
        
        # Update coherence
        state.coherence *= np.exp(-dt / (2 * T1))
        
        return state
```


#### Time Evolution Engine

Orchestrates the application of noise models:

```python
class TimeEvolutionEngine:
    """Manages simulation time progression and noise application."""
    
    def __init__(self, dt: float = 0.1):
        self.dt = dt
        self.noise_models: list[NoiseModel] = []
    
    def register_noise(self, noise: NoiseModel) -> None:
        """Add a noise model to the simulation."""
        self.noise_models.append(noise)
    
    def evolve(self, state: QuantumState, 
               noise_params: dict) -> QuantumState:
        """Evolve state forward by one time step."""
        new_state = state.copy()
        
        # Apply all noise models sequentially
        for noise_model in self.noise_models:
            new_state = noise_model.apply(new_state, self.dt, noise_params)
        
        # Ensure normalization
        new_state.normalize()
        
        # Increment timestamp
        new_state.timestamp += self.dt
        
        return new_state
```

### API Endpoints

#### POST /api/state/initialize

Initialize a quantum state.

**Request:**
```json
{
    "state_type": "custom",
    "theta": 1.57,
    "phi": 0.0
}
```

**Response:**
```json
{
    "state": {
        "alpha": {"real": 0.707, "imag": 0.0},
        "beta": {"real": 0.707, "imag": 0.0},
        "coherence": 1.0,
        "timestamp": 0.0
    },
    "bloch_coords": {"x": 1.0, "y": 0.0, "z": 0.0}
}
```

#### POST /api/state/evolve

Evolve a quantum state under noise.

**Request:**
```json
{
    "current_state": {
        "alpha": {"real": 0.707, "imag": 0.0},
        "beta": {"real": 0.707, "imag": 0.0},
        "coherence": 1.0,
        "timestamp": 0.0
    },
    "noise_params": {
        "T1": 50.0,
        "T2": 30.0,
        "depolarizing_rate": 0.01,
        "readout_error": 0.05
    },
    "num_steps": 10
}
```

**Response:**
```json
{
    "final_state": {
        "alpha": {"real": 0.705, "imag": 0.0},
        "beta": {"real": 0.709, "imag": 0.02},
        "coherence": 0.95,
        "timestamp": 1.0
    },
    "bloch_coords": {"x": 0.98, "y": 0.03, "z": 0.01}
}
```

#### POST /api/state/measure

Perform measurements on a quantum state.

**Request:**
```json
{
    "state": {
        "alpha": {"real": 0.707, "imag": 0.0},
        "beta": {"real": 0.707, "imag": 0.0},
        "coherence": 1.0,
        "timestamp": 0.0
    },
    "readout_error": 0.05,
    "num_shots": 1000
}
```

**Response:**
```json
{
    "outcomes": {"0": 523, "1": 477},
    "probabilities": {"0": 0.523, "1": 0.477}
}
```


## Frontend Architecture

### Component Hierarchy

```
App
├── StatePreparationPanel
│   └── Tooltip (multiple)
├── NoiseControlPanel
│   ├── Tooltip (multiple)
│   └── InfoPanel
├── BlochSphereRenderer
│   └── Three.js Scene
├── SimulationControls
│   └── Tooltip (multiple)
├── ClassicalComparisonPanel
│   └── Toggle
├── DemoMode
│   └── Stage Descriptions
├── AccuracyInfoPanel
│   └── External Links
└── Configuration Controls
    ├── Export Button
    └── Import Button
```

### Key Components

#### BlochSphereRenderer

Renders the 3D Bloch sphere using Three.js:

```typescript
interface BlochSphereRendererProps {
  state: QuantumState;
  width?: number;
  height?: number;
}

const BlochSphereRenderer: React.FC<BlochSphereRendererProps> = ({
  state,
  width = 600,
  height = 600
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const sceneRef = useRef<THREE.Scene | null>(null);
  const stateVectorRef = useRef<THREE.ArrowHelper | null>(null);

  useEffect(() => {
    // Initialize Three.js scene
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    
    // Add sphere geometry
    const sphereGeometry = new THREE.SphereGeometry(1, 32, 32);
    const sphereMaterial = new THREE.MeshPhongMaterial({
      color: 0x4488ff,
      transparent: true,
      opacity: 0.3
    });
    const sphere = new THREE.Mesh(sphereGeometry, sphereMaterial);
    scene.add(sphere);
    
    // Add axes
    const axesHelper = new THREE.AxesHelper(1.2);
    scene.add(axesHelper);
    
    // Add state vector arrow
    const direction = new THREE.Vector3(
      state.bloch_coords.x,
      state.bloch_coords.y,
      state.bloch_coords.z
    ).normalize();
    const origin = new THREE.Vector3(0, 0, 0);
    const length = Math.sqrt(
      state.bloch_coords.x ** 2 +
      state.bloch_coords.y ** 2 +
      state.bloch_coords.z ** 2
    );
    const arrowColor = getCoherenceColor(state.coherence);
    const arrow = new THREE.ArrowHelper(
      direction,
      origin,
      length,
      arrowColor
    );
    scene.add(arrow);
    stateVectorRef.current = arrow;
    
    // Setup camera and controls
    camera.position.set(2, 2, 2);
    camera.lookAt(0, 0, 0);
    
    // Animation loop
    const animate = () => {
      requestAnimationFrame(animate);
      renderer.render(scene, camera);
    };
    animate();
    
    return () => {
      renderer.dispose();
    };
  }, []);

  useEffect(() => {
    // Update state vector when state changes
    if (stateVectorRef.current) {
      const direction = new THREE.Vector3(
        state.bloch_coords.x,
        state.bloch_coords.y,
        state.bloch_coords.z
      ).normalize();
      const length = Math.sqrt(
        state.bloch_coords.x ** 2 +
        state.bloch_coords.y ** 2 +
        state.bloch_coords.z ** 2
      );
      stateVectorRef.current.setDirection(direction);
      stateVectorRef.current.setLength(length);
      stateVectorRef.current.setColor(
        getCoherenceColor(state.coherence)
      );
    }
  }, [state]);

  return <div ref={containerRef} />;
};
```

#### API Service Layer

Handles all backend communication:

```typescript
// src/services/api.ts

export interface QuantumState {
  alpha: { real: number; imag: number };
  beta: { real: number; imag: number };
  coherence: number;
  timestamp: number;
}

export interface NoiseParameters {
  T1: number;
  T2: number;
  depolarizing_rate: number;
  readout_error: number;
}

const API_BASE_URL = 'http://localhost:5000/api';
const REQUEST_TIMEOUT = 5000; // 5 seconds

export async function initializeState(
  stateType: string,
  customParams?: { theta: number; phi: number }
): Promise<{ state: QuantumState; bloch_coords: { x: number; y: number; z: number } }> {
  const response = await fetch(`${API_BASE_URL}/state/initialize`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ state_type: stateType, ...customParams }),
    signal: AbortSignal.timeout(REQUEST_TIMEOUT)
  });
  
  if (!response.ok) {
    throw new Error(`Failed to initialize state: ${response.statusText}`);
  }
  
  return response.json();
}

export async function evolveState(
  currentState: QuantumState,
  noiseParams: NoiseParameters,
  numSteps: number = 1
): Promise<{ final_state: QuantumState; bloch_coords: { x: number; y: number; z: number } }> {
  const response = await fetch(`${API_BASE_URL}/state/evolve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      current_state: currentState,
      noise_params: noiseParams,
      num_steps: numSteps
    }),
    signal: AbortSignal.timeout(REQUEST_TIMEOUT)
  });
  
  if (!response.ok) {
    throw new Error(`Failed to evolve state: ${response.statusText}`);
  }
  
  return response.json();
}
```


## Testing Strategy

### Backend Testing

#### Unit Tests

Test individual components in isolation:

```python
# tests/test_quantum_state.py

def test_state_normalization():
    """Test that states are automatically normalized."""
    state = QuantumState(alpha=3+0j, beta=4+0j)
    
    norm_squared = abs(state.alpha)**2 + abs(state.beta)**2
    assert abs(norm_squared - 1.0) < 1e-10

def test_bloch_vector_conversion():
    """Test conversion to Bloch sphere coordinates."""
    # |0⟩ state should be at north pole
    state = QuantumState(alpha=1+0j, beta=0+0j)
    x, y, z = state.to_bloch_vector()
    
    assert abs(x) < 1e-10
    assert abs(y) < 1e-10
    assert abs(z - 1.0) < 1e-10
```

#### Property-Based Tests

Test universal properties across random inputs:

```python
# tests/test_configuration.py

from hypothesis import given, strategies as st

@given(
    alpha_real=st.floats(min_value=-1.0, max_value=1.0),
    alpha_imag=st.floats(min_value=-1.0, max_value=1.0),
    beta_real=st.floats(min_value=-1.0, max_value=1.0),
    beta_imag=st.floats(min_value=-1.0, max_value=1.0),
    T1=st.floats(min_value=1.0, max_value=1000.0),
    T2=st.floats(min_value=0.5, max_value=500.0)
)
def test_export_completeness_property(
    alpha_real, alpha_imag, beta_real, beta_imag, T1, T2
):
    """
    Feature: quantum-fragility-simulator, Property 10: Configuration Export Completeness
    
    For any simulator state, exporting the configuration must produce a JSON object
    containing all required fields.
    """
    # Normalize state
    alpha = complex(alpha_real, alpha_imag)
    beta = complex(beta_real, beta_imag)
    norm = np.sqrt(abs(alpha)**2 + abs(beta)**2)
    
    if norm < 1e-10:
        return  # Skip degenerate case
    
    alpha, beta = alpha / norm, beta / norm
    
    # Create state
    state = QuantumState(alpha, beta)
    
    # Ensure T2 <= 2*T1
    T2 = min(T2, 2 * T1)
    
    noise_params = {
        'T1': T1,
        'T2': T2,
        'depolarizing_rate': 0.01,
        'readout_error': 0.05
    }
    
    # Export configuration
    config = export_configuration(state, noise_params)
    
    # Verify all required fields present
    assert 'version' in config
    assert 'initial_state' in config
    assert 'noise_parameters' in config
    assert 'simulation_settings' in config
    
    assert 'alpha' in config['initial_state']
    assert 'beta' in config['initial_state']
    assert 'T1' in config['noise_parameters']
    assert 'T2' in config['noise_parameters']
```

### Frontend Testing

#### Component Tests

Test React components with React Testing Library:

```typescript
// src/tests/StatePreparationPanel.test.tsx

import { render, screen, fireEvent } from '@testing-library/react';
import { StatePreparationPanel } from '../components/StatePreparationPanel';

describe('StatePreparationPanel', () => {
  it('renders all preset state buttons', () => {
    render(<StatePreparationPanel onStateSelect={jest.fn()} />);
    
    expect(screen.getByText('|0⟩')).toBeInTheDocument();
    expect(screen.getByText('|1⟩')).toBeInTheDocument();
    expect(screen.getByText('|+⟩')).toBeInTheDocument();
    expect(screen.getByText('|−⟩')).toBeInTheDocument();
  });

  it('calls onStateSelect when button clicked', () => {
    const mockOnStateSelect = jest.fn();
    render(<StatePreparationPanel onStateSelect={mockOnStateSelect} />);
    
    fireEvent.click(screen.getByText('|+⟩'));
    
    expect(mockOnStateSelect).toHaveBeenCalledWith('|+>');
  });

  it('updates theta slider value', () => {
    render(<StatePreparationPanel onStateSelect={jest.fn()} />);
    
    const thetaSlider = screen.getByLabelText('θ (theta)');
    fireEvent.change(thetaSlider, { target: { value: '90' } });
    
    expect(thetaSlider).toHaveValue('90');
  });
});
```

#### Property-Based Tests

Test API client with random inputs:

```typescript
// src/tests/api.property.test.ts

import fc from 'fast-check';
import { initializeState, evolveState } from '../services/api';

describe('API Property Tests', () => {
  it('initializeState returns normalized state', async () => {
    await fc.assert(
      fc.asyncProperty(
        fc.double({ min: 0, max: Math.PI }),
        fc.double({ min: 0, max: 2 * Math.PI }),
        async (theta, phi) => {
          const result = await initializeState('custom', { theta, phi });
          
          const normSquared =
            result.state.alpha.real ** 2 +
            result.state.alpha.imag ** 2 +
            result.state.beta.real ** 2 +
            result.state.beta.imag ** 2;
          
          expect(Math.abs(normSquared - 1.0)).toBeLessThan(1e-6);
        }
      ),
      { numRuns: 100 }
    );
  });
});
```


## Extension Points

### Adding New Noise Models

1. **Create a new noise model class**:

```python
# noise/amplitude_damping.py

from noise.noise_model import NoiseModel
from models.quantum_state import QuantumState
import numpy as np

class AmplitudeDamping(NoiseModel):
    """Models amplitude damping channel."""
    
    def apply(self, state: QuantumState, dt: float, 
              params: dict) -> QuantumState:
        """
        Apply amplitude damping noise.
        
        Args:
            params: {'gamma': damping_rate}
        """
        gamma = params.get('gamma', 0.0)
        
        if gamma == 0.0:
            return state
        
        # Kraus operators for amplitude damping
        p = 1 - np.exp(-gamma * dt)
        
        # Apply damping
        new_alpha = state.alpha + np.sqrt(p) * state.beta
        new_beta = np.sqrt(1 - p) * state.beta
        
        state.alpha = new_alpha
        state.beta = new_beta
        state.normalize()
        
        return state
```

2. **Register the noise model**:

```python
# noise/noise_registry.py

from noise.amplitude_damping import AmplitudeDamping

def register_all_noise_models():
    """Register all available noise models."""
    registry = NoiseRegistry()
    registry.register('t1_relaxation', T1Relaxation)
    registry.register('t2_dephasing', T2Dephasing)
    registry.register('depolarizing', DepolarizingNoise)
    registry.register('readout_error', ReadoutError)
    registry.register('amplitude_damping', AmplitudeDamping)  # New model
    return registry
```

3. **Add to configuration**:

```json
// noise/noise_config.json
{
  "available_noise_models": [
    {
      "name": "amplitude_damping",
      "display_name": "Amplitude Damping",
      "parameters": [
        {
          "name": "gamma",
          "display_name": "Damping Rate",
          "min": 0.0,
          "max": 1.0,
          "default": 0.01,
          "unit": "per μs"
        }
      ]
    }
  ]
}
```

4. **Add UI controls** (frontend):

```typescript
// Add slider to NoiseControlPanel.tsx
<div className={styles.control}>
  <label htmlFor="gamma">Amplitude Damping Rate</label>
  <input
    type="range"
    id="gamma"
    min="0"
    max="1"
    step="0.01"
    value={noiseParams.gamma}
    onChange={(e) => handleParamChange('gamma', parseFloat(e.target.value))}
  />
  <span>{noiseParams.gamma.toFixed(3)} per μs</span>
</div>
```

### Multi-Qubit Extension

To extend Q-FRAG to support multi-qubit systems:

1. **Replace QuantumState with MultiQubitState**:

```python
class MultiQubitState:
    """Represents an n-qubit quantum state."""
    
    def __init__(self, num_qubits: int):
        self.num_qubits = num_qubits
        self.state_vector = np.zeros(2**num_qubits, dtype=complex)
        self.state_vector[0] = 1.0  # Initialize to |00...0⟩
    
    def apply_gate(self, gate: np.ndarray, target_qubits: list[int]):
        """Apply quantum gate to target qubits."""
        # Implement gate application logic
        pass
    
    def measure(self, qubit_indices: list[int]) -> list[int]:
        """Measure specified qubits."""
        # Implement measurement logic
        pass
```

2. **Update visualization** to use Q-sphere or other multi-qubit representation

3. **Add two-qubit gates** (CNOT, CZ, etc.)

4. **Implement entanglement metrics** (concurrence, entanglement entropy)

### Qiskit Integration

To integrate with IBM Quantum hardware:

1. **Add Qiskit dependency**:

```bash
pip install qiskit qiskit-ibm-runtime
```

2. **Create hardware data fetcher**:

```python
# app/qiskit_integration.py

from qiskit_ibm_runtime import QiskitRuntimeService

def fetch_device_noise_params(backend_name: str) -> dict:
    """Fetch noise parameters from IBM Quantum device."""
    service = QiskitRuntimeService()
    backend = service.backend(backend_name)
    
    properties = backend.properties()
    
    # Extract T1, T2 from device calibration
    T1_values = [properties.t1(i) for i in range(backend.num_qubits)]
    T2_values = [properties.t2(i) for i in range(backend.num_qubits)]
    
    return {
        'T1': np.mean(T1_values) * 1e6,  # Convert to microseconds
        'T2': np.mean(T2_values) * 1e6,
        'readout_error': np.mean([
            properties.readout_error(i) 
            for i in range(backend.num_qubits)
        ])
    }
```

3. **Add API endpoint**:

```python
@app.route('/api/hardware/noise-params/<backend_name>', methods=['GET'])
def get_hardware_noise_params(backend_name):
    """Get noise parameters from real quantum hardware."""
    try:
        params = fetch_device_noise_params(backend_name)
        return jsonify(params), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```


## Performance Optimization

### Backend Optimization

#### Response Caching

Cache common state evolutions:

```python
# app/state_cache.py

from functools import lru_cache
import hashlib
import json

class StateCache:
    """Cache for state evolution results."""
    
    def __init__(self, max_size: int = 1000):
        self.cache = {}
        self.max_size = max_size
    
    def _hash_request(self, state: QuantumState, 
                     noise_params: dict, num_steps: int) -> str:
        """Generate cache key from request parameters."""
        data = {
            'alpha': {'real': state.alpha.real, 'imag': state.alpha.imag},
            'beta': {'real': state.beta.real, 'imag': state.beta.imag},
            'noise_params': noise_params,
            'num_steps': num_steps
        }
        return hashlib.md5(json.dumps(data, sort_keys=True).encode()).hexdigest()
    
    def get(self, state: QuantumState, noise_params: dict, 
            num_steps: int) -> QuantumState | None:
        """Retrieve cached result if available."""
        key = self._hash_request(state, noise_params, num_steps)
        return self.cache.get(key)
    
    def put(self, state: QuantumState, noise_params: dict, 
            num_steps: int, result: QuantumState):
        """Store result in cache."""
        if len(self.cache) >= self.max_size:
            # Remove oldest entry
            self.cache.pop(next(iter(self.cache)))
        
        key = self._hash_request(state, noise_params, num_steps)
        self.cache[key] = result
```

#### NumPy Optimization

Use vectorized operations:

```python
# Before: Slow loop
for i in range(num_steps):
    state = evolve_one_step(state, noise_params)

# After: Vectorized
states = np.array([state.to_vector() for _ in range(num_steps)])
noise_matrix = compute_noise_matrix(noise_params, num_steps)
final_states = np.dot(noise_matrix, states.T)
```

### Frontend Optimization

#### Three.js Optimization

Reduce draw calls and geometry complexity:

```typescript
// Use instanced rendering for multiple objects
const geometry = new THREE.SphereGeometry(0.05, 16, 16);
const material = new THREE.MeshBasicMaterial({ color: 0xff0000 });
const instancedMesh = new THREE.InstancedMesh(geometry, material, 100);

// Update instances efficiently
const matrix = new THREE.Matrix4();
for (let i = 0; i < 100; i++) {
  matrix.setPosition(positions[i].x, positions[i].y, positions[i].z);
  instancedMesh.setMatrixAt(i, matrix);
}
instancedMesh.instanceMatrix.needsUpdate = true;
```

#### React Optimization

Use memoization to prevent unnecessary re-renders:

```typescript
import { memo, useMemo, useCallback } from 'react';

const BlochSphereRenderer = memo(({ state }: Props) => {
  // Memoize expensive calculations
  const blochCoords = useMemo(() => {
    return calculateBlochCoordinates(state);
  }, [state]);

  // Memoize callbacks
  const handleRotation = useCallback((angle: number) => {
    // Handle rotation
  }, []);

  return <div>{/* Render sphere */}</div>;
});
```

#### Bundle Size Optimization

Code splitting and lazy loading:

```typescript
// Lazy load heavy components
const DemoMode = lazy(() => import('./components/DemoMode'));
const ClassicalComparisonPanel = lazy(() => 
  import('./components/ClassicalComparisonPanel')
);

// Use in component
<Suspense fallback={<div>Loading...</div>}>
  {showDemo && <DemoMode />}
</Suspense>
```

### Performance Monitoring

#### Backend Profiling

```python
import cProfile
import pstats

def profile_evolution():
    """Profile state evolution performance."""
    profiler = cProfile.Profile()
    profiler.enable()
    
    # Run evolution
    state = QuantumState(1+0j, 0+0j)
    for _ in range(1000):
        state = engine.evolve(state, noise_params)
    
    profiler.disable()
    stats = pstats.Stats(profiler)
    stats.sort_stats('cumulative')
    stats.print_stats(20)
```

#### Frontend Performance Monitoring

```typescript
// Monitor frame rate
let lastTime = performance.now();
let frameCount = 0;

function measureFPS() {
  frameCount++;
  const currentTime = performance.now();
  
  if (currentTime >= lastTime + 1000) {
    const fps = Math.round((frameCount * 1000) / (currentTime - lastTime));
    console.log(`FPS: ${fps}`);
    frameCount = 0;
    lastTime = currentTime;
  }
  
  requestAnimationFrame(measureFPS);
}

measureFPS();
```


## Deployment

### Production Build

#### Backend Deployment

**Option 1: AWS Lambda**

```bash
# Install serverless framework
npm install -g serverless

# Create serverless.yml
service: qfrag-backend

provider:
  name: aws
  runtime: python3.9
  region: us-east-1

functions:
  api:
    handler: app.handler
    events:
      - http:
          path: /{proxy+}
          method: ANY
          cors: true

# Deploy
serverless deploy
```

**Option 2: Google Cloud Functions**

```bash
# Deploy to Google Cloud
gcloud functions deploy qfrag-api \
  --runtime python39 \
  --trigger-http \
  --allow-unauthenticated \
  --entry-point app
```

**Option 3: Traditional Server (Gunicorn)**

```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

#### Frontend Deployment

**Option 1: Vercel**

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd frontend
vercel --prod
```

**Option 2: Netlify**

```bash
# Build
cd frontend
npm run build

# Deploy via Netlify CLI
npm install -g netlify-cli
netlify deploy --prod --dir=dist
```

**Option 3: Static Hosting (S3 + CloudFront)**

```bash
# Build
cd frontend
npm run build

# Upload to S3
aws s3 sync dist/ s3://qfrag-frontend --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation \
  --distribution-id YOUR_DISTRIBUTION_ID \
  --paths "/*"
```

### Environment Configuration

#### Backend Environment Variables

```bash
# .env
FLASK_ENV=production
FLASK_DEBUG=False
CORS_ORIGINS=https://qfrag.example.com
RATE_LIMIT=100
CACHE_SIZE=1000
LOG_LEVEL=INFO
```

#### Frontend Environment Variables

```bash
# .env.production
VITE_API_BASE_URL=https://api.qfrag.example.com
VITE_ENABLE_ANALYTICS=true
VITE_SENTRY_DSN=your_sentry_dsn
```

### CI/CD Pipeline

#### GitHub Actions Example

```yaml
# .github/workflows/deploy.yml
name: Deploy Q-FRAG

on:
  push:
    branches: [main]

jobs:
  test-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      - name: Run tests
        run: |
          cd backend
          pytest --cov=. --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v2

  test-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Node.js
        uses: actions/setup-node@v2
        with:
          node-version: 16
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      - name: Run tests
        run: |
          cd frontend
          npm test
      - name: Build
        run: |
          cd frontend
          npm run build

  deploy-backend:
    needs: [test-backend]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to AWS Lambda
        run: |
          cd backend
          serverless deploy

  deploy-frontend:
    needs: [test-frontend]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Vercel
        run: |
          cd frontend
          vercel --prod --token=${{ secrets.VERCEL_TOKEN }}
```

### Monitoring and Logging

#### Backend Monitoring

```python
# app/monitoring.py

import logging
from flask import request
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.before_request
def log_request():
    """Log incoming requests."""
    request.start_time = time.time()
    logger.info(f"Request: {request.method} {request.path}")

@app.after_request
def log_response(response):
    """Log response time."""
    if hasattr(request, 'start_time'):
        duration = time.time() - request.start_time
        logger.info(f"Response: {response.status_code} ({duration:.3f}s)")
    return response

@app.errorhandler(Exception)
def handle_error(error):
    """Log errors."""
    logger.error(f"Error: {str(error)}", exc_info=True)
    return jsonify({'error': 'Internal server error'}), 500
```

#### Frontend Error Tracking

```typescript
// src/services/errorTracking.ts

export function initErrorTracking() {
  window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
    // Send to error tracking service (e.g., Sentry)
    sendErrorToTracking({
      message: event.error.message,
      stack: event.error.stack,
      url: window.location.href
    });
  });

  window.addEventListener('unhandledrejection', (event) => {
    console.error('Unhandled promise rejection:', event.reason);
    sendErrorToTracking({
      message: event.reason.message || 'Unhandled promise rejection',
      stack: event.reason.stack,
      url: window.location.href
    });
  });
}
```


## Contributing Guidelines

### Code Style

#### Python (Backend)

Follow PEP 8 with these tools:

```bash
# Format code
black backend/

# Check style
flake8 backend/

# Type checking
mypy backend/
```

**Style Guidelines:**
- Use type hints for all function signatures
- Maximum line length: 100 characters
- Use docstrings for all public functions and classes
- Follow Google-style docstring format

**Example:**

```python
def evolve_state(
    state: QuantumState,
    noise_params: dict[str, float],
    num_steps: int = 1
) -> QuantumState:
    """
    Evolve quantum state under noise for specified number of steps.
    
    Args:
        state: Initial quantum state
        noise_params: Dictionary of noise parameters (T1, T2, etc.)
        num_steps: Number of time steps to evolve (default: 1)
    
    Returns:
        Final quantum state after evolution
    
    Raises:
        ValueError: If num_steps is negative or noise_params are invalid
    """
    if num_steps < 0:
        raise ValueError("num_steps must be non-negative")
    
    # Implementation
    pass
```

#### TypeScript (Frontend)

Follow Airbnb style guide with these tools:

```bash
# Format code
npm run format

# Check style
npm run lint

# Type checking
npm run type-check
```

**Style Guidelines:**
- Use functional components with hooks
- Prefer const over let
- Use explicit return types for functions
- Use interfaces for props
- Use CSS Modules for styling

**Example:**

```typescript
interface StatePreparationPanelProps {
  onStateSelect: (stateType: string) => void;
  disabled?: boolean;
}

export const StatePreparationPanel: React.FC<StatePreparationPanelProps> = ({
  onStateSelect,
  disabled = false
}) => {
  const handleClick = useCallback((stateType: string): void => {
    if (!disabled) {
      onStateSelect(stateType);
    }
  }, [onStateSelect, disabled]);

  return (
    <div className={styles.panel}>
      {/* Component JSX */}
    </div>
  );
};
```

### Git Workflow

#### Branch Naming

- `feature/description` - New features
- `bugfix/description` - Bug fixes
- `hotfix/description` - Urgent production fixes
- `refactor/description` - Code refactoring
- `docs/description` - Documentation updates

#### Commit Messages

Follow conventional commits format:

```
type(scope): subject

body

footer
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**

```
feat(backend): add amplitude damping noise model

Implement amplitude damping channel as a new noise model.
Includes Kraus operator formulation and integration with
the noise registry.

Closes #123
```

```
fix(frontend): correct Bloch sphere rotation on mobile

Touch events were not properly handled, causing erratic
rotation behavior on mobile devices. Updated event handlers
to use touch coordinates.

Fixes #456
```

### Pull Request Process

1. **Create a feature branch** from `main`
2. **Implement your changes** with tests
3. **Run all tests** and ensure they pass
4. **Update documentation** if needed
5. **Submit pull request** with clear description
6. **Address review comments**
7. **Squash commits** before merging

**PR Template:**

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing performed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tests pass locally
```

### Code Review Guidelines

**For Authors:**
- Keep PRs small and focused
- Provide context in PR description
- Respond to feedback promptly
- Be open to suggestions

**For Reviewers:**
- Review within 24 hours
- Be constructive and respectful
- Focus on code quality and correctness
- Suggest improvements, don't demand perfection

### Testing Requirements

All contributions must include appropriate tests:

**Backend:**
- Unit tests for new functions/classes
- Property-based tests for universal properties
- Integration tests for API endpoints
- Minimum 80% code coverage

**Frontend:**
- Component tests for new UI components
- Integration tests for user workflows
- Property-based tests for complex logic
- Minimum 70% code coverage

### Documentation Requirements

Update documentation for:
- New features or APIs
- Changed behavior
- New configuration options
- Breaking changes

**Required Documentation:**
- Code comments for complex logic
- Docstrings for public functions
- README updates for setup changes
- User guide updates for UI changes

## Additional Resources

### Quantum Computing Resources

- [Qiskit Textbook](https://qiskit.org/textbook/)
- [Nielsen & Chuang: Quantum Computation and Quantum Information](http://mmrc.amss.cas.cn/tlb/201702/W020170224608149940643.pdf)
- [IBM Quantum Learning](https://learning.quantum.ibm.com/)

### Development Tools

- [Flask Documentation](https://flask.palletsprojects.com/)
- [React Documentation](https://react.dev/)
- [Three.js Documentation](https://threejs.org/docs/)
- [Hypothesis Documentation](https://hypothesis.readthedocs.io/)
- [fast-check Documentation](https://fast-check.dev/)

### Related Projects

- [Qiskit](https://qiskit.org/) - IBM's quantum computing framework
- [QuTiP](https://qutip.org/) - Quantum Toolbox in Python
- [Cirq](https://quantumai.google/cirq) - Google's quantum computing framework
- [Q-CTRL](https://q-ctrl.com/) - Quantum control and error suppression

## Support and Community

### Getting Help

- **Documentation**: Start with this guide and the user guide
- **Issues**: Check existing issues on GitHub
- **Discussions**: Join community discussions
- **Email**: Contact the development team

### Reporting Bugs

Include in bug reports:
1. Clear description of the issue
2. Steps to reproduce
3. Expected vs actual behavior
4. Environment details (OS, browser, versions)
5. Screenshots or error messages
6. Minimal reproducible example

### Feature Requests

Include in feature requests:
1. Clear description of the feature
2. Use case and motivation
3. Proposed implementation (if any)
4. Potential impact on existing features
5. Willingness to contribute

## License

Q-FRAG is released under the MIT License. See LICENSE file for details.

## Acknowledgments

This project builds on foundational work in quantum computing education and open-source quantum simulators. Special thanks to the quantum computing community for their contributions to making quantum mechanics accessible.

---

**Version**: 1.0  
**Last Updated**: 2026  
**Maintainers**: Q-FRAG Development Team  
**Repository**: [GitHub URL]  
**Website**: [Project Website]
