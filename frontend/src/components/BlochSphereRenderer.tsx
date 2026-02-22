import React, { useRef, useEffect, useState } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls, Text, Line } from '@react-three/drei';
import * as THREE from 'three';
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib';

interface BlochSphereRendererProps {
  x?: number;
  y?: number;
  z?: number;
  coherence?: number;
}

/**
 * Bloch Sphere component that renders the sphere geometry and axes
 * Optimized for performance with reduced geometry complexity
 */
function BlochSphere() {
  // Use lower segment count for better performance (16x16 instead of 32x32)
  // This reduces vertices from ~1024 to ~256 while maintaining visual quality
  const sphereSegments = 16;
  
  return (
    <>
      {/* Main Bloch sphere */}
      <mesh>
        <sphereGeometry args={[1, sphereSegments, sphereSegments]} />
        <meshPhongMaterial
          color="#4a90e2"
          transparent
          opacity={0.3}
          side={THREE.DoubleSide}
        />
      </mesh>

      {/* Wireframe overlay for better visibility */}
      <mesh>
        <sphereGeometry args={[1, sphereSegments, sphereSegments]} />
        <meshBasicMaterial
          color="#ffffff"
          wireframe
          transparent
          opacity={0.1}
        />
      </mesh>

      {/* X-axis (red) */}
      <Line
        points={[
          [-1.2, 0, 0],
          [1.2, 0, 0],
        ]}
        color="red"
        lineWidth={2}
      />
      <Text
        position={[1.4, 0, 0]}
        fontSize={0.15}
        color="red"
        anchorX="center"
        anchorY="middle"
      >
        X
      </Text>

      {/* Y-axis (green) */}
      <Line
        points={[
          [0, -1.2, 0],
          [0, 1.2, 0],
        ]}
        color="green"
        lineWidth={2}
      />
      <Text
        position={[0, 1.4, 0]}
        fontSize={0.15}
        color="green"
        anchorX="center"
        anchorY="middle"
      >
        Y
      </Text>

      {/* Z-axis (blue) */}
      <Line
        points={[
          [0, 0, -1.2],
          [0, 0, 1.2],
        ]}
        color="blue"
        lineWidth={2}
      />
      <Text
        position={[0, 0, 1.4]}
        fontSize={0.15}
        color="blue"
        anchorX="center"
        anchorY="middle"
      >
        Z
      </Text>

      {/* State labels at poles */}
      <Text
        position={[0, 0, 1.2]}
        fontSize={0.12}
        color="white"
        anchorX="center"
        anchorY="middle"
      >
        |0⟩
      </Text>
      <Text
        position={[0, 0, -1.2]}
        fontSize={0.12}
        color="white"
        anchorX="center"
        anchorY="middle"
      >
        |1⟩
      </Text>
    </>
  );
}

/**
 * State vector arrow component with smooth animation
 * 
 * Features:
 * - Smooth interpolation between state changes
 * - Color coding based on coherence (bright blue → gray)
 * - Automatic scaling for decoherence (arrow shrinks toward center)
 * - Animation speed: ~200ms transition time
 * - Optimized to reduce unnecessary computations
 */
function StateVector({ x, y, z, coherence }: { x: number; y: number; z: number; coherence: number }) {
  const arrowRef = useRef<THREE.ArrowHelper>(null);
  
  // Current animated values (smoothly interpolated)
  const [currentX, setCurrentX] = useState(x);
  const [currentY, setCurrentY] = useState(y);
  const [currentZ, setCurrentZ] = useState(z);
  const [currentCoherence, setCurrentCoherence] = useState(coherence);
  
  // Target values (from props)
  const targetRef = useRef({ x, y, z, coherence });
  
  // Reusable objects to avoid allocations in animation loop
  const directionRef = useRef(new THREE.Vector3());
  const colorRef = useRef(new THREE.Color());
  const grayColor = useRef(new THREE.Color(0x808080));
  const blueColor = useRef(new THREE.Color(0x00bfff));
  
  // Update targets when props change
  useEffect(() => {
    targetRef.current = { x, y, z, coherence };
  }, [x, y, z, coherence]);
  
  // Smooth animation using useFrame hook
  useFrame((_state, delta) => {
    // Interpolation factor (higher = faster animation)
    // Using 8.0 gives approximately 200ms transition time
    const lerpFactor = Math.min(delta * 8.0, 1.0);
    
    // Smoothly interpolate position
    setCurrentX((prev) => THREE.MathUtils.lerp(prev, targetRef.current.x, lerpFactor));
    setCurrentY((prev) => THREE.MathUtils.lerp(prev, targetRef.current.y, lerpFactor));
    setCurrentZ((prev) => THREE.MathUtils.lerp(prev, targetRef.current.z, lerpFactor));
    setCurrentCoherence((prev) => THREE.MathUtils.lerp(prev, targetRef.current.coherence, lerpFactor));
    
    // Update arrow visualization
    if (arrowRef.current) {
      const direction = directionRef.current;
      direction.set(currentX, currentY, currentZ);
      const length = direction.length();
      
      if (length > 0.001) {
        direction.normalize();
        arrowRef.current.setDirection(direction);
        
        // Arrow length represents coherence: pure states reach sphere surface,
        // mixed states shrink toward center (decoherence visualization)
        const visualLength = length * currentCoherence;
        arrowRef.current.setLength(
          visualLength,
          visualLength * 0.2,
          visualLength * 0.1
        );
        
        // Color based on coherence: bright blue (high) → gray (low)
        // Reuse color object to avoid allocations
        colorRef.current.lerpColors(
          grayColor.current,
          blueColor.current,
          currentCoherence
        );
        arrowRef.current.setColor(colorRef.current);
      } else {
        // Handle maximally mixed state (at origin)
        arrowRef.current.setLength(0.001, 0.0001, 0.0001);
      }
    }
  });

  return (
    <primitive
      ref={arrowRef}
      object={
        new THREE.ArrowHelper(
          new THREE.Vector3(0, 0, 1), // Initial direction
          new THREE.Vector3(0, 0, 0), // Origin
          1.0, // Initial length
          0x00bfff, // Initial color
          0.2, // Head length
          0.1  // Head width
        )
      }
    />
  );
}

/**
 * FPS Monitor component that tracks rendering performance
 */
function FPSMonitor({ onFPSUpdate }: { onFPSUpdate: (fps: number) => void }) {
  const frameTimesRef = useRef<number[]>([]);
  const lastUpdateRef = useRef<number>(0);
  
  useFrame((state) => {
    const now = state.clock.getElapsedTime() * 1000; // Convert to milliseconds
    frameTimesRef.current.push(now);
    
    // Update FPS every 500ms
    if (now - lastUpdateRef.current > 500) {
      if (frameTimesRef.current.length > 1) {
        const timeSpan = frameTimesRef.current[frameTimesRef.current.length - 1] - frameTimesRef.current[0];
        const fps = Math.round((frameTimesRef.current.length / timeSpan) * 1000);
        onFPSUpdate(fps);
      }
      frameTimesRef.current = [];
      lastUpdateRef.current = now;
    }
  });
  
  return null;
}

/**
 * Scene setup with lighting and camera controls
 */
function SceneLighting({ onResetView }: { onResetView: (reset: () => void) => void }) {
  const controlsRef = useRef<OrbitControlsImpl>(null);
  const { camera } = useThree();
  
  // Default camera position
  const defaultPosition = new THREE.Vector3(2.5, 2.5, 2.5);
  const defaultTarget = new THREE.Vector3(0, 0, 0);
  
  // Reset view function
  const resetView = () => {
    if (controlsRef.current) {
      // Smoothly animate camera back to default position
      camera.position.copy(defaultPosition);
      controlsRef.current.target.copy(defaultTarget);
      controlsRef.current.update();
    }
  };
  
  // Expose reset function to parent
  useEffect(() => {
    onResetView(resetView);
  }, []);
  
  return (
    <>
      <ambientLight intensity={0.5} />
      <directionalLight position={[5, 5, 5]} intensity={0.8} />
      <directionalLight position={[-5, -5, -5]} intensity={0.3} />
      
      {/* Orbit controls for mouse/touch interaction */}
      <OrbitControls
        ref={controlsRef}
        enablePan={true}
        enableZoom={true}
        enableRotate={true}
        minDistance={1.5}
        maxDistance={10}
      />
    </>
  );
}

/**
 * BlochSphereRenderer component
 * 
 * Renders an interactive 3D Bloch sphere visualization with:
 * - Sphere geometry with transparent material
 * - X, Y, Z axis labels
 * - Camera controls (orbit, zoom, pan)
 * - View reset button to return to default camera position
 * - State vector arrow with smooth animation
 * - Coherence-based coloring (bright blue → gray)
 * - Decoherence visualization (arrow shrinks toward center)
 * - Lighting for depth perception
 * - FPS monitoring for performance tracking
 * 
 * Interactive controls:
 * - Mouse/touch rotation: Click and drag to rotate the view
 * - Zoom: Scroll wheel or pinch gesture to zoom in/out
 * - Reset view: Button to return camera to default position
 * 
 * Animation features:
 * - Smooth transitions between quantum states (~200ms)
 * - Visual representation of decoherence as arrow length reduction
 * - Color fading from bright blue (pure) to gray (mixed)
 * 
 * Performance optimizations:
 * - Reduced sphere geometry complexity (16x16 segments)
 * - Reused objects in animation loop to avoid allocations
 * - FPS monitoring to track rendering performance
 * 
 * @param x - Bloch sphere x-coordinate [-1, 1]
 * @param y - Bloch sphere y-coordinate [-1, 1]
 * @param z - Bloch sphere z-coordinate [-1, 1]
 * @param coherence - Purity measure [0, 1], affects arrow color and length
 * 
 * Validates: Requirements 6.2, 6.3, 6.4, 6.5, 6.6, 2.2, 11.3
 */
export const BlochSphereRenderer: React.FC<BlochSphereRendererProps> = ({
  x = 0,
  y = 0,
  z = 1,
  coherence = 1.0,
}) => {
  const [resetViewFn, setResetViewFn] = useState<(() => void) | null>(null);
  const [fps, setFps] = useState<number>(60);
  
  return (
    <div style={{ width: '100%', height: '100%', minHeight: '400px', position: 'relative' }}>
      <Canvas
        camera={{
          position: [2.5, 2.5, 2.5],
          fov: 50,
        }}
        // Performance optimizations
        dpr={[1, 2]} // Limit pixel ratio to avoid excessive resolution
        performance={{ min: 0.5 }} // Allow frame rate to drop to maintain responsiveness
      >
        <SceneLighting onResetView={setResetViewFn} />
        <BlochSphere />
        <StateVector x={x} y={y} z={z} coherence={coherence} />
        <FPSMonitor onFPSUpdate={setFps} />
      </Canvas>
      
      {/* FPS display */}
      <div
        style={{
          position: 'absolute',
          top: '10px',
          left: '10px',
          padding: '8px 12px',
          backgroundColor: fps >= 30 ? 'rgba(0, 128, 0, 0.8)' : 'rgba(255, 165, 0, 0.8)',
          color: 'white',
          borderRadius: '4px',
          fontSize: '14px',
          fontWeight: '500',
          fontFamily: 'monospace',
          boxShadow: '0 2px 4px rgba(0,0,0,0.2)',
          zIndex: 10,
        }}
        title="Frames per second - target is 30+ FPS"
      >
        FPS: {fps}
      </div>
      
      {/* Reset view button */}
      <button
        onClick={() => resetViewFn?.()}
        style={{
          position: 'absolute',
          top: '10px',
          right: '10px',
          padding: '8px 16px',
          backgroundColor: '#4a90e2',
          color: 'white',
          border: 'none',
          borderRadius: '4px',
          cursor: 'pointer',
          fontSize: '14px',
          fontWeight: '500',
          boxShadow: '0 2px 4px rgba(0,0,0,0.2)',
          transition: 'background-color 0.2s',
          zIndex: 10,
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.backgroundColor = '#357abd';
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.backgroundColor = '#4a90e2';
        }}
        title="Reset camera to default view"
      >
        Reset View
      </button>
    </div>
  );
};

export default BlochSphereRenderer;
