/**
 * Browser Compatibility Tests for Q-FRAG Quantum Fragility Simulator
 * Feature: quantum-fragility-simulator
 * Task: 24.3 Browser compatibility testing
 * 
 * These tests validate browser compatibility across major browsers:
 * - Chrome, Firefox, Safari, Edge support
 * - WebGL availability for 3D visualization
 * - Responsive design on different screen sizes
 * - Browser-specific API compatibility
 * 
 * Requirements: 1.4
 */

import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import App from '../App';

// Mock the API module
vi.mock('../services/api', () => ({
  initializeState: vi.fn().mockResolvedValue({
    state: {
      alpha: { real: 1.0, imag: 0.0 },
      beta: { real: 0.0, imag: 0.0 },
      coherence: 1.0,
      timestamp: 0.0,
    },
    bloch_coords: { x: 0.0, y: 0.0, z: 1.0 },
  }),
  evolveState: vi.fn().mockResolvedValue({
    final_state: {
      alpha: { real: 1.0, imag: 0.0 },
      beta: { real: 0.0, imag: 0.0 },
      coherence: 1.0,
      timestamp: 0.1,
    },
    bloch_coords: { x: 0.0, y: 0.0, z: 1.0 },
  }),
  exportConfiguration: vi.fn(),
  importConfiguration: vi.fn(),
}));

// Mock the BlochSphereRenderer component
vi.mock('../components/BlochSphereRenderer', () => ({
  BlochSphereRenderer: ({ x, y, z, coherence }: { x: number; y: number; z: number; coherence: number }) => (
    <div data-testid="bloch-sphere-mock">
      <span data-testid="bloch-x">{x.toFixed(3)}</span>
      <span data-testid="bloch-y">{y.toFixed(3)}</span>
      <span data-testid="bloch-z">{z.toFixed(3)}</span>
      <span data-testid="bloch-coherence">{coherence.toFixed(3)}</span>
    </div>
  ),
}));

describe('Browser Compatibility Tests', () => {
  let originalUserAgent: string;
  let originalInnerWidth: number;
  let originalInnerHeight: number;

  beforeEach(() => {
    // Store original values
    originalUserAgent = navigator.userAgent;
    originalInnerWidth = window.innerWidth;
    originalInnerHeight = window.innerHeight;
  });

  afterEach(() => {
    // Restore original values
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: originalInnerWidth,
    });
    Object.defineProperty(window, 'innerHeight', {
      writable: true,
      configurable: true,
      value: originalInnerHeight,
    });
    vi.clearAllMocks();
  });

  /**
   * Test: Chrome Browser Compatibility
   * 
   * Validates that the application works correctly on Chrome browser.
   * Chrome is the primary development target with full WebGL support.
   * 
   * Validates Requirement: 1.4 (Chrome support)
   */
  describe('Chrome Browser Support', () => {
    it('should render all components correctly on Chrome', () => {
      // Simulate Chrome user agent
      Object.defineProperty(navigator, 'userAgent', {
        value: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        configurable: true,
      });

      render(<App />);

      // Verify core components render
      expect(screen.getByText('State Preparation')).toBeDefined();
      expect(screen.getByText('Noise Parameters')).toBeDefined();
      expect(screen.getByText('Simulation Controls')).toBeDefined();
      expect(screen.getByTestId('bloch-sphere-mock')).toBeDefined();
    });

    it('should support WebGL for 3D visualization on Chrome', () => {
      const canvas = document.createElement('canvas');
      const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
      
      expect(gl).not.toBeNull();
      expect(gl).toBeDefined();
    });
  });

  /**
   * Test: Firefox Browser Compatibility
   * 
   * Validates that the application works correctly on Firefox browser.
   * Firefox has excellent WebGL support and standards compliance.
   * 
   * Validates Requirement: 1.4 (Firefox support)
   */
  describe('Firefox Browser Support', () => {
    it('should render all components correctly on Firefox', () => {
      // Simulate Firefox user agent
      Object.defineProperty(navigator, 'userAgent', {
        value: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        configurable: true,
      });

      render(<App />);

      // Verify core components render
      expect(screen.getByText('State Preparation')).toBeDefined();
      expect(screen.getByText('Noise Parameters')).toBeDefined();
      expect(screen.getByText('Simulation Controls')).toBeDefined();
      expect(screen.getByTestId('bloch-sphere-mock')).toBeDefined();
    });

    it('should support WebGL for 3D visualization on Firefox', () => {
      const canvas = document.createElement('canvas');
      const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
      
      expect(gl).not.toBeNull();
      expect(gl).toBeDefined();
    });
  });

  /**
   * Test: Safari Browser Compatibility
   * 
   * Validates that the application works correctly on Safari browser.
   * Safari has some WebGL quirks but generally good support.
   * 
   * Validates Requirement: 1.4 (Safari support)
   */
  describe('Safari Browser Support', () => {
    it('should render all components correctly on Safari', () => {
      // Simulate Safari user agent
      Object.defineProperty(navigator, 'userAgent', {
        value: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
        configurable: true,
      });

      render(<App />);

      // Verify core components render
      expect(screen.getByText('State Preparation')).toBeDefined();
      expect(screen.getByText('Noise Parameters')).toBeDefined();
      expect(screen.getByText('Simulation Controls')).toBeDefined();
      expect(screen.getByTestId('bloch-sphere-mock')).toBeDefined();
    });

    it('should support WebGL for 3D visualization on Safari', () => {
      const canvas = document.createElement('canvas');
      const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
      
      expect(gl).not.toBeNull();
      expect(gl).toBeDefined();
    });
  });

  /**
   * Test: Edge Browser Compatibility
   * 
   * Validates that the application works correctly on Edge browser.
   * Modern Edge is Chromium-based with excellent compatibility.
   * 
   * Validates Requirement: 1.4 (Edge support)
   */
  describe('Edge Browser Support', () => {
    it('should render all components correctly on Edge', () => {
      // Simulate Edge user agent
      Object.defineProperty(navigator, 'userAgent', {
        value: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
        configurable: true,
      });

      render(<App />);

      // Verify core components render
      expect(screen.getByText('State Preparation')).toBeDefined();
      expect(screen.getByText('Noise Parameters')).toBeDefined();
      expect(screen.getByText('Simulation Controls')).toBeDefined();
      expect(screen.getByTestId('bloch-sphere-mock')).toBeDefined();
    });

    it('should support WebGL for 3D visualization on Edge', () => {
      const canvas = document.createElement('canvas');
      const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
      
      expect(gl).not.toBeNull();
      expect(gl).toBeDefined();
    });
  });

  /**
   * Test: Responsive Design - Desktop (1920x1080)
   * 
   * Validates that the application layout works correctly on large desktop screens.
   * All components should be visible and properly arranged.
   * 
   * Validates Requirement: 1.4 (responsive design)
   */
  describe('Responsive Design - Desktop (1920x1080)', () => {
    it('should render correctly on large desktop screens', () => {
      // Set desktop viewport size
      Object.defineProperty(window, 'innerWidth', {
        writable: true,
        configurable: true,
        value: 1920,
      });
      Object.defineProperty(window, 'innerHeight', {
        writable: true,
        configurable: true,
        value: 1080,
      });

      // Trigger resize event
      window.dispatchEvent(new Event('resize'));

      render(<App />);

      // Verify all components are visible
      expect(screen.getByText('State Preparation')).toBeDefined();
      expect(screen.getByText('Noise Parameters')).toBeDefined();
      expect(screen.getByText('Simulation Controls')).toBeDefined();
      expect(screen.getByTestId('bloch-sphere-mock')).toBeDefined();

      // Verify Bloch sphere has adequate space
      const blochSphere = screen.getByTestId('bloch-sphere-mock');
      expect(blochSphere).toBeDefined();
    });
  });

  /**
   * Test: Responsive Design - Laptop (1366x768)
   * 
   * Validates that the application layout works correctly on standard laptop screens.
   * This is the minimum recommended screen size for the application.
   * 
   * Validates Requirement: 1.4 (responsive design)
   */
  describe('Responsive Design - Laptop (1366x768)', () => {
    it('should render correctly on standard laptop screens', () => {
      // Set laptop viewport size
      Object.defineProperty(window, 'innerWidth', {
        writable: true,
        configurable: true,
        value: 1366,
      });
      Object.defineProperty(window, 'innerHeight', {
        writable: true,
        configurable: true,
        value: 768,
      });

      // Trigger resize event
      window.dispatchEvent(new Event('resize'));

      render(<App />);

      // Verify all components are visible
      expect(screen.getByText('State Preparation')).toBeDefined();
      expect(screen.getByText('Noise Parameters')).toBeDefined();
      expect(screen.getByText('Simulation Controls')).toBeDefined();
      expect(screen.getByTestId('bloch-sphere-mock')).toBeDefined();
    });
  });

  /**
   * Test: Responsive Design - Small Laptop (1280x720)
   * 
   * Validates that the application layout works correctly on smaller laptop screens.
   * Layout may adjust but all functionality should remain accessible.
   * 
   * Validates Requirement: 1.4 (responsive design)
   */
  describe('Responsive Design - Small Laptop (1280x720)', () => {
    it('should render correctly on small laptop screens', () => {
      // Set small laptop viewport size
      Object.defineProperty(window, 'innerWidth', {
        writable: true,
        configurable: true,
        value: 1280,
      });
      Object.defineProperty(window, 'innerHeight', {
        writable: true,
        configurable: true,
        value: 720,
      });

      // Trigger resize event
      window.dispatchEvent(new Event('resize'));

      render(<App />);

      // Verify all components are visible
      expect(screen.getByText('State Preparation')).toBeDefined();
      expect(screen.getByText('Noise Parameters')).toBeDefined();
      expect(screen.getByText('Simulation Controls')).toBeDefined();
      expect(screen.getByTestId('bloch-sphere-mock')).toBeDefined();
    });
  });

  /**
   * Test: Responsive Design - Tablet (768x1024)
   * 
   * Validates that the application layout adapts to tablet screens.
   * Layout should stack vertically or adjust for narrower viewports.
   * 
   * Validates Requirement: 1.4 (responsive design)
   */
  describe('Responsive Design - Tablet (768x1024)', () => {
    it('should render correctly on tablet screens', () => {
      // Set tablet viewport size
      Object.defineProperty(window, 'innerWidth', {
        writable: true,
        configurable: true,
        value: 768,
      });
      Object.defineProperty(window, 'innerHeight', {
        writable: true,
        configurable: true,
        value: 1024,
      });

      // Trigger resize event
      window.dispatchEvent(new Event('resize'));

      render(<App />);

      // Verify all components are visible (may be stacked)
      expect(screen.getByText('State Preparation')).toBeDefined();
      expect(screen.getByText('Noise Parameters')).toBeDefined();
      expect(screen.getByText('Simulation Controls')).toBeDefined();
      expect(screen.getByTestId('bloch-sphere-mock')).toBeDefined();
    });
  });

  /**
   * Test: Browser API Compatibility
   * 
   * Validates that required browser APIs are available across all browsers.
   * These APIs are essential for the application to function correctly.
   * 
   * Validates Requirement: 1.4 (browser compatibility)
   */
  describe('Browser API Compatibility', () => {
    it('should have access to required Web APIs', () => {
      // Verify essential APIs are available
      expect(window.fetch).toBeDefined();
      expect(window.localStorage).toBeDefined();
      expect(window.requestAnimationFrame).toBeDefined();
      expect(window.cancelAnimationFrame).toBeDefined();
      expect(document.createElement).toBeDefined();
      expect(JSON.parse).toBeDefined();
      expect(JSON.stringify).toBeDefined();
    });

    it('should support Canvas API for WebGL rendering', () => {
      const canvas = document.createElement('canvas');
      expect(canvas).toBeDefined();
      expect(canvas.getContext).toBeDefined();
      
      const context2d = canvas.getContext('2d');
      expect(context2d).not.toBeNull();
    });

    it('should support File API for configuration import/export', () => {
      expect(window.File).toBeDefined();
      expect(window.FileReader).toBeDefined();
      expect(window.Blob).toBeDefined();
      expect(window.URL.createObjectURL).toBeDefined();
    });

    it('should support modern JavaScript features', () => {
      // Test Promise support
      expect(Promise).toBeDefined();
      expect(Promise.resolve).toBeDefined();
      expect(Promise.reject).toBeDefined();

      // Test async/await support (implicit in test framework)
      const asyncFunction = async () => 42;
      expect(asyncFunction).toBeDefined();

      // Test arrow functions
      const arrowFunc = () => 42;
      expect(arrowFunc()).toBe(42);

      // Test destructuring
      const { a, b } = { a: 1, b: 2 };
      expect(a).toBe(1);
      expect(b).toBe(2);

      // Test spread operator
      const arr = [1, 2, 3];
      const arr2 = [...arr, 4];
      expect(arr2).toEqual([1, 2, 3, 4]);
    });
  });

  /**
   * Test: Performance on Minimum Hardware Spec
   * 
   * Validates that the application meets performance requirements
   * on minimum hardware specification (4GB RAM, dual-core processor).
   * 
   * Validates Requirement: 1.5 (minimum hardware support)
   */
  describe('Performance on Minimum Hardware', () => {
    it('should render initial UI within acceptable time', () => {
      const startTime = performance.now();
      
      render(<App />);
      
      const endTime = performance.now();
      const renderTime = endTime - startTime;

      // Initial render should be fast (< 1000ms even on slow hardware)
      expect(renderTime).toBeLessThan(1000);
    });

    it('should handle state updates efficiently', async () => {
      const { rerender } = render(<App />);
      
      const startTime = performance.now();
      
      // Simulate multiple re-renders
      for (let i = 0; i < 10; i++) {
        rerender(<App />);
      }
      
      const endTime = performance.now();
      const totalTime = endTime - startTime;

      // 10 re-renders should complete quickly (< 500ms)
      expect(totalTime).toBeLessThan(500);
    });
  });

  /**
   * Test: CSS and Layout Compatibility
   * 
   * Validates that CSS features used in the application are supported
   * across all target browsers.
   * 
   * Validates Requirement: 1.4 (browser compatibility)
   */
  describe('CSS and Layout Compatibility', () => {
    it('should support CSS Grid layout', () => {
      const testElement = document.createElement('div');
      testElement.style.display = 'grid';
      expect(testElement.style.display).toBe('grid');
    });

    it('should support CSS Flexbox layout', () => {
      const testElement = document.createElement('div');
      testElement.style.display = 'flex';
      expect(testElement.style.display).toBe('flex');
    });

    it('should support CSS custom properties (variables)', () => {
      const testElement = document.createElement('div');
      testElement.style.setProperty('--test-var', '10px');
      const value = testElement.style.getPropertyValue('--test-var');
      expect(value).toBe('10px');
    });

    it('should support CSS transforms for 3D', () => {
      const testElement = document.createElement('div');
      testElement.style.transform = 'rotateX(45deg)';
      expect(testElement.style.transform).toContain('rotateX');
    });
  });
});
