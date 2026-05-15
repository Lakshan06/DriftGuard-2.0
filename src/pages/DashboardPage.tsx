import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { modelAPI } from '../services/api';
import { LoadingSpinner, ErrorMessage } from '../components/Common';
import { StatusBadge } from '../components/StatusBadge';
import { ModelRegistrationModal } from '../components/ModelRegistrationModal';
import { SystemHealthBadge } from '../components/SystemHealthBadge';
import { BottleneckDetectionPanel } from '../components/BottleneckDetectionPanel';
import { SimulationComparisonPanel } from '../components/SimulationComparisonPanel';
import { SLAMonitoringBanner } from '../components/SLAMonitoringBanner';
import { DemoModePerformanceOverlay } from '../components/DemoModePerformanceOverlay';
import { AuditIntegrityVerification } from '../components/AuditIntegrityVerification';
import { ReportModal } from '../components/ReportModal';
import { generateStructuredReport, StructuredReport } from '../services/reports';
import { initializeRunAnywhereSDK } from '../services/runanywhere';
import { tracedCreateModel } from '../services/traceIntegration';

interface Model {
  id: string | number;
  model_name: string;
  name?: string;
  status: string;
  deployment_status?: string;
  risk_score?: number;
  version: string;
  created_at: string;
  last_updated?: string;
}

export function DashboardPage() {
  const [models, setModels] = useState<Model[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [deletingId, setDeletingId] = useState<string | number | null>(null);
  const [report, setReport] = useState<StructuredReport | null>(null);
  const [isReportOpen, setIsReportOpen] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    initializeRunAnywhereSDK().catch((err) => console.error('SDK init failed:', err));
  }, []);

  useEffect(() => { fetchModels(); }, []);

  const fetchModels = async () => {
    try {
      setLoading(true);
      setError('');
      const token = localStorage.getItem('authToken');
      if (!token) { navigate('/login', { replace: true }); return; }
      const response = await modelAPI.getModels();
      const modelsList = response.data.items || response.data.models || response.data || [];
      setModels(Array.isArray(modelsList) ? modelsList : []);
    } catch (err: any) {
      const errorMsg = err.message || 'Failed to load models';
      if (errorMsg.includes('401') || errorMsg.includes('Unauthorized') || errorMsg.includes('credentials')) {
        localStorage.removeItem('authToken');
        localStorage.removeItem('userEmail');
        localStorage.removeItem('userName');
        navigate('/login', { replace: true });
        return;
      }
      setError(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const handleRegisterModel = async (formData: any) => {
    try {
      const modelData = {
        ...formData,
        schema_definition: formData.schema_definition ? JSON.parse(formData.schema_definition) : null,
        training_accuracy: formData.training_accuracy ? parseFloat(formData.training_accuracy) : null,
        fairness_baseline: formData.fairness_baseline ? parseFloat(formData.fairness_baseline) : null,
      };
      await tracedCreateModel(modelData);
      await fetchModels();
    } catch (err: any) {
      setError(err.message || 'Failed to register model');
    }
  };

  const handleDeleteModel = async (e: React.MouseEvent, id: string | number, name: string) => {
    e.stopPropagation(); // Prevent card click navigation
    if (!window.confirm(`Remove "${name}"? This cannot be undone.`)) return;
    setDeletingId(id);
    try {
      await modelAPI.deleteModel(id);
      setModels(prev => prev.filter(m => m.id !== id));
    } catch (err: any) {
      alert(err.message || 'Failed to delete model');
    } finally {
      setDeletingId(null);
    }
  };

  const handleGenerateReport = async () => {
    try {
      setLoading(true);
      const newReport = await generateStructuredReport();
      setReport(newReport);
      setIsReportOpen(true);
    } catch (err: any) {
      setError(err.message || 'Failed to generate report');
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage message={error} onRetry={fetchModels} />;

  return (
    <div className="page">

      {/* Page header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 'var(--s6)' }}>
        <div>
          <h1 style={{ fontSize: 20, fontWeight: 600, color: 'var(--text-1)', letterSpacing: '-0.02em' }}>Dashboard</h1>
          <p style={{ color: 'var(--text-3)', fontSize: 13, marginTop: 2 }}>Monitor AI models and governance status</p>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--s3)' }}>
          <SystemHealthBadge />
          <button className="btn btn-secondary btn-sm" onClick={handleGenerateReport}>
            📋 Report
          </button>
          <button className="btn btn-primary btn-sm" onClick={() => setIsModalOpen(true)}>
            + Register Model
          </button>
        </div>
      </div>

      {/* Banners */}
      <SLAMonitoringBanner />
      <BottleneckDetectionPanel />
      <SimulationComparisonPanel />

      {/* Audit */}
      <div style={{ marginBottom: 'var(--s4)' }}>
        <AuditIntegrityVerification />
      </div>

      {/* Model Grid */}
      <div className="models-grid">
        {models.length === 0 ? (
          <div className="empty-state">
            <span style={{ fontSize: 32 }}>🗂️</span>
            <p>No models registered yet.</p>
            <button className="btn btn-primary btn-sm" onClick={() => setIsModalOpen(true)}>
              Register Your First Model
            </button>
          </div>
        ) : (
          models.map((model) => {
            const modelName = model.name || model.model_name || 'Unnamed Model';
            const isDeleting = deletingId === model.id;
            return (
              <div
                key={model.id}
                className="model-card"
                onClick={() => navigate(`/model/${model.id}`)}
                style={{ opacity: isDeleting ? 0.5 : 1, position: 'relative' }}
              >
                {/* Header */}
                <div className="card-header">
                  <h3 style={{ fontSize: 14, fontWeight: 500, color: 'var(--text-1)', flex: 1 }}>
                    {modelName}
                  </h3>
                  <StatusBadge status={model.status || 'draft'}>{model.status || 'draft'}</StatusBadge>
                </div>

                {/* Metrics */}
                <div className="card-body">
                  <div className="metric">
                    <span className="label">Version</span>
                    <span className="value">{model.version || 'N/A'}</span>
                  </div>
                  <div className="metric">
                    <span className="label">Risk Score</span>
                    <span className={`value risk-${getRiskLevel(model.risk_score)}`}>
                      {typeof model.risk_score === 'number' ? model.risk_score.toFixed(2) : 'N/A'}
                    </span>
                  </div>
                  <div className="metric">
                    <span className="label">Last Updated</span>
                    <span className="value">
                      {(model.last_updated || model.created_at)
                        ? new Date(model.last_updated || model.created_at).toLocaleDateString()
                        : 'N/A'}
                    </span>
                  </div>
                </div>

                {/* Footer */}
                <div className="card-footer" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <button
                    className="btn btn-secondary btn-sm"
                    onClick={(e) => { e.stopPropagation(); navigate(`/model/${model.id}`); }}
                  >
                    View Details →
                  </button>
                  <button
                    className="btn btn-sm"
                    disabled={isDeleting}
                    onClick={(e) => handleDeleteModel(e, model.id, modelName)}
                    style={{
                      background: 'transparent',
                      border: '1px solid rgba(239,68,68,0.25)',
                      color: 'var(--red)',
                      transition: 'all 150ms ease',
                    }}
                    onMouseEnter={e => {
                      (e.currentTarget as HTMLButtonElement).style.background = 'var(--red-dim)';
                    }}
                    onMouseLeave={e => {
                      (e.currentTarget as HTMLButtonElement).style.background = 'transparent';
                    }}
                  >
                    {isDeleting ? '...' : '🗑 Remove'}
                  </button>
                </div>
              </div>
            );
          })
        )}
      </div>

      {/* Modals */}
      <ModelRegistrationModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onSubmit={handleRegisterModel}
      />
      <ReportModal
        report={report}
        isOpen={isReportOpen}
        onClose={() => setIsReportOpen(false)}
      />
      <DemoModePerformanceOverlay />
    </div>
  );
}

function getRiskLevel(score: number | undefined): 'low' | 'medium' | 'high' {
  const n = typeof score === 'number' ? score : 0;
  if (n < 0.3) return 'low';
  if (n < 0.7) return 'medium';
  return 'high';
}