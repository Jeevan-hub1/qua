/**
 * AccuracyInfoPanel Component Tests
 * 
 * Tests the accuracy documentation panel component.
 * Requirements: 14.1, 14.2, 14.3, 14.4, 14.5
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import AccuracyInfoPanel from '../components/AccuracyInfoPanel';

describe('AccuracyInfoPanel', () => {
  it('should not render when isOpen is false', () => {
    const onClose = vi.fn();
    const { container } = render(<AccuracyInfoPanel isOpen={false} onClose={onClose} />);
    expect(container.firstChild).toBeNull();
  });

  it('should render when isOpen is true', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    expect(screen.getByText('About Q-FRAG Accuracy')).toBeTruthy();
  });

  it('should call onClose when close button is clicked', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    const closeButton = screen.getByLabelText('Close');
    fireEvent.click(closeButton);
    
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('should call onClose when overlay is clicked', () => {
    const onClose = vi.fn();
    const { container } = render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    // Click the overlay (first child)
    const overlay = container.firstChild as HTMLElement;
    fireEvent.click(overlay);
    
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('should not call onClose when panel content is clicked', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    const panelContent = screen.getByText('About Q-FRAG Accuracy').closest('div');
    if (panelContent) {
      fireEvent.click(panelContent);
    }
    
    // onClose should not be called when clicking inside the panel
    expect(onClose).not.toHaveBeenCalled();
  });

  it('should display overview tab by default', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    expect(screen.getByText('Educational vs Research Simulator')).toBeTruthy();
  });

  it('should switch to limitations tab when clicked', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    const limitationsTab = screen.getByText('Limitations');
    fireEvent.click(limitationsTab);
    
    expect(screen.getByText('When Q-FRAG Breaks Down')).toBeTruthy();
  });

  it('should switch to production tools tab when clicked', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    const alternativesTab = screen.getByText('Production Tools');
    fireEvent.click(alternativesTab);
    
    expect(screen.getByText('Production-Grade Simulators')).toBeTruthy();
  });

  it('should display information about simplified noise models (Requirement 14.1)', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    expect(screen.getByText(/State Representation:/)).toBeTruthy();
    expect(screen.getByText(/Time Evolution:/)).toBeTruthy();
    expect(screen.getByText(/Noise Models:/)).toBeTruthy();
  });

  it('should explain accuracy tradeoffs for real-time performance (Requirement 14.2)', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    expect(screen.getByText(/Real-Time Performance:/)).toBeTruthy();
    expect(screen.getByText(/sub-100ms response time/i)).toBeTruthy();
  });

  it('should clarify educational vs research use cases (Requirement 14.3)', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    expect(screen.getAllByText(/Use Q-FRAG For:/)[0]).toBeTruthy();
    expect(screen.getAllByText(/Don't Use Q-FRAG For:/)[0]).toBeTruthy();
  });

  it('should provide references to production-grade simulators (Requirement 14.4, 14.5)', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    // Switch to production tools tab
    const alternativesTab = screen.getByText('Production Tools');
    fireEvent.click(alternativesTab);
    
    // Check for simulator references
    expect(screen.getAllByText(/Qiskit Aer/)[0]).toBeTruthy();
    expect(screen.getAllByText(/QuTiP/)[0]).toBeTruthy();
    expect(screen.getAllByText(/Cirq/)[0]).toBeTruthy();
    expect(screen.getAllByText(/Q#/)[0]).toBeTruthy();
    
    // Check for links
    const links = screen.getAllByRole('link');
    expect(links.length).toBeGreaterThan(0);
    expect(links.some(link => link.getAttribute('href')?.includes('qiskit.org'))).toBe(true);
    expect(links.some(link => link.getAttribute('href')?.includes('qutip.org'))).toBe(true);
  });

  it('should display limitations information', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    // Switch to limitations tab
    const limitationsTab = screen.getByText('Limitations');
    fireEvent.click(limitationsTab);
    
    expect(screen.getByText(/Strong Noise Regimes/)).toBeTruthy();
    expect(screen.getByText(/Ultra-Short Time Scales/)).toBeTruthy();
    expect(screen.getByText(/Quantitative Predictions/)).toBeTruthy();
    expect(screen.getByText(/Multi-Qubit Systems/)).toBeTruthy();
  });

  it('should display key takeaway message', () => {
    const onClose = vi.fn();
    render(<AccuracyInfoPanel isOpen={true} onClose={onClose} />);
    
    expect(screen.getByText(/Key Takeaway:/)).toBeTruthy();
    expect(screen.getByText(/entry point to quantum computing/i)).toBeTruthy();
  });
});
