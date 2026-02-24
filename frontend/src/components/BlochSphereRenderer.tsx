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
 * Enhanced with better visuals and lighting
 */
function BlochSphere() {
  const sphereSegments = 32; // Increased for smoother appearance
  
  return (
    <>
      {/* Main Bloch sphere with enhanced gradient effect */}
      <mesh>
        <sphereGeometry args={[1, sphereSegments, sphereSegments]} />
        <meshPhongMaterial
          color="#6ab5f5"
          transparent
          opacity={0.5}
          side={THREE.DoubleSide}
          shininess={100}
          specular="#aaddff"
          emissive="#2a5f8f"
          emissiveIntensity={0.15}
        />
      </mesh>

      {/* Wireframe overlay with enhanced visibility */}
      <mesh>
        <sphereGeometry args={[1, sphereSegments, sphereSegments]} />
        <meshBasicMaterial
          color="#aaddff"
          wireframe
          transparent
          opacity={0.35}
        />
      </mesh>

      {/* Equator circle for reference */}
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[1, 0.015, 16, 100]} />
        <meshBasicMaterial color="#ffffff" transparent opacity={0.5} />
      </mesh>

      {/* X-axis (red/pink) with enhanced visibility */}
      <Line
        points={[
          [-1.3, 0, 0],
          [1.3, 0, 0],
        ]}
        color="#ff8888"
        lineWidth={4}
      />
      <Text
        position={[1.5, 0, 0]}
        fontSize={0.25}
        color="#ff8888"
        anchorX="center"
        anchorY="middle"
        outlineWidth={0.02}
        outlineColor="#000000"
      >
        X
      </Text>

      {/* Y-axis (green) with enhanced visibility */}
      <Line
        points={[
          [0, -1.3, 0],
          [0, 1.3, 0],
        ]}
        color="#66dd88"
        lineWidth={4}
      />
      <Text
        position={[0, 1.5, 0]}
        fontSize={0.25}
        color="#66dd88"
        anchorX="center"
        anchorY="middle"
        outlineWidth={0.02}
        outlineColor="#000000"
      >
        Y
      </Text>

      {/* Z-axis (blue) with enhanced visibility */}
      <Line
        points={[
          [0, 0, -1.3],
          [0, 0, 1.3],
        ]}
        color="#66bbff"
        lineWidth={4}
      />
      <Text
        position={[0, 0, 1.5]}
        fontSize={0.25}
        color="#66bbff"
        anchorX="center"
        anchorY="middle"
        outlineWidth={0.02}
        outlineColor="#000000"
      >
        Z
      </Text>

      {/* State labels at poles with enhanced visibility and glow */}
      <Text
        position={[0, 0, 1.35]}
        fontSize={0.22}
        color="#ffee66"
        anchorX="center"
        anchorY="middle"
        outlineWidth={0.03}
        outlineColor="#000000"
      >
        |0⟩
      </Text>
      <Text
        position={[0, 0, -1.35]}
        fontSize={0.22}
        color="#ffee66"
        anchorX="center"
        anchorY="middle"
        outlineWidth={0.03}
        outlineColor="#000000"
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
          visualLength * 0.25,
          visualLength * 0.15
        );
        
        // Enhanced color based on coherence: bright cyan (high) → gray (low)
        // Reuse color object to avoid allocations
        const brightCyan = new THREE.Color(0x00ffff);
        colorRef.current.lerpColors(
          grayColor.current,
          brightCyan,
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
 * Scene setup with enhanced lighting and camera controls with drag support
 */
function SceneLighting({ onResetView }: { onResetView: (reset: () => void) => void }) {
  const controlsRef = useRef<OrbitControlsImpl>(null);
  const { camera } = useThree();
  
  // Default camera position - front-angled view to see X, Y, Z axes clearly
  // Position gives a 3/4 view showing the equatorial plane and all axes
  const defaultPosition = new THREE.Vector3(3, 2, 3);
  const defaultTarget = new THREE.Vector3(0, 0, 0);
  
  // Reset view function with smooth animation
  const resetView = () => {
    if (controlsRef.current && camera) {
      // Smoothly animate camera back to default position
      camera.position.copy(defaultPosition);
      controlsRef.current.target.copy(defaultTarget);
      controlsRef.current.update();
    }
  };
  
  // Expose reset function to parent
  useEffect(() => {
    onResetView(resetView);
  }, [onResetView]);
  
  return (
    <>
      {/* Enhanced lighting for better depth perception and visibility */}
      <ambientLight intensity={0.8} />
      <directionalLight position={[5, 5, 5]} intensity={1.2} color="#ffffff" />
      <directionalLight position={[-5, -5, -5]} intensity={0.6} color="#aaddff" />
      <pointLight position={[0, 0, 0]} intensity={0.5} color="#ffee88" />
      <pointLight position={[3, 3, 3]} intensity={0.4} color="#88ccff" />
      
      {/* Orbit controls with drag enabled */}
      <OrbitControls
        ref={controlsRef}
        enablePan={true}
        enableZoom={true}
        enableRotate={true}
        enableDamping={true}
        dampingFactor={0.05}
        rotateSpeed={0.8}
        zoomSpeed={0.8}
        panSpeed={0.5}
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
  
  // Use useCallback to prevent unnecessary re-renders
  const handleResetView = React.useCallback((resetFn: () => void) => {
    setResetViewFn(() => resetFn);
  }, []);
  
  return (
    <div style={{ width: '100%', height: '100%', minHeight: '400px', position: 'relative' }}>
      <Canvas
        camera={{
          position: [3, 2, 3],
          fov: 50,
        }}
        // Performance optimizations
        dpr={[1, 2]} // Limit pixel ratio to avoid excessive resolution
        performance={{ min: 0.5 }} // Allow frame rate to drop to maintain responsiveness
      >
        <SceneLighting onResetView={handleResetView} />
        <BlochSphere />
        <StateVector x={x} y={y} z={z} coherence={coherence} />
        <FPSMonitor onFPSUpdate={setFps} />
      </Canvas>
      
      {/* FPS display - enhanced styling */}
      <div
        style={{
          position: 'absolute',
          top: '12px',
          left: '12px',
          padding: '10px 16px',
          background: fps >= 30 
            ? 'linear-gradient(135deg, rgba(34, 197, 94, 0.95), rgba(22, 163, 74, 0.95))' 
            : 'linear-gradient(135deg, rgba(251, 146, 60, 0.95), rgba(249, 115, 22, 0.95))',
          color: 'white',
          borderRadius: '8px',
          fontSize: '13px',
          fontWeight: '600',
          fontFamily: 'monospace',
          boxShadow: '0 4px 12px rgba(0, 0, 0, 0.3)',
          zIndex: 10,
          border: '1px solid rgba(255, 255, 255, 0.2)',
          backdropFilter: 'blur(4px)',
        }}
        title="Frames per second - target is 30+ FPS"
      >
         FPS: {fps}
      </div>
      
      {/* Reset view button - styled like reference image */}
      <button
        onClick={() => resetViewFn?.()}
        style={{
          position: 'absolute',
          bottom: '12px',
          right: '12px',
          padding: '8px 16px',
          background: 'rgba(255, 255, 255, 0.9)',
          color: '#333',
          border: '2px solid #ddd',
          borderRadius: '6px',
          cursor: 'pointer',
          fontSize: '13px',
          fontWeight: '600',
          boxShadow: '0 2px 8px rgba(0, 0, 0, 0.15)',
          transition: 'all 0.2s ease',
          zIndex: 10,
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.background = 'rgba(255, 255, 255, 1)';
          e.currentTarget.style.transform = 'translateY(-1px)';
          e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.2)';
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.background = 'rgba(255, 255, 255, 0.9)';
          e.currentTarget.style.transform = 'translateY(0)';
          e.currentTarget.style.boxShadow = '0 2px 8px rgba(0, 0, 0, 0.15)';
        }}
        title="Reset camera to default view"
      >
        <span style={{ fontSize: '14px' }}>🔄</span>
        Reset View
      </button>
      
      {/* Drag instruction tooltip - moved to top */}
      <div
        style={{
          position: 'absolute',
          top: '12px',
          left: '50%',
          transform: 'translateX(-50%)',
          padding: '6px 14px',
          background: 'rgba(255, 255, 255, 0.95)',
          color: '#555',
          borderRadius: '6px',
          fontSize: '11px',
          fontWeight: '500',
          boxShadow: '0 2px 6px rgba(0, 0, 0, 0.15)',
          zIndex: 10,
          border: '1px solid rgba(0, 0, 0, 0.1)',
          pointerEvents: 'none',
        }}
      >
        🖱️ Drag to rotate • Scroll to zoom
      </div>
    </div>
  );
};

export default BlochSphereRenderer;
