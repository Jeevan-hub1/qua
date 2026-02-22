# Q-FRAG User Guide

## Interactive Quantum Fragility Simulator

Welcome to Q-FRAG, an educational tool for exploring quantum decoherence and noise effects in single-qubit quantum systems. This guide will help you get started and make the most of the simulator.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Understanding the Interface](#understanding-the-interface)
3. [Preparing Quantum States](#preparing-quantum-states)
4. [Controlling Noise Parameters](#controlling-noise-parameters)
5. [Running Simulations](#running-simulations)
6. [Understanding the Bloch Sphere](#understanding-the-bloch-sphere)
7. [Classical vs Quantum Comparison](#classical-vs-quantum-comparison)
8. [Demo Mode](#demo-mode)
9. [Saving and Loading Configurations](#saving-and-loading-configurations)
10. [Troubleshooting](#troubleshooting)
11. [Learning Resources](#learning-resources)

## Getting Started

### System Requirements

- Modern web browser (Chrome, Firefox, Safari, or Edge)
- Minimum 4GB RAM and dual-core processor
- WebGL-enabled graphics
- Internet connection for initial load

### Accessing Q-FRAG

1. Open your web browser
2. Navigate to the Q-FRAG URL
3. Wait for the application to load (typically 3-5 seconds)
4. You should see the Bloch sphere visualization and control panels

### First Steps

1. **Select a quantum state**: Click one of the preset state buttons (|0⟩, |1⟩, |+⟩, |−⟩)
2. **Observe the Bloch sphere**: See your state represented as a vector
3. **Click Play**: Watch how the state evolves under default noise conditions
4. **Experiment**: Try different states and noise parameters

## Understanding the Interface

The Q-FRAG interface consists of several key components:

### Main Visualization Area

The central 3D Bloch sphere shows your quantum state as a colored arrow:
- **Arrow direction**: Points to the state's position on the sphere
- **Arrow color**: Indicates coherence (bright = high coherence, faded = low coherence)
- **Arrow length**: Shows state purity (1.0 = pure state, <1.0 = mixed state)

### State Preparation Panel

Located on the left side, this panel lets you initialize quantum states:
- **Preset buttons**: |0⟩, |1⟩, |+⟩, |−⟩ for common states
- **Custom state sliders**: θ (theta) and φ (phi) for arbitrary states
- **Mathematical display**: Shows the state in bra-ket notation

### Noise Control Panel

Adjust four types of quantum noise:
- **T1 Relaxation**: Energy decay time (1 μs to 1 ms)
- **T2 Dephasing**: Phase coherence time (0.5 μs to 1 ms)
- **Depolarizing Rate**: Random error probability (0% to 10%)
- **Readout Error**: Measurement error probability (0% to 20%)

### Simulation Controls

Control the simulation timeline:
- **Play**: Start time evolution
- **Pause**: Freeze at current time
- **Reset**: Return to initial state
- **Time display**: Shows elapsed simulation time
- **Speed control**: Adjust from 0.1× to 10× real-time

### Information Panels

Access educational content:
- **Tooltips**: Hover over controls for explanations
- **Info panels**: Click info icons for detailed explanations
- **External links**: Access additional learning resources

## Preparing Quantum States

### Preset States

Click any preset button to initialize a standard quantum state:

**|0⟩ (Ground State)**
- Computational basis state
- Represented at the north pole of the Bloch sphere
- Stable under T1 relaxation (already in ground state)

**|1⟩ (Excited State)**
- Computational basis state
- Represented at the south pole
- Decays to |0⟩ under T1 relaxation

**|+⟩ (Plus State)**
- Equal superposition: (|0⟩ + |1⟩)/√2
- Represented on the +X axis
- Highly sensitive to T2 dephasing

**|−⟩ (Minus State)**
- Equal superposition: (|0⟩ − |1⟩)/√2
- Represented on the −X axis
- Highly sensitive to T2 dephasing

### Custom States

Create arbitrary quantum states using the sliders:

**θ (Theta) Slider**
- Range: 0° to 180°
- Controls the "latitude" on the Bloch sphere
- θ = 0° gives |0⟩, θ = 180° gives |1⟩

**φ (Phi) Slider**
- Range: 0° to 360°
- Controls the "longitude" on the Bloch sphere
- Determines the phase relationship between |0⟩ and |1⟩

**Mathematical Representation**
- The state is displayed as: α|0⟩ + β|1⟩
- α and β are complex numbers satisfying |α|² + |β|² = 1

## Controlling Noise Parameters

### T1 Relaxation Time

**What it is**: The time constant for energy decay from excited states to the ground state.

**Physical meaning**: In real quantum systems, qubits naturally lose energy to their environment, causing |1⟩ to decay toward |0⟩.

**How to use**:
- Shorter T1 (left): Faster energy decay
- Longer T1 (right): Slower energy decay
- T1 = ∞ (far right): No energy decay

**When to observe**: Prepare |1⟩ or |+⟩ state and watch it decay toward |0⟩.

### T2 Dephasing Time

**What it is**: The time constant for phase coherence loss.

**Physical meaning**: Random phase fluctuations destroy quantum superposition without changing energy.

**How to use**:
- Shorter T2 (left): Faster dephasing
- Longer T2 (right): Slower dephasing
- T2 = ∞ (far right): No dephasing

**Constraint**: T2 ≤ 2×T1 (enforced automatically)

**When to observe**: Prepare |+⟩ or |−⟩ state and watch coherence fade.

### Depolarizing Rate

**What it is**: Probability per time step of a random Pauli error (X, Y, or Z).

**Physical meaning**: Random bit flips, phase flips, or combined errors.

**How to use**:
- 0% (left): No depolarizing errors
- Higher values: More frequent random errors
- 10% (right): Very noisy (unphysical for real systems)

**When to observe**: Any state will show erratic, random behavior.

### Readout Error

**What it is**: Probability of measuring the wrong outcome.

**Physical meaning**: Measurement apparatus imperfection.

**How to use**:
- 0% (left): Perfect measurements
- Higher values: More measurement errors
- 20% (right): Very unreliable measurements

**When to observe**: Use the measurement feature to see outcome statistics.

## Running Simulations

### Basic Simulation

1. **Prepare a state**: Select |+⟩ for a good demonstration
2. **Set noise parameters**: Try T1 = 50 μs, T2 = 30 μs
3. **Click Play**: Watch the state evolve
4. **Observe**: The arrow fades and moves toward the sphere center

### Pausing and Resuming

- **Pause**: Click Pause to freeze the simulation
- **Adjust parameters**: Change noise values while paused
- **Resume**: Click Play to continue with new parameters

### Resetting

- **Reset button**: Returns to the initial state you prepared
- **Time resets**: Simulation time returns to 0
- **Parameters unchanged**: Noise settings remain as you set them

### Time Scale Control

- **Slower (0.1× to 1×)**: See details of gradual evolution
- **Faster (1× to 10×)**: Quickly reach steady state
- **Real-time (1×)**: Default speed

## Understanding the Bloch Sphere

### What is the Bloch Sphere?

The Bloch sphere is a geometric representation of a single-qubit quantum state:
- **Surface**: Pure quantum states (coherence = 1)
- **Interior**: Mixed quantum states (coherence < 1)
- **Center**: Maximally mixed state (coherence = 0)

### Coordinate Axes

**Z-axis (vertical)**
- North pole (+Z): |0⟩ state
- South pole (−Z): |1⟩ state
- Equator: Equal superposition states

**X-axis (horizontal)**
- +X direction: |+⟩ state
- −X direction: |−⟩ state

**Y-axis (horizontal)**
- +Y direction: (|0⟩ + i|1⟩)/√2
- −Y direction: (|0⟩ − i|1⟩)/√2

### Interacting with the Sphere

**Rotation**
- Click and drag to rotate the view
- Observe the state from different angles

**Zooming**
- Scroll wheel to zoom in/out
- Get closer to see details

**Reset View**
- Click the reset view button
- Returns to default camera position

### Color Coding

The state vector arrow changes color based on coherence:
- **Bright blue**: High coherence (pure state)
- **Light blue**: Medium coherence
- **Gray**: Low coherence (nearly maximally mixed)

## Classical vs Quantum Comparison

### Enabling Comparison Mode

1. Click the "Show Classical Comparison" toggle
2. A split view appears showing both classical and quantum behavior

### Understanding the Comparison

**Classical Side (Left)**
- Shows a classical bit (0 or 1)
- Remains stable under noise
- No superposition possible
- Discrete states only

**Quantum Side (Right)**
- Shows the quantum state on Bloch sphere
- Degrades under noise
- Superposition states exist
- Continuous state space

### Key Insight

This comparison demonstrates why quantum information is "fragile":
- Classical bits are robust to environmental noise
- Quantum states are highly sensitive to noise
- Quantum error correction is essential for quantum computing

## Demo Mode

### Starting Demo Mode

1. Click the "Start Demo" button
2. Sit back and watch the automated demonstration
3. Read the explanatory text for each stage

### Demo Stages

**Stage 1: Ideal Quantum State (30 seconds)**
- Shows a perfect |+⟩ superposition state
- No noise applied
- State remains stable on the Bloch sphere surface

**Stage 2: T1 Relaxation (45 seconds)**
- Introduces energy decay
- |1⟩ component decays toward |0⟩
- State moves toward north pole

**Stage 3: T2 Dephasing (45 seconds)**
- Introduces phase noise
- Coherence degrades
- State moves toward sphere center

**Stage 4: Combined Noise (60 seconds)**
- All noise sources active
- Realistic quantum system behavior
- Rapid decoherence observed

### Exiting Demo Mode

- Click "Exit Demo" at any time
- Returns to manual control
- State resets to |0⟩

## Saving and Loading Configurations

### Exporting Configurations

1. Set up your desired state and parameters
2. Click the "Export Configuration" button
3. A JSON file downloads to your computer
4. File contains all state and parameter information

### Importing Configurations

1. Click the "Import Configuration" button
2. Select a previously exported JSON file
3. The simulator restores all settings
4. If the file is invalid, an error message appears

### Sharing Configurations

- Email JSON files to colleagues
- Share interesting scenarios
- Use in classroom demonstrations
- Create libraries of example configurations

### Configuration File Format

The JSON file contains:
- Initial quantum state (α and β amplitudes)
- All noise parameters (T1, T2, depolarizing rate, readout error)
- Simulation settings (time step, time scale, max time)
- Visualization preferences

## Troubleshooting

### Application Won't Load

**Problem**: Blank screen or loading error

**Solutions**:
1. Check your internet connection
2. Refresh the page (Ctrl+R or Cmd+R)
3. Clear browser cache
4. Try a different browser
5. Ensure JavaScript is enabled

### Bloch Sphere Not Visible

**Problem**: Controls visible but no 3D visualization

**Solutions**:
1. Check if WebGL is enabled in your browser
2. Update your graphics drivers
3. Try a different browser
4. Check browser console for errors

### Simulation Runs Too Slowly

**Problem**: Low frame rate or laggy controls

**Solutions**:
1. Close other browser tabs
2. Close other applications
3. Reduce time scale to 0.5× or 0.1×
4. Use a computer with better hardware
5. Try Chrome for best performance

### State Doesn't Change

**Problem**: Clicking Play but nothing happens

**Solutions**:
1. Check if noise parameters are set to zero/infinity
2. Ensure you've prepared a state first
3. Try clicking Reset then Play again
4. Refresh the page if issue persists

### Configuration Import Fails

**Problem**: Error message when importing JSON

**Solutions**:
1. Verify the JSON file is not corrupted
2. Check that it was exported from Q-FRAG
3. Ensure file format matches expected structure
4. Try exporting a new configuration and importing it

### Browser Compatibility Issues

**Problem**: Features not working in your browser

**Solutions**:
1. Update to the latest browser version
2. Try Chrome or Firefox (recommended)
3. Check minimum browser requirements
4. Disable browser extensions that might interfere

## Learning Resources

### Understanding Quantum Mechanics

**Introductory Resources**:
- [Quantum Computing for the Very Curious](https://quantum.country/)
- [IBM Quantum Learning](https://learning.quantum.ibm.com/)
- [Microsoft Quantum Katas](https://github.com/microsoft/QuantumKatas)

**Video Courses**:
- MIT OpenCourseWare: Quantum Physics
- Coursera: Quantum Mechanics for Everyone
- YouTube: 3Blue1Brown Quantum Computing Series

### Quantum Decoherence

**Key Concepts**:
- T1 and T2 relaxation times
- Quantum error correction
- Noise models in quantum systems
- Bloch sphere representation

**Research Papers**:
- "Decoherence and the Transition from Quantum to Classical" (Zurek)
- "Quantum Error Correction" (Nielsen & Chuang, Chapter 10)

### Quantum Computing

**Textbooks**:
- "Quantum Computation and Quantum Information" by Nielsen & Chuang
- "Quantum Computing: A Gentle Introduction" by Rieffel & Polak

**Online Platforms**:
- IBM Quantum Experience
- Google Quantum AI
- Amazon Braket

### Production-Grade Simulators

When you're ready for more advanced simulations:

**Qiskit Aer**
- Full density matrix simulation
- Multi-qubit support (up to ~30 qubits)
- Realistic noise models from real hardware
- [qiskit.org](https://qiskit.org/)

**QuTiP**
- Open quantum systems simulation
- Solves Lindblad master equation
- Research-grade accuracy
- [qutip.org](https://qutip.org/)

**Cirq**
- Google's quantum computing framework
- NISQ-era algorithm development
- [quantumai.google/cirq](https://quantumai.google/cirq)

### Q-FRAG Limitations

Remember that Q-FRAG is an educational tool:
- Single-qubit systems only
- Simplified noise models
- Rule-based approximations
- Not suitable for algorithm development

For quantitative research, use production-grade simulators listed above.

## Frequently Asked Questions

### What is quantum fragility?

Quantum fragility refers to the extreme sensitivity of quantum states to environmental noise and decoherence. Unlike classical bits, quantum states can exist in superposition and are easily disrupted by interactions with the environment.

### Why do quantum states decohere?

Quantum systems are never perfectly isolated. They interact with their environment (thermal photons, magnetic field fluctuations, etc.), causing loss of quantum coherence and transition to classical behavior.

### What's the difference between T1 and T2?

- **T1**: Energy relaxation time - how long it takes for an excited state to decay to the ground state
- **T2**: Dephasing time - how long quantum superposition is maintained
- **Relationship**: T2 ≤ 2×T1 always (quantum mechanical constraint)

### Why is T2 ≤ 2×T1?

This is a fundamental quantum mechanical constraint. T2 dephasing includes contributions from T1 relaxation plus additional pure dephasing processes. Therefore, T2 can never exceed 2×T1.

### Can I use Q-FRAG for research?

Q-FRAG is designed for education and conceptual exploration. For quantitative research or quantum algorithm development, use production-grade simulators like Qiskit Aer or QuTiP.

### How accurate are the noise models?

The noise models are qualitatively correct but use simplified approximations for real-time performance. They capture the essential physics but not all quantitative details of real quantum systems.

### Can I simulate multi-qubit systems?

Currently, Q-FRAG only supports single-qubit systems. Multi-qubit support is a potential future enhancement.

### Is my data saved?

No, Q-FRAG is completely stateless. No user data is stored on servers. You can save configurations locally using the export feature.

### Can I use Q-FRAG offline?

Currently, Q-FRAG requires an internet connection for the initial load. Offline support (PWA) is a potential future enhancement.

### How can I contribute?

Q-FRAG is an open educational project. Contributions, bug reports, and feature suggestions are welcome. Check the developer documentation for details.

## Getting Help

### Support Channels

- **Documentation**: Read this guide and the browser compatibility guide
- **Issue Tracker**: Report bugs and request features
- **Community Forum**: Ask questions and share experiences
- **Email Support**: Contact the development team

### Reporting Bugs

When reporting issues, please include:
1. Browser and version
2. Operating system
3. Steps to reproduce the problem
4. Screenshots if applicable
5. Browser console errors (if any)

### Feature Requests

We welcome suggestions for improvements:
- New noise models
- Additional visualization options
- Educational content enhancements
- Multi-qubit support
- Integration with other tools

## Conclusion

Q-FRAG provides an accessible, interactive way to explore quantum decoherence and understand why quantum information is so fragile. By experimenting with different states and noise parameters, you'll develop intuition for quantum mechanics that complements theoretical study.

Remember:
- Start with preset states and default noise parameters
- Experiment freely - you can't break anything!
- Use demo mode for guided exploration
- Save interesting configurations to share
- Transition to production simulators for research

Enjoy exploring the quantum world!

---

**Version**: 1.0  
**Last Updated**: 2026  
**License**: Educational Use  
**Contact**: Q-FRAG Development Team
