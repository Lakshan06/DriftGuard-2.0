/**
 * Bottleneck Detection Panel Component
 * 
 * Identifies slowest workflow step and highlights in warning tone
 */

import { useState, useEffect } from 'react';
import { getAllTraces, subscribeToTraceUpdates } from '../services/runanywhere';
import '../styles/bottleneck-panel.css';

interface BottleneckData {
  stepName: string;
  duration: number;
  phase: string;
  percentage: number;
}

export function BottleneckDetectionPanel() {
  const [bottleneck, setBottleneck] = useState<BottleneckData | null>(null);

  useEffect(() => {
    const updateBottleneck = () => {
      const traces = getAllTraces();
      let slowestCheckpoint: BottleneckData | null = null;
      let maxDuration = 0;
      let totalDuration = 0;

      traces.forEach((trace) => {
        trace.checkpoints.forEach((cp) => {
          totalDuration += cp.duration || 0;
          if ((cp.duration || 0) > maxDuration) {
            maxDuration = cp.duration || 0;
            slowestCheckpoint = {
              stepName: cp.name,
              duration: cp.duration || 0,
              phase: trace.phase,
              percentage: totalDuration > 0 ? ((cp.duration || 0) / totalDuration) * 100 : 0,
            };
          }
        });
      });

      if (slowestCheckpoint && maxDuration > 100) {
        // Only show if significant (>100ms)
        setBottleneck(slowestCheckpoint);
      } else {
        setBottleneck(null);
      }
    };

    updateBottleneck();
    const unsubscribe = subscribeToTraceUpdates(updateBottleneck);
    return unsubscribe;
  }, []);

  if (!bottleneck) return null;

  return (
    <div className="bottleneck-panel">
      <div className="bottleneck-header">
        <span className="bottleneck-icon">⚠️</span>
        <h4>Bottleneck Detected</h4>
      </div>
      <div className="bottleneck-content">
        <div className="bottleneck-step">
          <span className="step-name">{bottleneck.stepName}</span>
          <span className="step-phase">{bottleneck.phase}</span>
        </div>
        <div className="bottleneck-duration">
          <span className="duration-value">{bottleneck.duration}ms</span>
          <div className="duration-bar">
            <div
              className="duration-fill"
              style={{ width: `${Math.min(bottleneck.percentage, 100)}%` }}
            ></div>
          </div>
        </div>
      </div>
    </div>
  );
}
