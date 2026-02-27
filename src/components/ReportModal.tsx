/**
 * Structured Report Modal
 * 
 * Displays complete report in modal/panel format
 */

import { useState } from 'react';
import { StructuredReport, exportReport } from '../services/reports';
import '../styles/report-modal.css';

interface ReportModalProps {
  report: StructuredReport | null;
  isOpen: boolean;
  onClose: () => void;
}

export function ReportModal({ report, isOpen, onClose }: ReportModalProps) {
  const [exportFormat, setExportFormat] = useState<'json' | 'csv' | 'text'>('json');

  if (!isOpen || !report) return null;

  const handleExport = () => {
    const content = exportReport(report, exportFormat);
    const blob = new Blob([content], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `report-${report.reportId}.${exportFormat}`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const healthColor = 
    report.systemHealth.healthScore >= 80 ? 'green' :
    report.systemHealth.healthScore >= 50 ? 'amber' : 'red';

  return (
    <div className="report-modal-overlay" onClick={onClose}>
      <div className="report-modal" onClick={(e) => e.stopPropagation()}>
        <div className="report-header">
          <h2>System Report</h2>
          <button className="report-close" onClick={onClose}>✕</button>
        </div>

        <div className="report-content">
          {/* System Health */}
          <section className="report-section">
            <h3>📊 System Health</h3>
            <div className={`health-card ${healthColor}`}>
              <div className="health-score">{report.systemHealth.healthScore}%</div>
              <div className="health-status">{report.systemHealth.status}</div>
              <div className="health-message">{report.systemHealth.message}</div>
            </div>
          </section>

          {/* Workflow Summary */}
          <section className="report-section">
            <h3>✅ Workflow Summary</h3>
            <div className="workflow-summary">
              <div className="summary-stat">
                <span className="stat-label">Completed</span>
                <span className="stat-value">{report.completedWorkflowSteps.length}</span>
              </div>
              <div className="summary-stat">
                <span className="stat-label">Failed</span>
                <span className="stat-value">{report.failedSteps.length}</span>
              </div>
            </div>
          </section>

          {/* Model Lifecycle */}
          <section className="report-section">
            <h3>📋 Model Lifecycle</h3>
            <div className="lifecycle-grid">
              <div className="lifecycle-item">
                <span className="lifecycle-icon">{report.modelLifecycleSummary.registered ? '✓' : '○'}</span>
                <span>Registered</span>
              </div>
              <div className="lifecycle-item">
                <span className="lifecycle-icon">{report.modelLifecycleSummary.simulated ? '✓' : '○'}</span>
                <span>Simulated</span>
              </div>
              <div className="lifecycle-item">
                <span className="lifecycle-icon">{report.modelLifecycleSummary.driftDetected ? '⚠' : '✓'}</span>
                <span>Drift Check</span>
              </div>
              <div className="lifecycle-item">
                <span className="lifecycle-icon">{report.modelLifecycleSummary.governanceBlocked ? '✗' : '✓'}</span>
                <span>Governance</span>
              </div>
            </div>
          </section>

          {/* Risk Classification */}
          <section className="report-section">
            <h3>⚠️ Risk Classification</h3>
            <div className={`risk-card risk-${report.riskClassification.level}`}>
              <div className="risk-level">{report.riskClassification.level.toUpperCase()}</div>
              <div className="risk-score">{report.riskClassification.score}/100</div>
              <div className="risk-recommendation">{report.riskClassification.recommendation}</div>
            </div>
          </section>

          {/* Governance */}
          <section className="report-section">
            <h3>🛡️ Governance Action</h3>
            <div className={`governance-card governance-${report.governanceAction.status}`}>
              <div className="governance-status">{report.governanceAction.status}</div>
              <div className="governance-action">{report.governanceAction.action}</div>
              {report.governanceAction.reason && (
                <div className="governance-reason">{report.governanceAction.reason}</div>
              )}
            </div>
          </section>

          {/* Audit Integrity */}
          <section className="report-section">
            <h3>🔐 Audit Integrity</h3>
            <div className="audit-section">
              <div className="audit-stat">
                <span className="label">Status:</span>
                <span className="value">{report.auditIntegrity.verified ? '✓ Verified' : '✗ Issues'}</span>
              </div>
              <div className="audit-stat">
                <span className="label">Events:</span>
                <span className="value">{report.auditIntegrity.eventCount}</span>
              </div>
              <div className="audit-stat">
                <span className="label">Chain:</span>
                <span className="value">{report.auditIntegrity.chainIntegrity}</span>
              </div>
            </div>
          </section>
        </div>

        <div className="report-footer">
          <div className="export-controls">
            <select 
              value={exportFormat} 
              onChange={(e) => setExportFormat(e.target.value as any)}
              className="export-select"
            >
              <option value="json">JSON</option>
              <option value="csv">CSV</option>
              <option value="text">Text</option>
            </select>
            <button className="export-btn" onClick={handleExport}>
              📥 Export
            </button>
          </div>
          <button className="close-btn" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  );
}
