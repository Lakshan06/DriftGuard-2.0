/**
 * System Health Badge Component
 * 
 * Real-time health indicator with color-coded status
 * Shows in dashboard header with soft glow effect
 */

import { useEffect, useState } from 'react';
import { getSystemHealthScore, subscribeToTraceUpdates } from '../services/runanywhere';
import '../styles/health-badge.css';

interface SystemHealthBadgeProps {
  className?: string;
}

export function SystemHealthBadge({ className = '' }: SystemHealthBadgeProps) {
  const [healthScore, setHealthScore] = useState(100);

  useEffect(() => {
    // Initial score
    setHealthScore(getSystemHealthScore());

    // Subscribe to updates
    const unsubscribe = subscribeToTraceUpdates(() => {
      setHealthScore(getSystemHealthScore());
    });

    return unsubscribe;
  }, []);

  const getStatusColor = () => {
    if (healthScore >= 80) return 'green';
    if (healthScore >= 50) return 'amber';
    return 'red';
  };

  const getStatusText = () => {
    if (healthScore >= 80) return 'Stable';
    if (healthScore >= 50) return 'Degraded';
    return 'Critical';
  };

  return (
    <div className={`system-health-badge ${getStatusColor()} ${className}`}>
      <span className="health-icon">●</span>
      <span className="health-text">
        System Health: {healthScore}% <span className="status-label">{getStatusText()}</span>
      </span>
    </div>
  );
}
