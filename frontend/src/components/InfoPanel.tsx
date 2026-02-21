/**
 * InfoPanel Component
 * Feature: quantum-fragility-simulator
 * 
 * Displays educational information about quantum concepts.
 * Provides detailed explanations of T1/T2 relationship and coherence.
 * 
 * Validates: Requirements 9.3
 */

import { useState } from 'react';
import styles from './InfoPanel.module.css';

interface InfoPanelProps {
  title: string;
  children: React.ReactNode;
  defaultExpanded?: boolean;
}

export function InfoPanel({ title, children, defaultExpanded = false }: InfoPanelProps) {
  const [isExpanded, setIsExpanded] = useState(defaultExpanded);

  return (
    <div className={styles.container}>
      <button
        className={styles.header}
        onClick={() => setIsExpanded(!isExpanded)}
        aria-expanded={isExpanded}
      >
        <span className={styles.icon}>{isExpanded ? '▼' : '▶'}</span>
        <span className={styles.title}>{title}</span>
      </button>
      {isExpanded && (
        <div className={styles.content}>
          {children}
        </div>
      )}
    </div>
  );
}
