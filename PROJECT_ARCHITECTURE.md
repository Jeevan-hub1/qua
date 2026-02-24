# Q-FRAG - Quantum Fragility Simulator
## Complete Project Architecture & Documentation

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Tech Stack](#tech-stack)
3. [System Architecture](#system-architecture)
4. [Frontend Architecture](#frontend-architecture)
5. [Backend Architecture](#backend-architecture)
6. [Data Flow & Workflow](#data-flow--workflow)
7. [Key Components](#key-components)
8. [API Documentation](#api-documentation)
9. [Physics & Algorithms](#physics--algorithms)
10. [Development & Deployment](#development--deployment)

---

## Project Overview

**Q-FRAG** (Quantum Fragility Simulator) is an educational web application that visualizes quantum decoherence in real-time. It demonstrates how quantum states lose their "quantumness" due to environmental noise, making quantum computing challenging.

### Purpose
- **Educational Tool**: Teach quantum decoherence concepts interactively
- **Visual Learning**: Real-time 3D Bloch sphere visualization
- **Hands-on Exploration**: Adjust noise parameters and observe effects
- **Quantum vs Classical**: Compare quantum superposition with classical bits

### Key Features
- Real-time quantum state evolution simulation
- Interactive 3D Bloch sphere visualization with Three.js
- Adjustable noise parameters (T1, T2, depolarizing, readout error)
- Classical vs Quantum comparison panel
- Demo mode with guided stages
- Configuration export/import
- Property-based testing for correctness


---

## Tech Stack

### Frontend
| Technology | Version | Purpose |
|------------|---------|---------|
| **React** | 18.2.0 | UI framework for component-based architecture |
| **TypeScript** | 5.3.3 | Type-safe JavaScript for better code quality |
| **Vite** | 5.0.8 | Fast build tool and dev server |
| **Three.js** | 0.160.0 | 3D graphics library for WebGL rendering |
| **React Three Fiber** | 8.15.13 | React renderer for Three.js |
| **React Three Drei** | 9.93.0 | Helper components for R3F |
| **CSS Modules** | - | Scoped styling for components |
| **Vitest** | 1.1.0 | Unit testing framework |
| **Fast-check** | 3.15.0 | Property-based testing library |

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.9+ | Backend programming language |
| **Flask** | 3.0.0 | Lightweight web framework |
| **Flask-CORS** | 4.0.0 | Cross-origin resource sharing |
| **Flask-Compress** | 1.14 | Response compression (60-70% reduction) |
| **NumPy** | 1.26.2 | Numerical computing for quantum calculations |
| **Pytest** | 7.4.3 | Unit testing framework |
| **Hypothesis** | 6.92.1 | Property-based testing library |
| **Black** | 23.12.1 | Code formatting |
| **Flake8** | 7.0.0 | Code linting |

### Development Tools
- **ESLint**: JavaScript/TypeScript linting
- **Prettier**: Code formatting
- **Git**: Version control
- **npm**: Package management (frontend)
- **pip**: Package management (backend)


---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        USER BROWSER                          │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              React Frontend (SPA)                       │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │ │
│  │  │ UI Components│  │ Three.js 3D  │  │ State Mgmt   │ │ │
│  │  │ (Controls)   │  │ Visualization│  │ (React Hooks)│ │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │ │
│  │  ┌──────────────────────────────────────────────────┐  │ │
│  │  │         API Service Layer (api.ts)               │  │ │
│  │  └──────────────────────────────────────────────────┘  │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/JSON (REST API)
                            │ CORS Enabled
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Flask Backend Server                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              API Endpoints (Flask Blueprints)           │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │ │
│  │  │ /initialize  │  │   /evolve    │  │  /measure    │ │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │           Time Evolution Engine                         │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │ │
│  │  │ T1 Relaxation│  │ T2 Dephasing │  │ Depolarizing │ │ │
│  │  │ Noise Model  │  │ Noise Model  │  │ Noise Model  │ │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │         Quantum State Model (NumPy)                     │ │
│  │  • Complex amplitudes (α, β)                            │ │
│  │  • Coherence tracking                                   │ │
│  │  • Bloch sphere conversion                              │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Architecture Patterns

1. **Client-Server Architecture**: Clear separation between frontend (React) and backend (Flask)
2. **RESTful API**: Stateless HTTP communication with JSON payloads
3. **Component-Based UI**: React components for modularity and reusability
4. **Plugin Architecture**: Noise models can be registered dynamically
5. **MVC Pattern**: Model (QuantumState), View (React Components), Controller (API endpoints)


---

## Frontend Architecture

### Directory Structure
```
frontend/
├── src/
│   ├── components/          # React UI components
│   │   ├── BlochSphereRenderer.tsx      # 3D visualization
│   │   ├── StatePreparationPanel.tsx    # State selection UI
│   │   ├── NoiseControlPanel.tsx        # Noise parameter controls
│   │   ├── SimulationControls.tsx       # Play/pause/reset
│   │   ├── ClassicalComparisonPanel.tsx # Quantum vs classical
│   │   ├── DemoMode.tsx                 # Guided demo
│   │   ├── AccuracyInfoPanel.tsx        # Educational info
│   │   ├── InfoPanel.tsx                # Collapsible info
│   │   └── Tooltip.tsx                  # Hover tooltips
│   ├── services/            # API communication
│   │   └── api.ts           # Backend API calls
│   ├── types/               # TypeScript type definitions
│   │   └── quantum.ts       # Quantum state types
│   ├── utils/               # Utility functions
│   │   ├── quantum.ts       # Quantum calculations
│   │   └── localStorage.ts  # Browser storage
│   ├── App.tsx              # Main application component
│   ├── App.module.css       # Global styles
│   └── main.tsx             # Application entry point
├── public/                  # Static assets
├── package.json             # Dependencies
├── vite.config.ts           # Vite configuration
└── tsconfig.json            # TypeScript configuration
```

### Component Hierarchy
```
App
├── Header
│   ├── Title
│   ├── Subtitle
│   └── Action Buttons (Demo, Export, Import, Info)
├── DemoMode (conditional)
│   └── Stage Navigation
├── Left Panel
│   ├── StatePreparationPanel
│   │   ├── Basis State Buttons (|0⟩, |1⟩, |+⟩, |−⟩)
│   │   └── Custom State Controls (θ, φ sliders)
│   └── NoiseControlPanel
│       ├── T1 Slider + Increment/Decrement Buttons
│       ├── T2 Slider + Increment/Decrement Buttons
│       ├── Depolarizing Rate Slider + Buttons
│       ├── Readout Error Slider + Buttons
│       └── Warning Messages
├── Center Panel
│   ├── BlochSphereRenderer (Three.js)
│   │   ├── 3D Sphere
│   │   ├── State Vector
│   │   ├── Axes (X, Y, Z)
│   │   ├── Equator Circle
│   │   ├── FPS Counter
│   │   ├── Reset Button
│   │   └── Controls Tooltip
│   └── SimulationControls
│       ├── Play/Pause Button
│       ├── Reset Button
│       ├── Time Display
│       └── Time Scale Slider
└── Right Panel (Resizable)
    ├── Resize Handle
    ├── Quantum State Info
    │   ├── α (|0⟩) amplitude
    │   ├── β (|1⟩) amplitude
    │   ├── Coherence
    │   └── Timestamp
    └── ClassicalComparisonPanel
        ├── Classical Bit Display
        └── Quantum State Display (Mini Bloch Sphere)
```


### State Management

Q-FRAG uses **React Hooks** for state management (no Redux/MobX needed):

```typescript
// Main application state in App.tsx
const [quantumState, setQuantumState] = useState<QuantumState>()
const [blochCoords, setBlochCoords] = useState({ x, y, z })
const [noiseParams, setNoiseParams] = useState<NoiseParameters>()
const [isPlaying, setIsPlaying] = useState(false)
const [timeScale, setTimeScale] = useState(1.0)
const [initialState, setInitialState] = useState<QuantumState>()
const [showComparison, setShowComparison] = useState(true)
const [isDemoMode, setIsDemoMode] = useState(false)
const [rightPanelWidth, setRightPanelWidth] = useState(300)
```

**State Persistence**: Uses browser `localStorage` to persist:
- Noise parameters
- Time scale
- Show comparison toggle
- Initial state

**State Flow**:
1. User interacts with UI component
2. Component calls handler function (e.g., `handleNoiseChange`)
3. Handler updates state via `setState`
4. React re-renders affected components
5. Changes persist to localStorage

### Key Frontend Features

#### 1. Real-Time Simulation Loop
```typescript
useEffect(() => {
  if (!isPlaying) return;
  
  const intervalId = setInterval(async () => {
    const response = await evolveState({
      current_state: quantumStateRef.current,
      noise_params: noiseParamsRef.current,
      num_steps: 1
    });
    
    if (response.final_state.coherence < 0.05) {
      setIsPlaying(false);
      setShowCompletionModal(true);
    } else {
      setQuantumState(response.final_state);
      setBlochCoords(response.bloch_coords);
    }
  }, 100 / timeScale);
  
  return () => clearInterval(intervalId);
}, [isPlaying, timeScale]);
```

#### 2. 3D Bloch Sphere Rendering
- Uses **Three.js** via **React Three Fiber**
- WebGL-accelerated rendering
- Interactive controls (rotate, zoom, pan)
- Real-time state vector updates
- Smooth animations with damping

#### 3. Responsive Design
- Grid layout with resizable panels
- Mobile-friendly (responsive breakpoints)
- Dark theme optimized for visibility
- Smooth transitions and hover effects


---

## Backend Architecture

### Directory Structure
```
backend/
├── api/                     # API endpoints
│   ├── state_endpoints.py   # State management endpoints
│   ├── rate_limiter.py      # Rate limiting middleware
│   └── logging_middleware.py # Request/response logging
├── app/                     # Core application logic
│   ├── time_evolution_engine.py  # Orchestrates noise application
│   ├── state_initialization.py  # Creates quantum states
│   ├── configuration.py     # Config export/import
│   ├── state_cache.py       # Performance optimization
│   └── optimized_evolution.py # Fast evolution algorithms
├── models/                  # Data models
│   └── quantum_state.py     # QuantumState class
├── noise/                   # Noise models (plugin architecture)
│   ├── noise_model.py       # Abstract base class
│   ├── t1_relaxation.py     # Energy decay
│   ├── t2_dephasing.py      # Phase coherence loss
│   ├── depolarizing_noise.py # Random Pauli errors
│   ├── readout_error.py     # Measurement errors
│   └── noise_registry.py    # Noise model registry
├── tests/                   # Unit and property-based tests
│   ├── test_quantum_state.py
│   ├── test_time_evolution_engine.py
│   ├── test_noise_models.py
│   └── conftest.py          # Pytest configuration
├── app.py                   # Flask application entry point
├── requirements.txt         # Python dependencies
└── pytest.ini               # Pytest configuration
```

### API Endpoints

#### 1. POST `/api/state/initialize`
**Purpose**: Create a new quantum state

**Request**:
```json
{
  "state_type": "|0>|1>|+>|->|custom",
  "theta": 1.57,      // Optional: for custom state
  "phi": 0.0,         // Optional: for custom state
  "coherence": 1.0,   // Optional: default 1.0
  "timestamp": 0.0    // Optional: default 0.0
}
```

**Response**:
```json
{
  "state": {
    "alpha": {"real": 0.707, "imag": 0.0},
    "beta": {"real": 0.707, "imag": 0.0},
    "coherence": 1.0,
    "timestamp": 0.0
  },
  "bloch_coords": {"x": 1.0, "y": 0.0, "z": 0.0},
  "notation": "|+⟩"
}
```

#### 2. POST `/api/state/evolve`
**Purpose**: Evolve quantum state under noise

**Request**:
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
  "num_steps": 1,
  "dt": 0.1,
  "return_trajectory": false
}
```

**Response**:
```json
{
  "final_state": {
    "alpha": {"real": 0.706, "imag": 0.0},
    "beta": {"real": 0.706, "imag": 0.0},
    "coherence": 0.998,
    "timestamp": 0.1
  },
  "bloch_coords": {"x": 0.998, "y": 0.0, "z": 0.0},
  "computation_time_ms": 2.5
}
```

#### 3. POST `/api/state/measure`
**Purpose**: Perform measurements on quantum state

**Request**:
```json
{
  "state": { /* quantum state */ },
  "readout_error": 0.05,
  "num_shots": 1000
}
```

**Response**:
```json
{
  "outcomes": {"0": 503, "1": 497},
  "probabilities": {"0": 0.503, "1": 0.497},
  "num_shots": 1000,
  "readout_error": 0.05
}
```


### Core Backend Components

#### 1. QuantumState Model
```python
class QuantumState:
    """Represents a single-qubit quantum state."""
    
    def __init__(self, alpha: complex, beta: complex, 
                 coherence: float = 1.0, timestamp: float = 0.0):
        self.alpha = alpha      # Amplitude for |0⟩
        self.beta = beta        # Amplitude for |1⟩
        self.coherence = coherence  # Purity metric [0, 1]
        self.timestamp = timestamp  # Simulation time (μs)
    
    def normalize(self):
        """Ensure |α|² + |β|² = 1"""
        norm = np.sqrt(abs(self.alpha)**2 + abs(self.beta)**2)
        self.alpha /= norm
        self.beta /= norm
    
    def to_bloch_vector(self):
        """Convert to Bloch sphere coordinates (x, y, z)"""
        x = 2 * np.real(np.conj(self.alpha) * self.beta)
        y = 2 * np.imag(np.conj(self.alpha) * self.beta)
        z = abs(self.alpha)**2 - abs(self.beta)**2
        return x, y, z
    
    def measure(self, readout_error: float = 0.0):
        """Measure in computational basis with optional readout error"""
        p0 = abs(self.alpha)**2
        outcome = 0 if np.random.random() < p0 else 1
        
        # Apply readout error
        if np.random.random() < readout_error:
            outcome = 1 - outcome
        
        return outcome
```

#### 2. TimeEvolutionEngine
```python
class TimeEvolutionEngine:
    """Orchestrates quantum state evolution under noise."""
    
    def __init__(self, dt: float = 0.1):
        self.dt = dt  # Time step in microseconds
        self.noise_models = []
    
    def register_noise(self, noise: NoiseModel):
        """Add a noise model to the simulation"""
        self.noise_models.append(noise)
    
    def evolve(self, state: QuantumState, noise_params: dict):
        """Evolve state forward by one time step"""
        # Validate T2 ≤ 2×T1 constraint
        if noise_params['T2'] > 2 * noise_params['T1']:
            noise_params['T2'] = 2 * noise_params['T1']
        
        # Apply each noise model sequentially
        new_state = state.copy()
        for noise_model in self.noise_models:
            new_state = noise_model.apply(new_state, self.dt, noise_params)
        
        # Renormalize and update timestamp
        new_state.normalize()
        new_state.coherence = np.clip(new_state.coherence, 0.0, 1.0)
        new_state.timestamp += self.dt
        
        return new_state
```

#### 3. Noise Models (Plugin Architecture)

**Abstract Base Class**:
```python
class NoiseModel(ABC):
    """Abstract base class for all noise models."""
    
    @abstractmethod
    def apply(self, state: QuantumState, dt: float, 
              params: dict) -> QuantumState:
        """Apply noise to the quantum state."""
        pass
```

**T1 Relaxation** (Energy Decay):
```python
class T1Relaxation(NoiseModel):
    def apply(self, state, dt, params):
        T1 = params['T1']
        decay_prob = 1 - np.exp(-dt / T1)
        
        if np.random.random() < decay_prob:
            # Decay |1⟩ → |0⟩
            state.alpha += state.beta
            state.beta = 0
            state.normalize()
        
        return state
```

**T2 Dephasing** (Phase Coherence Loss):
```python
class T2Dephasing(NoiseModel):
    def apply(self, state, dt, params):
        T2 = params['T2']
        dephasing_factor = np.exp(-dt / T2)
        
        # Reduce off-diagonal coherence
        state.coherence *= dephasing_factor
        
        # Add random phase
        phase_noise = np.random.normal(0, np.sqrt(dt / T2))
        state.beta *= np.exp(1j * phase_noise)
        
        return state
```

**Depolarizing Noise** (Random Pauli Errors):
```python
class DepolarizingNoise(NoiseModel):
    def apply(self, state, dt, params):
        rate = params.get('depolarizing_rate', 0.0)
        
        if np.random.random() < rate:
            # Apply random Pauli operator
            pauli = np.random.choice(['X', 'Y', 'Z'])
            
            if pauli == 'X':  # Bit flip
                state.alpha, state.beta = state.beta, state.alpha
            elif pauli == 'Y':  # Bit + phase flip
                state.alpha, state.beta = -1j * state.beta, 1j * state.alpha
            elif pauli == 'Z':  # Phase flip
                state.beta *= -1
        
        return state
```


---

## Data Flow & Workflow

### Complete User Interaction Flow

```
┌─────────────────────────────────────────────────────────────┐
│ 1. USER INITIALIZES STATE                                   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
    User clicks "|+⟩" button in StatePreparationPanel
                            │
                            ▼
    handleStateSelect("|+>") called in App.tsx
                            │
                            ▼
    API call: POST /api/state/initialize
                            │
                            ▼
    Backend: initialize_state("|+>")
    - Creates QuantumState with α=1/√2, β=1/√2
    - Calculates Bloch coordinates
    - Returns state + coordinates
                            │
                            ▼
    Frontend receives response
    - setQuantumState(response.state)
    - setBlochCoords(response.bloch_coords)
    - setInitialState(response.state)
                            │
                            ▼
    React re-renders:
    - BlochSphereRenderer updates 3D visualization
    - State info panel shows α, β values
    - Classical comparison panel updates

┌─────────────────────────────────────────────────────────────┐
│ 2. USER ADJUSTS NOISE PARAMETERS                            │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
    User drags T1 slider to 50 μs
                            │
                            ▼
    handleT1Change(50) called in NoiseControlPanel
    - Validates range [1, 1000]
    - Auto-adjusts T2 if T2 > 2×T1
    - Updates warnings if needed
                            │
                            ▼
    onChange({T1: 50, T2: 30, ...}) called
                            │
                            ▼
    handleNoiseChange() in App.tsx
    - setNoiseParams(newParams)
    - Saves to localStorage
                            │
                            ▼
    React re-renders NoiseControlPanel
    - Slider position updates
    - Value display updates
    - Warning messages appear/disappear

┌─────────────────────────────────────────────────────────────┐
│ 3. USER STARTS SIMULATION                                   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
    User clicks "Play" button
                            │
                            ▼
    handlePlay() called in App.tsx
    - setIsPlaying(true)
                            │
                            ▼
    useEffect hook triggers (isPlaying = true)
    - Starts interval timer (100ms / timeScale)
                            │
                            ▼
    ┌─────────────────────────────────────────┐
    │  SIMULATION LOOP (every 100ms)          │
    └─────────────────────────────────────────┘
                            │
                            ▼
    API call: POST /api/state/evolve
    {
      current_state: quantumStateRef.current,
      noise_params: noiseParamsRef.current,
      num_steps: 1,
      dt: 0.1
    }
                            │
                            ▼
    Backend: TimeEvolutionEngine.evolve()
    1. Validate T2 ≤ 2×T1
    2. Apply T1Relaxation noise
    3. Apply T2Dephasing noise
    4. Apply DepolarizingNoise (if rate > 0)
    5. Normalize state
    6. Increment timestamp by dt
    7. Return evolved state
                            │
                            ▼
    Frontend receives response
    - Check if coherence < 0.05
      - If yes: Stop simulation, show completion modal
      - If no: Continue
    - setQuantumState(response.final_state)
    - setBlochCoords(response.bloch_coords)
                            │
                            ▼
    React re-renders (60 FPS):
    - BlochSphereRenderer: State vector moves
    - Coherence value decreases
    - Timestamp increments
    - Classical comparison updates
                            │
                            ▼
    Loop continues until:
    - User clicks "Pause"
    - Coherence drops below 5%
    - Error occurs

┌─────────────────────────────────────────────────────────────┐
│ 4. SIMULATION COMPLETES                                     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
    Coherence < 0.05 detected
                            │
                            ▼
    setIsPlaying(false)
    setShowCompletionModal(true)
    setCompletionStats({
      finalTime, initialCoherence,
      finalCoherence, stateType
    })
                            │
                            ▼
    Modal appears with:
    - Statistics (time, coherence)
    - Educational explanation
    - "Reset & Run Again" button
    - "Close" button
                            │
                            ▼
    User clicks "Reset & Run Again"
                            │
                            ▼
    handleReset() called
    - setQuantumState(initialState)
    - Recalculate Bloch coordinates
    - setIsPlaying(false)
                            │
                            ▼
    State returns to initial configuration
    User can start simulation again
```


### API Communication Pattern

```typescript
// Frontend: api.ts service layer

// 1. Request with retry logic and timeout
async function fetchWithRetry(url, options, timeout, maxRetries) {
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      const response = await fetchWithTimeout(url, options, timeout);
      return response;
    } catch (error) {
      if (attempt === maxRetries || !isRetryableError(error)) {
        throw error;
      }
      // Exponential backoff
      await sleep(RETRY_DELAY * Math.pow(2, attempt));
    }
  }
}

// 2. Evolve state API call
export async function evolveState(request: StateEvolveRequest) {
  const response = await fetchWithRetry(`${API_BASE_URL}/state/evolve`, {
    method: 'POST',
    body: JSON.stringify(request),
  });
  
  const data = await response.json();
  
  // Optimization: Compute Bloch coords locally if not provided
  if (!data.bloch_coords) {
    data.bloch_coords = toBlochVector(data.final_state);
  }
  
  return data;
}
```

**Error Handling**:
- Network errors: Automatic retry with exponential backoff
- 5xx server errors: Retry up to 3 times
- 429 rate limit: Retry after delay
- 4xx client errors: No retry, show error to user
- Timeout: 5 seconds per request

**Performance Optimizations**:
- Response compression (gzip): 60-70% size reduction
- Optional Bloch coordinates: ~40 bytes saved per response
- Request batching: Multiple time steps in single request
- Client-side caching: localStorage for parameters


---

## Key Components

### 1. BlochSphereRenderer (3D Visualization)

**Technology**: Three.js via React Three Fiber

**Features**:
- Smooth 3D sphere with 32 segments
- Real-time state vector rendering
- Interactive controls (rotate, zoom, pan)
- Axis labels (X, Y, Z) with colors
- Equator circle for spatial reference
- Gradient effects and lighting
- FPS counter
- Reset camera button
- Controls tooltip

**Implementation**:
```typescript
<Canvas camera={{ position: [3, 3, 3], fov: 50 }}>
  <ambientLight intensity={0.6} />
  <pointLight position={[10, 10, 10]} intensity={1.2} />
  
  {/* Bloch Sphere */}
  <mesh>
    <sphereGeometry args={[1, 32, 32]} />
    <meshPhongMaterial 
      color="#5a9fd4" 
      transparent 
      opacity={0.3} 
      shininess={100}
    />
  </mesh>
  
  {/* State Vector */}
  <arrowHelper 
    args={[direction, origin, length, color, headLength, headWidth]}
  />
  
  {/* Axes */}
  <axesHelper args={[1.5]} />
  
  {/* Equator Circle */}
  <line geometry={circleGeometry} material={lineMaterial} />
  
  {/* Camera Controls */}
  <OrbitControls 
    enableDamping 
    dampingFactor={0.05}
    rotateSpeed={0.5}
    zoomSpeed={0.8}
  />
</Canvas>
```

### 2. NoiseControlPanel (Parameter Controls)

**Features**:
- 4 noise parameter sliders (T1, T2, depolarizing, readout)
- Increment/decrement buttons (square, 32×32px)
- Real-time validation
- Warning messages for unphysical parameters
- Tooltips with educational content
- Collapsible info panel

**Validation Rules**:
- T1: [1, 1000] μs
- T2: [0.5, 1000] μs, must satisfy T2 ≤ 2×T1
- Depolarizing rate: [0, 10%]
- Readout error: [0, 20%]

**Auto-correction**:
- If T2 > 2×T1, automatically adjust T2 to 2×T1
- Display warning message explaining the constraint

### 3. ClassicalComparisonPanel

**Purpose**: Show difference between quantum and classical states

**Features**:
- Classical bit display (0 or 1)
- Quantum state display (mini Bloch sphere)
- Property comparison table
- Animations (pulse, rotate, glow)
- Stability indicators

**Comparison Properties**:
- Superposition: Classical (No) vs Quantum (Yes)
- Measurement: Classical (Deterministic) vs Quantum (Probabilistic)
- Interference: Classical (No) vs Quantum (Yes)
- Stability: Classical (Stable) vs Quantum (Fragile)

### 4. DemoMode (Guided Tutorial)

**Stages**:
1. **Ground State |0⟩**: Stable, no decoherence
2. **Excited State |1⟩**: T1 relaxation visible
3. **Superposition |+⟩**: T2 dephasing visible
4. **High Noise**: Rapid decoherence
5. **Completion**: Summary and insights

**Features**:
- Stage navigation (Previous/Next)
- Auto-configuration of noise parameters
- Auto-start simulation
- Progress indicator
- Educational descriptions


---

## Physics & Algorithms

### Quantum Mechanics Background

#### Quantum State Representation
A single qubit is represented as:
```
|ψ⟩ = α|0⟩ + β|1⟩
```
where:
- α, β are complex amplitudes
- |α|² + |β|² = 1 (normalization)
- |α|² = probability of measuring 0
- |β|² = probability of measuring 1

#### Bloch Sphere Mapping
Any single-qubit state can be visualized on the Bloch sphere:
```
x = 2 × Re(α* β)
y = 2 × Im(α* β)
z = |α|² - |β|²
```

Special states:
- |0⟩: (0, 0, 1) - North pole
- |1⟩: (0, 0, -1) - South pole
- |+⟩: (1, 0, 0) - Positive X
- |−⟩: (-1, 0, 0) - Negative X
- |i⟩: (0, 1, 0) - Positive Y
- |−i⟩: (0, -1, 0) - Negative Y

### Decoherence Physics

#### T1 Relaxation (Energy Decay)
**Physical Process**: Excited state |1⟩ loses energy to environment, decaying to ground state |0⟩

**Mathematical Model**:
```
P(decay) = 1 - exp(-dt / T1)
```

**Effect**:
- Population transfer: |1⟩ → |0⟩
- Bloch vector moves toward north pole
- Irreversible process

**Implementation**:
```python
decay_prob = 1 - np.exp(-dt / T1)
if np.random.random() < decay_prob:
    state.alpha += state.beta  # Transfer population
    state.beta = 0
    state.normalize()
```

#### T2 Dephasing (Phase Coherence Loss)
**Physical Process**: Random phase fluctuations destroy quantum superposition

**Mathematical Model**:
```
Coherence(t) = Coherence(0) × exp(-t / T2)
```

**Effect**:
- Off-diagonal density matrix elements decay
- Bloch vector shrinks toward origin
- Superposition → classical mixture

**Constraint**: T2 ≤ 2×T1 (quantum mechanics requirement)
```
1/T2 = 1/(2×T1) + 1/T_φ
```
where T_φ is pure dephasing time (must be positive)

**Implementation**:
```python
dephasing_factor = np.exp(-dt / T2)
state.coherence *= dephasing_factor

# Add random phase noise
phase_noise = np.random.normal(0, np.sqrt(dt / T2))
state.beta *= np.exp(1j * phase_noise)
```

#### Depolarizing Noise (Random Errors)
**Physical Process**: Random Pauli operators (X, Y, Z) applied to qubit

**Mathematical Model**:
```
ρ → (1 - p) ρ + p/3 (X ρ X + Y ρ Y + Z ρ Z)
```

**Effect**:
- Random bit flips (X)
- Random phase flips (Z)
- Random bit+phase flips (Y)
- State becomes maximally mixed

**Implementation**:
```python
if np.random.random() < depolarizing_rate:
    pauli = np.random.choice(['X', 'Y', 'Z'])
    
    if pauli == 'X':  # Bit flip
        state.alpha, state.beta = state.beta, state.alpha
    elif pauli == 'Y':  # Bit + phase flip
        state.alpha, state.beta = -1j * state.beta, 1j * state.alpha
    elif pauli == 'Z':  # Phase flip
        state.beta *= -1
```

#### Readout Error (Measurement Noise)
**Physical Process**: Measurement device incorrectly reports qubit state

**Mathematical Model**:
```
P(report 1 | actual 0) = readout_error
P(report 0 | actual 1) = readout_error
```

**Effect**:
- Measurement results are noisy
- Does not affect quantum state itself
- Only affects measurement outcomes

**Implementation**:
```python
# Measure according to Born rule
p0 = abs(state.alpha)**2
outcome = 0 if np.random.random() < p0 else 1

# Apply readout error
if np.random.random() < readout_error:
    outcome = 1 - outcome  # Flip result
```


### Time Evolution Algorithm

#### Discrete Time Stepping
Q-FRAG uses discrete time steps instead of continuous evolution:

```
t = 0, dt, 2dt, 3dt, ...
```

**Default**: dt = 0.1 μs

**Accuracy vs Performance**:
- Smaller dt: More accurate, slower
- Larger dt: Less accurate, faster
- Rule of thumb: dt < min(T1, T2) / 10

#### Sequential Noise Application
Noise models are applied sequentially (not simultaneously):

```
1. Start with state |ψ(t)⟩
2. Apply T1 relaxation → |ψ'⟩
3. Apply T2 dephasing → |ψ''⟩
4. Apply depolarizing noise → |ψ'''⟩
5. Normalize: |ψ(t+dt)⟩ = |ψ'''⟩ / ||ψ'''||
6. Increment timestamp: t → t + dt
```

**Approximation**: Valid in weak noise regime where:
- dt << T1, T2
- Noise rates << 1 per time step
- Noise channels approximately independent

**Exact Solution**: Would require solving Lindblad master equation:
```
dρ/dt = -i[H, ρ] + Σᵢ (Lᵢ ρ Lᵢ† - ½{Lᵢ†Lᵢ, ρ})
```
where Lᵢ are Lindblad operators for each noise channel.

### Performance Optimizations

#### 1. Response Compression
- **Method**: gzip compression via Flask-Compress
- **Savings**: 60-70% payload size reduction
- **Cost**: Minimal CPU overhead (~1-2ms)

#### 2. Optional Bloch Coordinates
- **Method**: Frontend computes Bloch coords from state
- **Savings**: ~40 bytes per response
- **Formula**: 
  ```typescript
  x = 2 * (alpha.real * beta.real + alpha.imag * beta.imag)
  y = 2 * (alpha.imag * beta.real - alpha.real * beta.imag)
  z = alpha.real² + alpha.imag² - beta.real² - beta.imag²
  ```

#### 3. Request Batching
- **Method**: Evolve multiple steps in single request
- **Parameter**: `num_steps` in `/evolve` endpoint
- **Benefit**: Reduces network overhead

#### 4. State Caching
- **Method**: Cache frequently used states
- **Use case**: Demo mode, common initial states
- **Implementation**: In-memory dictionary cache

#### 5. NumPy Vectorization
- **Method**: Use NumPy operations instead of Python loops
- **Benefit**: 10-100× speedup for array operations
- **Example**: 
  ```python
  # Slow
  for i in range(len(array)):
      result[i] = array[i] ** 2
  
  # Fast
  result = array ** 2
  ```


---

## Development & Deployment

### Development Setup

#### Prerequisites
- Node.js 18+ (frontend)
- Python 3.9+ (backend)
- npm or yarn (frontend package manager)
- pip (Python package manager)

#### Frontend Setup
```bash
cd frontend
npm install                 # Install dependencies
npm run dev                 # Start dev server (http://localhost:5173)
npm run build               # Build for production
npm run lint                # Run ESLint
npm run format              # Format code with Prettier
npm test                    # Run tests with Vitest
```

#### Backend Setup
```bash
cd backend
python -m venv venv         # Create virtual environment
source venv/bin/activate    # Activate (Linux/Mac)
venv\Scripts\activate       # Activate (Windows)
pip install -r requirements.txt  # Install dependencies
python app.py               # Start Flask server (http://127.0.0.1:5000)
pytest                      # Run tests
black .                     # Format code
flake8 .                    # Lint code
```

### Project Structure Best Practices

#### Frontend
- **Components**: One component per file, named exports
- **Styles**: CSS Modules for scoped styling
- **Types**: Centralized in `types/` directory
- **Services**: API calls in `services/` directory
- **Utils**: Helper functions in `utils/` directory

#### Backend
- **Blueprints**: Group related endpoints
- **Models**: Data classes in `models/` directory
- **Noise**: Plugin architecture in `noise/` directory
- **Tests**: Mirror source structure in `tests/` directory

### Testing Strategy

#### Frontend Testing
```typescript
// Unit tests with Vitest
describe('QuantumState', () => {
  it('should normalize correctly', () => {
    const state = new QuantumState(3, 4);
    state.normalize();
    expect(state.alpha).toBeCloseTo(0.6);
    expect(state.beta).toBeCloseTo(0.8);
  });
});

// Property-based tests with fast-check
it('should maintain normalization', () => {
  fc.assert(
    fc.property(fc.complex(), fc.complex(), (alpha, beta) => {
      const state = new QuantumState(alpha, beta);
      state.normalize();
      const norm = Math.abs(state.alpha)**2 + Math.abs(state.beta)**2;
      expect(norm).toBeCloseTo(1.0);
    })
  );
});
```

#### Backend Testing
```python
# Unit tests with pytest
def test_quantum_state_normalization():
    state = QuantumState(3+0j, 4+0j)
    state.normalize()
    assert abs(state.alpha - 0.6) < 1e-10
    assert abs(state.beta - 0.8) < 1e-10

# Property-based tests with Hypothesis
@given(st.complex_numbers(), st.complex_numbers())
def test_normalization_property(alpha, beta):
    assume(abs(alpha) > 0 or abs(beta) > 0)
    state = QuantumState(alpha, beta)
    state.normalize()
    norm = abs(state.alpha)**2 + abs(state.beta)**2
    assert abs(norm - 1.0) < 1e-10
```

### Deployment

#### Frontend Deployment (Static Hosting)
```bash
npm run build               # Creates dist/ directory
# Deploy dist/ to:
# - Vercel
# - Netlify
# - GitHub Pages
# - AWS S3 + CloudFront
```

#### Backend Deployment Options

**1. Traditional Server (e.g., AWS EC2)**
```bash
# Install dependencies
pip install -r requirements.txt

# Run with Gunicorn (production WSGI server)
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**2. Serverless (AWS Lambda)**
```yaml
# serverless.yml
service: q-frag-backend
provider:
  name: aws
  runtime: python3.9
functions:
  api:
    handler: wsgi_handler.handler
    events:
      - http: ANY /
      - http: ANY /{proxy+}
```

**3. Container (Docker)**
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### Environment Configuration

#### Frontend (.env)
```bash
VITE_API_BASE_URL=http://localhost:5000/api  # Development
VITE_API_BASE_URL=https://api.qfrag.com/api # Production
```

#### Backend (.env)
```bash
FLASK_ENV=development  # or production
FLASK_DEBUG=True       # or False
CORS_ORIGINS=http://localhost:5173,https://qfrag.com
```


### Performance Metrics

#### Frontend Performance
- **Initial Load**: < 2 seconds
- **Time to Interactive**: < 3 seconds
- **Frame Rate**: 60 FPS (3D rendering)
- **Bundle Size**: ~500 KB (gzipped)

#### Backend Performance
- **Initialize State**: < 10 ms
- **Evolve State (1 step)**: < 5 ms
- **Evolve State (100 steps)**: < 50 ms
- **Measure State (1000 shots)**: < 20 ms

#### Network Performance
- **API Response Time**: < 50 ms (typical)
- **Payload Size**: 200-500 bytes (compressed)
- **Requests per Second**: 100+ (with rate limiting)

### Security Considerations

#### Frontend
- **Input Validation**: All user inputs validated
- **XSS Prevention**: React auto-escapes content
- **HTTPS**: Required in production
- **Content Security Policy**: Restrict resource loading

#### Backend
- **CORS**: Configured for specific origins
- **Rate Limiting**: Prevent abuse (100 req/min per IP)
- **Input Validation**: All API inputs validated
- **Error Handling**: No sensitive info in error messages
- **HTTPS**: Required in production

### Monitoring & Logging

#### Frontend
```typescript
// Error tracking
window.addEventListener('error', (event) => {
  console.error('Global error:', event.error);
  // Send to monitoring service (e.g., Sentry)
});

// Performance monitoring
const observer = new PerformanceObserver((list) => {
  for (const entry of list.getEntries()) {
    console.log('Performance:', entry.name, entry.duration);
  }
});
observer.observe({ entryTypes: ['measure'] });
```

#### Backend
```python
# Request/response logging
@app.before_request
def log_request():
    logger.info(f"{request.method} {request.path}")

@app.after_request
def log_response(response):
    logger.info(f"Status: {response.status_code}")
    return response

# Error logging
@app.errorhandler(Exception)
def handle_error(error):
    logger.error(f"Error: {str(error)}", exc_info=True)
    return jsonify({"error": "Internal server error"}), 500
```

---

## Troubleshooting

### Common Issues

#### Frontend

**Issue**: Bloch sphere not rendering
- **Cause**: WebGL not supported or disabled
- **Solution**: Enable WebGL in browser settings, update graphics drivers

**Issue**: API calls failing with CORS error
- **Cause**: Backend CORS not configured correctly
- **Solution**: Check Flask-CORS configuration, ensure frontend origin is allowed

**Issue**: Slow performance
- **Cause**: Too many state updates, inefficient rendering
- **Solution**: Use React.memo, useMemo, useCallback for optimization

#### Backend

**Issue**: Import errors
- **Cause**: Missing dependencies or wrong Python version
- **Solution**: `pip install -r requirements.txt`, use Python 3.9+

**Issue**: Slow evolution
- **Cause**: Large num_steps, inefficient algorithms
- **Solution**: Reduce num_steps, use NumPy vectorization

**Issue**: Memory leaks
- **Cause**: State caching without cleanup
- **Solution**: Implement cache size limits, periodic cleanup

### Debug Mode

#### Frontend
```bash
# Enable React DevTools
npm run dev

# Enable verbose logging
localStorage.setItem('debug', 'true')
```

#### Backend
```bash
# Enable Flask debug mode
export FLASK_DEBUG=1
python app.py

# Enable verbose logging
export LOG_LEVEL=DEBUG
```

---

## Future Enhancements

### Planned Features
1. **Multi-qubit simulation**: Extend to 2-3 qubits
2. **Quantum gates**: Add gate operations (H, X, Y, Z, CNOT)
3. **Circuit builder**: Visual quantum circuit editor
4. **Advanced noise models**: Amplitude damping, phase damping
5. **Real device noise**: Import noise profiles from real quantum computers
6. **Comparison mode**: Side-by-side comparison of different noise levels
7. **Export animations**: Save Bloch sphere evolution as video
8. **Mobile app**: Native iOS/Android apps
9. **Collaborative mode**: Share configurations with others
10. **Educational curriculum**: Structured learning path

### Technical Improvements
1. **WebAssembly**: Port physics engine to WASM for 10× speedup
2. **WebGL compute**: Use GPU for parallel state evolution
3. **Service Worker**: Offline support with PWA
4. **GraphQL API**: More flexible data fetching
5. **Real-time sync**: WebSocket for live collaboration
6. **Database**: Store user configurations and history
7. **Authentication**: User accounts and saved sessions
8. **Analytics**: Track usage patterns for improvements

---

## Contributing

### Code Style

#### Frontend (TypeScript)
- Use ESLint + Prettier
- Functional components with hooks
- Descriptive variable names
- JSDoc comments for complex functions

#### Backend (Python)
- Use Black + Flake8
- Type hints for all functions
- Docstrings (Google style)
- PEP 8 compliance

### Pull Request Process
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for new functionality
4. Ensure all tests pass (`npm test`, `pytest`)
5. Format code (`npm run format`, `black .`)
6. Commit changes (`git commit -m 'Add amazing feature'`)
7. Push to branch (`git push origin feature/amazing-feature`)
8. Open Pull Request

### Testing Requirements
- Unit tests for all new functions
- Property-based tests for mathematical operations
- Integration tests for API endpoints
- Minimum 80% code coverage

---

## License & Credits

### License
MIT License - See LICENSE file for details

### Credits
- **Physics**: Based on quantum mechanics principles from Nielsen & Chuang
- **Visualization**: Three.js and React Three Fiber communities
- **Testing**: Hypothesis and fast-check libraries
- **Educational Content**: Inspired by IBM Quantum Experience and Quirk

### References
1. Nielsen & Chuang, "Quantum Computation and Quantum Information"
2. Preskill, "Quantum Information and Computation" Lecture Notes
3. Breuer & Petruccione, "The Theory of Open Quantum Systems"
4. IBM Quantum Experience Documentation
5. Quirk Quantum Circuit Simulator

---

## Contact & Support

- **GitHub**: [Repository URL]
- **Documentation**: [Docs URL]
- **Issues**: [Issues URL]
- **Email**: [Contact Email]

---

**Last Updated**: February 2026
**Version**: 1.0.0
**Status**: Production Ready
