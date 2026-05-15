/**
 * Demo Mode Performance Overlay
 * 
 * Toggle to show live trace steps and durations
 */

import { useState, useEffect } from 'react';
import { getAllTraces, subscribeToTraceUpdates } from '../services/runanywhere';
import '../styles/demo-overlay.css';

export function DemoModePerformanceOverlay() {
  const [isEnabled, setIsEnabled] = useState(false);
  const [traces, setTraces] = useState<any[]>([]);

  useEffect(() => {
    const updateTraces = () => {
      const allTraces = getAllTraces();
      const recentTraces = allTraces.slice(-10); // Last 10 traces
      setTraces(recentTraces);
      
      // Auto-enable if there's an active trace
      if (recentTraces.some(t => t.status === 'in_progress') && !isEnabled) {
        setIsEnabled(true);
      }
    };

    updateTraces();
    const unsubscribe = subscribeToTraceUpdates(updateTraces);
    return unsubscribe;
  }, [isEnabled]);

  if (!isEnabled) {
    return (
      <button className="demo-toggle" onClick={() => setIsEnabled(true)} title="View RunAnywhere Traces">
        ⚡ RunAnywhere
      </button>
    );
  }

  return (
    <div className="demo-overlay">
      <div className="demo-header">
        <h4>Performance Trace</h4>
        <button className="demo-close" onClick={() => setIsEnabled(false)}>
          ✕
        </button>
      </div>

      <div className="demo-content">
        {traces.length === 0 ? (
          <p className="demo-empty">No traces recorded yet</p>
        ) : (
          <div className="demo-traces">
            {traces.map((trace, idx) => (
              <div key={idx} className="demo-trace-item">
                <div className="trace-phase">{trace.phase.toUpperCase()}</div>
                <div className="trace-duration">
                  {trace.totalDuration ? `${trace.totalDuration}ms` : 'pending'}
                </div>
                <div className="trace-steps">
                  {trace.checkpoints.map((cp: any, cidx: number) => (
                    <div key={cidx} className="step-item">
                      <span className={`step-status ${cp.status}`}>
                        {cp.status === 'success' ? '✓' : '✗'}
                      </span>
                      <span className="step-name">{cp.name}</span>
                      <span className="step-duration">{cp.duration}ms</span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
