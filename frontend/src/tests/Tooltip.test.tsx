/**
 * Unit tests for Tooltip Component
 * Feature: quantum-fragility-simulator
 * Task: 23.3 Write frontend component tests
 * Requirements: 9.1
 */

import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Tooltip } from '../components/Tooltip';

describe('Tooltip', () => {
  it('should render children', () => {
    render(
      <Tooltip content="Tooltip text">
        <button>Hover me</button>
      </Tooltip>
    );
    
    expect(screen.getByRole('button', { name: 'Hover me' })).toBeDefined();
  });

  it('should not show tooltip initially', () => {
    render(
      <Tooltip content="Tooltip text">
        <button>Hover me</button>
      </Tooltip>
    );
    
    expect(screen.queryByText('Tooltip text')).toBeNull();
  });

  it('should show tooltip on mouse enter', async () => {
    const user = userEvent.setup();
    
    render(
      <Tooltip content="Tooltip text">
        <button>Hover me</button>
      </Tooltip>
    );
    
    const button = screen.getByRole('button');
    await user.hover(button);
    
    expect(screen.getByText('Tooltip text')).toBeDefined();
  });

  it('should hide tooltip on mouse leave', async () => {
    const user = userEvent.setup();
    
    render(
      <Tooltip content="Tooltip text">
        <button>Hover me</button>
      </Tooltip>
    );
    
    const button = screen.getByRole('button');
    
    // Show tooltip
    await user.hover(button);
    expect(screen.getByText('Tooltip text')).toBeDefined();
    
    // Hide tooltip
    await user.unhover(button);
    expect(screen.queryByText('Tooltip text')).toBeNull();
  });

  it('should render complex content', async () => {
    const user = userEvent.setup();
    
    const content = (
      <div>
        <strong>Title</strong>
        <p>Description text</p>
      </div>
    );
    
    render(
      <Tooltip content={content}>
        <button>Hover me</button>
      </Tooltip>
    );
    
    const button = screen.getByRole('button');
    await user.hover(button);
    
    expect(screen.getByText('Title')).toBeDefined();
    expect(screen.getByText('Description text')).toBeDefined();
  });

  it('should accept position prop', () => {
    const { rerender } = render(
      <Tooltip content="Tooltip text" position="top">
        <button>Hover me</button>
      </Tooltip>
    );
    
    // Test different positions
    rerender(
      <Tooltip content="Tooltip text" position="bottom">
        <button>Hover me</button>
      </Tooltip>
    );
    
    rerender(
      <Tooltip content="Tooltip text" position="left">
        <button>Hover me</button>
      </Tooltip>
    );
    
    rerender(
      <Tooltip content="Tooltip text" position="right">
        <button>Hover me</button>
      </Tooltip>
    );
    
    // No errors should occur
    expect(screen.getByRole('button')).toBeDefined();
  });

  it('should accept maxWidth prop', async () => {
    const user = userEvent.setup();
    
    render(
      <Tooltip content="Tooltip text" maxWidth={500}>
        <button>Hover me</button>
      </Tooltip>
    );
    
    const button = screen.getByRole('button');
    await user.hover(button);
    
    // Tooltip should be visible
    expect(screen.getByText('Tooltip text')).toBeDefined();
  });

  it('should handle multiple hover/unhover cycles', async () => {
    const user = userEvent.setup();
    
    render(
      <Tooltip content="Tooltip text">
        <button>Hover me</button>
      </Tooltip>
    );
    
    const button = screen.getByRole('button');
    
    // First cycle
    await user.hover(button);
    expect(screen.getByText('Tooltip text')).toBeDefined();
    await user.unhover(button);
    expect(screen.queryByText('Tooltip text')).toBeNull();
    
    // Second cycle
    await user.hover(button);
    expect(screen.getByText('Tooltip text')).toBeDefined();
    await user.unhover(button);
    expect(screen.queryByText('Tooltip text')).toBeNull();
  });

  it('should work with different child elements', async () => {
    const user = userEvent.setup();
    
    const { rerender } = render(
      <Tooltip content="Tooltip text">
        <button>Button</button>
      </Tooltip>
    );
    
    let element = screen.getByRole('button');
    await user.hover(element);
    expect(screen.getByText('Tooltip text')).toBeDefined();
    await user.unhover(element);
    
    rerender(
      <Tooltip content="Tooltip text">
        <span>Span element</span>
      </Tooltip>
    );
    
    element = screen.getByText('Span element');
    await user.hover(element);
    expect(screen.getByText('Tooltip text')).toBeDefined();
  });

  it('should render string content', async () => {
    const user = userEvent.setup();
    
    render(
      <Tooltip content="Simple string tooltip">
        <button>Hover me</button>
      </Tooltip>
    );
    
    const button = screen.getByRole('button');
    await user.hover(button);
    
    expect(screen.getByText('Simple string tooltip')).toBeDefined();
  });
});
