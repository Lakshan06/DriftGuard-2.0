/**
 * Structured Report Modal — Minimal UI
 */
import { useState } from 'react';
import { StructuredReport, exportReport } from '../services/reports';

interface ReportModalProps {
  report: StructuredReport | null;
  isOpen: boolean;
  onClose: () => void;
}

function StatusDot({ ok }: { ok: boolean }) {
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
      width: 18, height: 18, borderRadius: '50%', flexShrink: 0,
      background: ok ? 'var(--green-dim)' : 'var(--red-dim)',
      border: `1px solid ${ok ? 'rgba(16,185,129,0.3)' : 'rgba(239,68,68,0.3)'}`,
      color: ok ? 'var(--green)' : 'var(--red)',
      fontSize: 10, fontWeight: 700,
    }}>
      {ok ? '✓' : '✗'}
    </span>
  );
}

export function ReportModal({ report, isOpen, onClose }: ReportModalProps) {
  const [exportFormat, setExportFormat] = useState<'json' | 'csv' | 'text'>('json');

  if (!isOpen || !report) return null;

  const handleExport = () => {
    const content = exportReport(report, exportFormat);
    const mimeType = exportFormat === 'json' ? 'application/json' : 'text/plain';
    const blob = new Blob([content], { type: mimeType });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `driftguard-report-${Date.now()}.${exportFormat}`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const health = report.systemHealth;
  const healthColor = health.healthScore >= 80 ? 'var(--green)' : health.healthScore >= 50 ? 'var(--yellow)' : 'var(--red)';
  const riskLevelColor = report.riskClassification.level === 'low' ? 'var(--green)'
    : report.riskClassification.level === 'medium' ? 'var(--yellow)'
    : 'var(--red)';
  const govColor = report.governanceAction.status === 'approved' ? 'var(--green)'
    : report.governanceAction.status === 'blocked' ? 'var(--red)'
    : 'var(--yellow)';

  const Row = ({ label, value }: { label: string; value: string | number }) => (
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '6px 0', borderBottom: '1px solid var(--border)' }}>
      <span style={{ fontSize: 12, color: 'var(--text-3)' }}>{label}</span>
      <span style={{ fontSize: 12, color: 'var(--text-1)', fontWeight: 500 }}>{value}</span>
    </div>
  );

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div
        className="modal"
        style={{ maxWidth: 640 }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="modal-header">
          <div>
            <div className="modal-title">System Report</div>
            <div style={{ fontSize: 11, color: 'var(--text-3)', marginTop: 2 }}>
              Generated {new Date(report.generatedAt).toLocaleString()}
            </div>
          </div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>

        {/* Body */}
        <div className="modal-body" style={{ gap: 'var(--s5)' }}>

          {/* System Health */}
          <div style={{ background: 'var(--bg-3)', border: '1px solid var(--border)', borderRadius: 'var(--r3)', padding: 'var(--s4)' }}>
            <div style={{ fontSize: 11, color: 'var(--text-3)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 'var(--s3)' }}>
              📊 System Health
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--s4)' }}>
              <div style={{ fontSize: 32, fontWeight: 700, color: healthColor, letterSpacing: '-0.03em', lineHeight: 1 }}>
                {health.healthScore}%
              </div>
              <div>
                <div style={{ fontSize: 13, fontWeight: 600, color: healthColor, textTransform: 'uppercase' }}>
                  {health.status}
                </div>
                <div style={{ fontSize: 12, color: 'var(--text-2)', marginTop: 2 }}>{health.message}</div>
              </div>
            </div>
          </div>

          {/* Workflow Stats */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--s3)' }}>
            <div style={{ background: 'var(--green-dim)', border: '1px solid rgba(16,185,129,0.2)', borderRadius: 'var(--r3)', padding: 'var(--s4)', textAlign: 'center' }}>
              <div style={{ fontSize: 24, fontWeight: 700, color: 'var(--green)' }}>{report.completedWorkflowSteps.length}</div>
              <div style={{ fontSize: 11, color: 'var(--green)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Steps Completed</div>
            </div>
            <div style={{ background: report.failedSteps.length > 0 ? 'var(--red-dim)' : 'var(--bg-3)', border: `1px solid ${report.failedSteps.length > 0 ? 'rgba(239,68,68,0.2)' : 'var(--border)'}`, borderRadius: 'var(--r3)', padding: 'var(--s4)', textAlign: 'center' }}>
              <div style={{ fontSize: 24, fontWeight: 700, color: report.failedSteps.length > 0 ? 'var(--red)' : 'var(--text-1)' }}>{report.failedSteps.length}</div>
              <div style={{ fontSize: 11, color: report.failedSteps.length > 0 ? 'var(--red)' : 'var(--text-3)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Steps Failed</div>
            </div>
          </div>

          {/* Model Lifecycle */}
          <div>
            <div style={{ fontSize: 11, color: 'var(--text-3)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 'var(--s3)' }}>
              📋 Model Lifecycle
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 'var(--s2)' }}>
              {[
                { label: 'Registered', ok: report.modelLifecycleSummary.registered },
                { label: 'Simulated', ok: report.modelLifecycleSummary.simulated },
                { label: 'No Drift', ok: !report.modelLifecycleSummary.driftDetected },
                { label: 'Gov. OK', ok: !report.modelLifecycleSummary.governanceBlocked },
              ].map(({ label, ok }) => (
                <div key={label} style={{ background: 'var(--bg-3)', border: '1px solid var(--border)', borderRadius: 'var(--r2)', padding: 'var(--s3)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 'var(--s2)' }}>
                  <StatusDot ok={ok} />
                  <span style={{ fontSize: 11, color: 'var(--text-2)', textAlign: 'center' }}>{label}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Risk + Governance */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--s3)' }}>
            <div style={{ background: 'var(--bg-3)', border: '1px solid var(--border)', borderRadius: 'var(--r3)', padding: 'var(--s4)' }}>
              <div style={{ fontSize: 11, color: 'var(--text-3)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 'var(--s3)' }}>⚠️ Risk</div>
              <Row label="Level" value={report.riskClassification.level.toUpperCase()} />
              <Row label="Score" value={`${report.riskClassification.score}/100`} />
              <Row label="Trend" value={report.riskClassification.trend} />
              <div style={{ marginTop: 'var(--s3)', fontSize: 12, color: riskLevelColor, fontWeight: 500 }}>
                {report.riskClassification.recommendation}
              </div>
            </div>
            <div style={{ background: 'var(--bg-3)', border: '1px solid var(--border)', borderRadius: 'var(--r3)', padding: 'var(--s4)' }}>
              <div style={{ fontSize: 11, color: 'var(--text-3)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 'var(--s3)' }}>🛡️ Governance</div>
              <Row label="Status" value={report.governanceAction.status} />
              <Row label="Events" value={report.auditIntegrity.eventCount} />
              <Row label="Chain" value={report.auditIntegrity.chainIntegrity} />
              <div style={{ marginTop: 'var(--s3)', fontSize: 12, color: govColor, fontWeight: 500 }}>
                {report.governanceAction.action}
              </div>
            </div>
          </div>

        </div>

        {/* Footer */}
        <div className="modal-footer">
          <select
            value={exportFormat}
            onChange={(e) => setExportFormat(e.target.value as any)}
            style={{ padding: '6px 10px', background: 'var(--bg-3)', border: '1px solid var(--border-2)', borderRadius: 'var(--r2)', color: 'var(--text-1)', fontSize: 12, cursor: 'pointer' }}
          >
            <option value="json">JSON</option>
            <option value="csv">CSV</option>
            <option value="text">Text</option>
          </select>
          <button className="btn btn-secondary btn-sm" onClick={handleExport}>
            📥 Export
          </button>
          <button className="btn btn-primary btn-sm" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
