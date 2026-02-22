/**
 * Unit tests for InfoPanel Component
 * Feature: quantum-fragility-simulator
 * Task: 23.3 Write frontend component tests
 * Requirements: 9.3
 */

import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { InfoPanel } from '../components/InfoPanel';

describe('InfoPanel', () => {
  it('should render with title', () => {
    render(
      <InfoPanel title="Test Title">
        <p>Test content</p>
      </InfoPanel>
    );
    
    expect(screen.getByText('Test Title')).toBeDefined();
  });

  it('should be collapsed by default', () => {
    render(
      <InfoPanel title="Test Title">
        <p>Test content</p>
      </InfoPanel>
    );
    
    // Content should not be visible
    expect(screen.queryByText('Test content')).toBeNull();
    
    // Button should have aria-expanded=false
    const button = screen.getByRole('button');
    expect(button.getAttribute('aria-expanded')).toBe('false');
  });

  it('should expand when defaultExpanded is true', () => {
    render(
      <InfoPanel title="Test Title" defaultExpanded={true}>
        <p>Test content</p>
      </InfoPanel>
    );
    
    // Content should be visible
    expect(screen.getByText('Test content')).toBeDefined();
    
    // Button should have aria-expanded=true
    const button = screen.getByRole('button');
    expect(button.getAttribute('aria-expanded')).toBe('true');
  });

  it('should toggle content visibility when clicked', async () => {
    const user = userEvent.setup();
    
    render(
      <InfoPanel title="Test Title">
        <p>Test content</p>
      </InfoPanel>
    );
    
    const button = screen.getByRole('button');
    
    // Initially collapsed
    expect(screen.queryByText('Test content')).toBeNull();
    
    // Click to expand
    await user.click(button);
    expect(screen.getByText('Test content')).toBeDefined();
    expect(button.getAttribute('aria-expanded')).toBe('true');
    
    // Click to collapse
    await user.click(button);
    expect(screen.queryByText('Test content')).toBeNull();
    expect(button.getAttribute('aria-expanded')).toBe('false');
  });

  it('should show expand icon when collapsed', () => {
    render(
      <InfoPanel title="Test Title">
        <p>Test content</p>
      </InfoPanel>
    );
    
    expect(screen.getByText('▶')).toBeDefined();
  });

  it('should show collapse icon when expanded', () => {
    render(
      <InfoPanel title="Test Title" defaultExpanded={true}>
        <p>Test content</p>
      </InfoPanel>
    );
    
    expect(screen.getByText('▼')).toBeDefined();
  });

  it('should render complex children content', () => {
    render(
      <InfoPanel title="Test Title" defaultExpanded={true}>
        <div>
          <h3>Subtitle</h3>
          <p>Paragraph 1</p>
          <p>Paragraph 2</p>
          <ul>
            <li>Item 1</li>
            <li>Item 2</li>
          </ul>
        </div>
      </InfoPanel>
    );
    
    expect(screen.getByText('Subtitle')).toBeDefined();
    expect(screen.getByText('Paragraph 1')).toBeDefined();
    expect(screen.getByText('Paragraph 2')).toBeDefined();
    expect(screen.getByText('Item 1')).toBeDefined();
    expect(screen.getByText('Item 2')).toBeDefined();
  });

  it('should have proper accessibility attributes', () => {
    render(
      <InfoPanel title="Test Title">
        <p>Test content</p>
      </InfoPanel>
    );
    
    const button = screen.getByRole('button');
    expect(button.getAttribute('aria-expanded')).toBeDefined();
  });

  it('should maintain state across multiple toggles', async () => {
    const user = userEvent.setup();
    
    render(
      <InfoPanel title="Test Title">
        <p>Test content</p>
      </InfoPanel>
    );
    
    const button = screen.getByRole('button');
    
    // Toggle multiple times
    await user.click(button); // Expand
    expect(screen.getByText('Test content')).toBeDefined();
    
    await user.click(button); // Collapse
    expect(screen.queryByText('Test content')).toBeNull();
    
    await user.click(button); // Expand again
    expect(screen.getByText('Test content')).toBeDefined();
    
    await user.click(button); // Collapse again
    expect(screen.queryByText('Test content')).toBeNull();
  });
});
