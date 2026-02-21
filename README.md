# Q-FRAG - Interactive Quantum Fragility Simulator

Q-FRAG is a browser-based educational quantum simulator that demonstrates decoherence and noise effects on single-qubit quantum states. The system provides an interactive environment for visualizing how quantum states lose coherence over time, making abstract quantum mechanics concepts tangible for students and researchers.

## Features

- **Real-time quantum state simulation** with sub-100ms response times
- **Interactive 3D Bloch sphere visualization** using Three.js/WebGL
- **Multiple noise models**: T1 relaxation, T2 dephasing, depolarizing noise, readout errors
- **Educational tooltips** explaining quantum concepts
- **Demo mode** for guided 3-minute presentations
- **Configuration export/import** for sharing scenarios

## Architecture

- **Frontend**: React 18 + TypeScript + Three.js for 3D visualization
- **Backend**: Python 3.9+ + Flask + NumPy for quantum state computation
- **Testing**: Property-based testing with Hypothesis (Python) and fast-check (TypeScript)

## Prerequisites

- **Python 3.9 or higher**
- **Node.js 18 or higher**
- **npm or yarn**

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a Python virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - **Windows**:
     ```bash
     venv\Scripts\activate
     ```
   - **macOS/Linux**:
     ```bash
     source venv/bin/activate
     ```

4. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Run the Flask development server:
   ```bash
   python -m flask --app app run
   ```

   The backend API will be available at `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install Node.js dependencies:
   ```bash
   npm install
   ```

3. Run the Vite development server:
   ```bash
   npm run dev
   ```

   The frontend will be available at `http://localhost:5173`

## Development

### Backend Development

- **Run tests**: `pytest`
- **Format code**: `black .`
- **Lint code**: `flake8`

### Frontend Development

- **Run tests**: `npm test`
- **Format code**: `npm run format`
- **Lint code**: `npm run lint`
- **Build for production**: `npm run build`

## Project Structure

```
q-frag/
├── backend/
│   ├── app/              # Flask application
│   ├── models/           # Quantum state models
│   ├── noise/            # Noise model implementations
│   ├── api/              # REST API endpoints
│   ├── tests/            # Backend tests
│   ├── requirements.txt  # Python dependencies
│   └── .flake8           # Flake8 configuration
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── services/     # API client services
│   │   ├── types/        # TypeScript type definitions
│   │   └── tests/        # Frontend tests
│   ├── package.json      # Node.js dependencies
│   ├── tsconfig.json     # TypeScript configuration
│   └── vite.config.ts    # Vite configuration
└── README.md
```

## Testing

The project uses a dual testing approach:

- **Unit tests**: Verify specific examples, edge cases, and error conditions
- **Property-based tests**: Verify universal properties across the entire input space

### Running Tests

**Backend**:
```bash
cd backend
pytest
```

**Frontend**:
```bash
cd frontend
npm test
```

## Documentation

For detailed information about the system architecture, design decisions, and implementation details, see:

- **Requirements**: `.kiro/specs/quantum-fragility-simulator/requirements.md`
- **Design**: `.kiro/specs/quantum-fragility-simulator/design.md`
- **Tasks**: `.kiro/specs/quantum-fragility-simulator/tasks.md`

## Limitations

Q-FRAG is designed for educational purposes and uses simplified physics models to achieve real-time performance. It is **not suitable** for:

- Quantitative quantum algorithm development
- Research requiring precise numerical predictions
- Multi-qubit entangled systems
- Non-Markovian dynamics

For production-grade quantum simulation, consider:
- **Qiskit Aer**: Full density matrix simulation for quantum circuits
- **QuTiP**: Lindblad master equation solver for open quantum systems

## License

This project is a research-grade educational prototype developed for hackathon purposes.

## Contributing

Contributions are welcome! Please ensure all tests pass and code is properly formatted before submitting pull requests.
