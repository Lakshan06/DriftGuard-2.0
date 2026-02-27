/**
 * SLA Monitoring Warning Banner
 * 
 * Shows soft warning if simulation exceeds threshold (5s)
 */

import { useEffect, useState } from 'react';
import { getTrace, subscribeToTraceUpdates } from '../services/runanywhere';
import '../styles/sla-banner.css';

const SLA_THRESHOLD_MS = 5000; // 5 seconds

export function SLAMonitoringBanner() {
  const [slaViolation, setSlaViolation] = useState<{ name: string; duration: number } | null>(null);

  useEffect(() => {
    const checkSLA = () => {
      // Check recent traces for SLA violations
      const allTraces = Array.from((window as any).__traces?.values?.() || []);
      allTraces.forEach((trace: any) => {
        if (trace.totalDuration && trace.totalDuration > SLA_THRESHOLD_MS) {
          setSlaViolation({
            name: trace.phase,
            duration: trace.totalDuration,
          });
        }
      });
    };

    checkSLA();
    const unsubscribe = subscribeToTraceUpdates(checkSLA);
    return unsubscribe;
  }, []);

  if (!slaViolation) return null;

  return (
    <div className="sla-banner">
      <div className="sla-content">
        <span className="sla-icon">⏱️</span>
        <div className="sla-text">
          <span className="sla-title">SLA Warning</span>
          <span className="sla-message">
            {slaViolation.name} took {(slaViolation.duration / 1000).toFixed(2)}s (threshold: 5s)
          </span>
        </div>
      </div>
      <button
        className="sla-close"
        onClick={() => setSlaViolation(null)}
        aria-label="Close SLA warning"
      >
        ✕
      </button>
    </div>
  );
}
