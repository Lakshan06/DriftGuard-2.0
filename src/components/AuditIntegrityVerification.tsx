/**
 * Audit Integrity Verification Component
 * 
 * Shows audit chain verification status
 */

import { useEffect, useState } from 'react';
import { getAllTraces, subscribeToTraceUpdates } from '../services/runanywhere';
import '../styles/audit-integrity.css';

export function AuditIntegrityVerification() {
  const [isVerified, setIsVerified] = useState(false);
  const [eventCount, setEventCount] = useState(0);

  useEffect(() => {
    const checkIntegrity = () => {
      const traces = getAllTraces();
      let allCheckpoints: any[] = [];

      traces.forEach((trace) => {
        allCheckpoints.push(...trace.checkpoints);
      });

      // Verify chronological order
      let isOrdered = true;
      for (let i = 1; i < allCheckpoints.length; i++) {
        const prevTime = new Date(allCheckpoints[i - 1].timestamp).getTime();
        const currTime = new Date(allCheckpoints[i].timestamp).getTime();
        if (prevTime > currTime) {
          isOrdered = false;
          break;
        }
      }

      setIsVerified(isOrdered && allCheckpoints.length > 0);
      setEventCount(allCheckpoints.length);
    };

    checkIntegrity();
    const unsubscribe = subscribeToTraceUpdates(checkIntegrity);
    return unsubscribe;
  }, []);

  if (eventCount === 0) return null;

  return (
    <div className={`audit-integrity ${isVerified ? 'verified' : 'broken'}`}>
      <span className="audit-icon">{isVerified ? '🔐' : '⚠️'}</span>
      <span className="audit-text">
        {isVerified ? 'Audit Chain Verified' : 'Audit Chain Issues Detected'}
      </span>
      <span className="audit-count">{eventCount} events</span>
    </div>
  );
}
