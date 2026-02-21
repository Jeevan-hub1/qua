import React, { useState } from 'react';
import { BlochSphereRenderer } from './BlochSphereRenderer';

/**
 * Demo component to test BlochSphereRenderer
 * Shows the Bloch sphere with interactive controls
 */
export const BlochSphereDemo: React.FC = () => {
  const [x, setX] = useState(0);
  const [y, setY] = useState(0);
  const [z, setZ] = useState(1);
  const [coherence, setCoherence] = useState(1.0);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', padding: '20px' }}>
      <h1>Bloch Sphere Visualization</h1>
      
      <div style={{ flex: 1, minHeight: 0 }}>
        <BlochSphereRenderer x={x} y={y} z={z} coherence={coherence} />
      </div>

      <div style={{ marginTop: '20px', padding: '20px', background: '#f5f5f5', borderRadius: '8px' }}>
        <h3>State Vector Controls</h3>
        
        <div style={{ marginBottom: '10px' }}>
          <label>
            X: {x.toFixed(3)}
            <input
              type="range"
              min="-1"
              max="1"
              step="0.01"
              value={x}
              onChange={(e) => setX(parseFloat(e.target.value))}
              style={{ width: '100%' }}
            />
          </label>
        </div>

        <div style={{ marginBottom: '10px' }}>
          <label>
            Y: {y.toFixed(3)}
            <input
              type="range"
              min="-1"
              max="1"
              step="0.01"
              value={y}
              onChange={(e) => setY(parseFloat(e.target.value))}
              style={{ width: '100%' }}
            />
          </label>
        </div>

        <div style={{ marginBottom: '10px' }}>
          <label>
            Z: {z.toFixed(3)}
            <input
              type="range"
              min="-1"
              max="1"
              step="0.01"
              value={z}
              onChange={(e) => setZ(parseFloat(e.target.value))}
              style={{ width: '100%' }}
            />
          </label>
        </div>

        <div style={{ marginBottom: '10px' }}>
          <label>
            Coherence: {coherence.toFixed(3)}
            <input
              type="range"
              min="0"
              max="1"
              step="0.01"
              value={coherence}
              onChange={(e) => setCoherence(parseFloat(e.target.value))}
              style={{ width: '100%' }}
            />
          </label>
        </div>

        <div style={{ marginTop: '15px' }}>
          <button onClick={() => { setX(0); setY(0); setZ(1); setCoherence(1); }}>
            |0⟩ State
          </button>
          <button onClick={() => { setX(0); setY(0); setZ(-1); setCoherence(1); }} style={{ marginLeft: '10px' }}>
            |1⟩ State
          </button>
          <button onClick={() => { setX(1); setY(0); setZ(0); setCoherence(1); }} style={{ marginLeft: '10px' }}>
            |+⟩ State
          </button>
          <button onClick={() => { setX(-1); setY(0); setZ(0); setCoherence(1); }} style={{ marginLeft: '10px' }}>
            |−⟩ State
          </button>
        </div>
      </div>
    </div>
  );
};

export default BlochSphereDemo;
