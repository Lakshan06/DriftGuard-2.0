import React, { useState } from 'react';
import { dashboardAPI } from '../services/dashboardAPI';

// Executive Summary Card Component
export function ExecutiveSummaryCard({ data }: { data: any }) {
  if (!data || data.error) {
    return (
      <div className="flex items-center justify-center h-full">
        <p className="text-secondary" style={{ letterSpacing: '0.2px' }}>Unable to load summary data</p>
      </div>
    );
  }

  // Safe numeric values with fallback - using correct field names
  const totalModels = data.total_models || 0;
  const modelsAtRisk = data.models_at_risk || 0;
  const modelsDeployed = data.models_deployed || 0;  // Fixed: use models_deployed instead of active_overrides
  const complianceScore = Math.max(0, Math.min(100, data.average_compliance_score || 0));

  const complianceColor = 
    complianceScore >= 90 ? 'var(--color-success-light)' :
    complianceScore >= 75 ? 'var(--color-info)' :
    complianceScore >= 50 ? 'var(--color-warning)' :
    'var(--color-danger-light)';

  return (
    <div className="grid grid-cols-4 gap-6">
      <div className="glass-card metric-card">
        <span className="metric-label">Total Models</span>
        <span className="metric-value" style={{ letterSpacing: '0.5px' }}>{totalModels}</span>
      </div>
      <div className="glass-card metric-card">
        <span className="metric-label">At Risk</span>
        <span className="metric-value" style={{ color: 'var(--color-danger-light)', letterSpacing: '0.5px' }}>{modelsAtRisk}</span>
      </div>
      <div className="glass-card metric-card">
        <span className="metric-label">Deployed</span>
        <span className="metric-value" style={{ color: 'var(--color-success-light)', letterSpacing: '0.5px' }}>{modelsDeployed}</span>
      </div>
      <div className="glass-card metric-card">
        <span className="metric-label">Compliance Score</span>
        <span className="metric-value" style={{ color: complianceColor, letterSpacing: '0.5px' }}>
          {complianceScore.toFixed(1)}%
        </span>
      </div>
    </div>
  );
}

// Risk Overview Chart Component
export function RiskOverviewChart({ data }: { data: any }) {
  // Safe defaults for all conditions
  const hasValidData = data && 
    !data.error && 
    data.trends && 
    Array.isArray(data.trends) && 
    data.trends.length > 0;

  // If no valid data but backend returned a structure, check if it has demo data
  const hasDemoData = data && 
    data.trends && 
    Array.isArray(data.trends) &&
    data.trends.length > 0;

  if (!hasValidData && !hasDemoData) {
    // Generate demo data if nothing is available
    const demoTrends = [];
    for (let i = 9; i >= 0; i--) {
      const date = new Date();
      date.setDate(date.getDate() - i);
      demoTrends.push({
        date: date.toISOString().split('T')[0],
        model_count: 2 + Math.floor(Math.random() * 4),
        avg_risk: (30 + Math.random() * 40).toFixed(1),
        max_risk: (60 + Math.random() * 30).toFixed(1),
        min_risk: (10 + Math.random() * 20).toFixed(1)
      });
    }
    return (
      <div>
        <div className="flex items-center justify-between mb-4">
          <h4 style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px', fontWeight: 'var(--font-weight-bold)' }}>Risk Trends (Last 30 Days)</h4>
          <div className="badge badge-warning">Demo Data</div>
        </div>
        <div className="table-container">
          <table className="table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Models</th>
                <th>Avg Risk</th>
                <th>Max Risk</th>
              </tr>
            </thead>
            <tbody>
              {demoTrends.map((trend: any, idx: number) => (
                <tr key={idx}>
                  <td>{trend.date}</td>
                  <td>{trend.model_count}</td>
                  <td>{trend.avg_risk}</td>
                  <td>{trend.max_risk}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    );
  }

  // Safely get days value with fallback
  const days = data?.days || 30;
  
  // Safe render with null checks
  const trends = (data?.trends || []).slice(-10).filter((t: any) => t !== null && t !== undefined);

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h4 style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px', fontWeight: 'var(--font-weight-bold)' }}>Risk Trends (Last {days} Days)</h4>
        <div className="badge badge-success">Active</div>
      </div>
      <div className="table-container">
        <table className="table">
          <thead>
            <tr>
              <th>Date</th>
              <th>Models</th>
              <th>Avg Risk</th>
              <th>Max Risk</th>
            </tr>
          </thead>
          <tbody>
            {trends.map((trend: any, idx: number) => (
              <tr key={idx}>
                <td>{trend.date || 'N/A'}</td>
                <td>{trend.model_count || 0}</td>
                <td><span style={{ color: trend.avg_risk > 50 ? 'var(--color-warning)' : 'var(--color-success-light)' }}>{((trend.avg_risk !== undefined && trend.avg_risk !== null) ? trend.avg_risk : 0).toFixed(1)}</span></td>
                <td><span style={{ color: trend.max_risk > 70 ? 'var(--color-danger-light)' : 'var(--color-warning)' }}>{((trend.max_risk !== undefined && trend.max_risk !== null) ? trend.max_risk : 0).toFixed(1)}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// Deployment Trend Chart Component
export function DeploymentTrendChart({ data }: { data: any }) {
  // Safe defaults for all conditions
  const hasValidData = data && 
    !data.error && 
    data.deployments && 
    Array.isArray(data.deployments) && 
    data.deployments.length > 0;

  // If no valid data but backend returned a structure, check if it has demo data
  const hasDemoData = data && 
    data.deployments && 
    Array.isArray(data.deployments) &&
    data.deployments.length > 0;

  if (!hasValidData && !hasDemoData) {
    // Generate demo deployment data if nothing is available
    const demoDeployments = [];
    for (let i = 9; i >= 0; i--) {
      const date = new Date();
      date.setDate(date.getDate() - i);
      const total = 1 + (i % 4);
      const successful = Math.max(0, total - (i % 3));
      const blocked = total - successful;
      demoDeployments.push({
        date: date.toISOString().split('T')[0],
        total_deployments: total,
        successful_deployments: successful,
        blocked_count: blocked
      });
    }
    return (
      <div>
        <div className="flex items-center justify-between mb-4">
          <h4 style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px', fontWeight: 'var(--font-weight-bold)' }}>Deployment Trends (Last 30 Days)</h4>
          <div className="badge badge-warning">Demo Data</div>
        </div>
        <div className="table-container">
          <table className="table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Total</th>
                <th>Successful</th>
                <th>Blocked</th>
              </tr>
            </thead>
            <tbody>
              {demoDeployments.map((dep: any, idx: number) => (
                <tr key={idx}>
                  <td>{dep.date}</td>
                  <td>{dep.total_deployments}</td>
                  <td><span style={{ color: 'var(--color-success-light)' }}>{dep.successful_deployments}</span></td>
                  <td><span style={{ color: 'var(--color-danger-light)' }}>{dep.blocked_count}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    );
  }

  // Safely get days value with fallback
  const days = data?.days || 30;
  
  // Safe render with null checks
  const deployments = (data?.deployments || []).slice(-10).filter((d: any) => d !== null && d !== undefined);

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h4 style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px', fontWeight: 'var(--font-weight-bold)' }}>Deployment Trends (Last {days} Days)</h4>
        <div className="badge badge-success">Active</div>
      </div>
      <div className="table-container">
        <table className="table">
          <thead>
            <tr>
              <th>Date</th>
              <th>Total</th>
              <th>Successful</th>
              <th>Blocked</th>
            </tr>
          </thead>
          <tbody>
            {deployments.map((dep: any, idx: number) => (
              <tr key={idx}>
                <td>{dep.date || 'N/A'}</td>
                <td>{dep.total_deployments || 0}</td>
                <td><span style={{ color: 'var(--color-success-light)' }}>{dep.successful_deployments || 0}</span></td>
                <td><span style={{ color: 'var(--color-danger-light)' }}>{dep.blocked_count || 0}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// Compliance Distribution Widget Component
export function ComplianceDistributionWidget({ data }: { data: any }) {
  // Safe defaults for all conditions
  if (!data || data.error) {
    return (
      <div className="flex items-center justify-center h-48">
        <p className="text-muted">Compliance distribution unavailable</p>
      </div>
    );
  }

  // Safe numeric values with fallback to 0
  const total = Math.max(data.total_models || 0, 1); // Prevent division by zero
  const excellent = data.excellent || 0;
  const good = data.good || 0;
  const fair = data.fair || 0;
  const at_risk = data.at_risk || 0;
  const blocked = data.blocked || 0;

  const bars = [
    { label: 'Excellent (90-100)', count: excellent, color: 'var(--color-success-light)' },
    { label: 'Good (75-89)', count: good, color: 'var(--color-info)' },
    { label: 'Fair (50-74)', count: fair, color: 'var(--color-warning)' },
    { label: 'At Risk (25-49)', count: at_risk, color: '#FFC107' },
    { label: 'Blocked (0-24)', count: blocked, color: 'var(--color-danger-light)' }
  ];

  return (
    <div>
      <h4 className="mb-6" style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px', fontWeight: 'var(--font-weight-bold)' }}>Compliance Distribution</h4>
      <div className="flex flex-col gap-4">
        {bars.map((bar, idx) => {
          // Ensure numeric calculations are safe
          const barWidth = Math.min(100, Math.max(0, (bar.count / total) * 100));
          return (
            <div key={idx} className="flex flex-col gap-2">
              <div className="flex justify-between items-center">
                <span className="text-sm font-semibold" style={{ color: 'var(--color-text-primary)', letterSpacing: '0.2px' }}>{bar.label}</span>
                <span className="text-xs" style={{ color: 'var(--color-text-secondary)', letterSpacing: '0.2px' }}>{bar.count}</span>
              </div>
              <div style={{
                height: '8px',
                background: 'rgba(255, 255, 255, 0.1)',
                borderRadius: 'var(--radius-full)',
                overflow: 'hidden'
              }}>
                <div
                  style={{
                    width: `${barWidth}%`,
                    height: '100%',
                    backgroundColor: bar.color,
                    transition: 'width var(--transition-base)',
                    boxShadow: `0 0 10px ${bar.color}`
                  }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

// Governance Simulation Panel Component
export function GovernanceSimulationPanel() {
  const [riskScore, setRiskScore] = useState(50);
  const [fairnessScore, setFairnessScore] = useState(80);
  const [useOverride, setUseOverride] = useState(false);
  const [simulationResult, setSimulationResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runSimulation = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await dashboardAPI.simulateGovernanceCheck({
        risk_score: riskScore,
        fairness_score: fairnessScore,
        override: useOverride
      });

      if (!response || !response.data) {
        throw new Error('Invalid response from simulation endpoint');
      }

      setSimulationResult(response.data);
    } catch (err: any) {
      console.error('Simulation error:', err);
      const errorMsg = err?.response?.data?.detail || err?.message || 'Simulation failed';
      setError('Simulation failed: ' + errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const getGradeColor = (grade: string) => {
    switch (grade) {
      case 'A': return 'var(--color-success-light)';
      case 'B': return 'var(--color-info)';
      case 'C': return 'var(--color-warning)';
      case 'D': return '#FFC107';
      case 'F': return 'var(--color-danger-light)';
      default: return 'var(--color-text-muted)';
    }
  };

  return (
    <div className="flex flex-col gap-6">
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-semibold mb-2" style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px' }}>Risk Score: {riskScore}%</label>
          <input
            type="range"
            min="0"
            max="100"
            value={riskScore}
            onChange={(e) => setRiskScore(Number(e.target.value))}
            className="w-full"
            style={{
              height: '6px',
              background: 'rgba(255, 255, 255, 0.1)',
              borderRadius: 'var(--radius-full)',
              outline: 'none',
              WebkitAppearance: 'none'
            }}
          />
        </div>

        <div>
          <label className="block text-sm font-semibold mb-2" style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px' }}>Fairness Score: {fairnessScore}%</label>
          <input
            type="range"
            min="0"
            max="100"
            value={fairnessScore}
            onChange={(e) => setFairnessScore(Number(e.target.value))}
            className="w-full"
            style={{
              height: '6px',
              background: 'rgba(255, 255, 255, 0.1)',
              borderRadius: 'var(--radius-full)',
              outline: 'none',
              WebkitAppearance: 'none'
            }}
          />
        </div>
      </div>

      <div className="flex items-center gap-3">
        <input
          type="checkbox"
          id="override-check"
          checked={useOverride}
          onChange={(e) => setUseOverride(e.target.checked)}
          style={{ cursor: 'pointer', width: '20px', height: '20px' }}
        />
        <label htmlFor="override-check" style={{ cursor: 'pointer', color: 'var(--color-text-primary)', fontWeight: 'var(--font-weight-semibold)', letterSpacing: '0.3px' }}>Request Override</label>
      </div>

      <button onClick={runSimulation} disabled={loading} className="btn-primary">
        {loading ? '⏳ Simulating...' : '▶️ Run Simulation'}
      </button>

      {error && (
        <div className="glass-card p-4 border-2" style={{ borderColor: 'var(--color-danger)' }}>
          <p style={{ color: 'var(--color-danger-light)', letterSpacing: '0.2px' }}>{error}</p>
        </div>
      )}

      {simulationResult && (
        <div className="glass-card p-6 flex flex-col gap-4">
          <div className="flex justify-between items-center">
            <h4 style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px', fontWeight: 'var(--font-weight-bold)' }}>Simulation Result</h4>
            <div className={`badge ${simulationResult.would_pass ? 'badge-success' : 'badge-danger'}`}>
              {simulationResult.would_pass ? '✓ PASS' : '✗ FAIL'}
            </div>
          </div>

          <div style={{
            padding: 'var(--spacing-4)',
            background: 'rgba(255, 255, 255, 0.05)',
            borderRadius: 'var(--radius-lg)',
            border: `2px solid ${getGradeColor(simulationResult.compliance_grade)}`
          }}>
            <span style={{ fontSize: 'var(--font-size-2xl)', fontWeight: 'bold', color: getGradeColor(simulationResult.compliance_grade), letterSpacing: '0.5px' }}>
              Grade: {simulationResult.compliance_grade}
            </span>
          </div>

          <div>
            <p className="text-sm" style={{ color: 'var(--color-text-primary)', letterSpacing: '0.2px' }}><strong>Reason:</strong> {simulationResult.reason}</p>
          </div>

          <div>
            <h5 className="mb-3" style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px', fontWeight: 'var(--font-weight-bold)' }}>Details:</h5>
            <div className="table-container">
              <table className="table">
                <tbody>
                  {Object.entries(simulationResult.details || {}).map(([key, value]: [string, any]) => (
                    <tr key={key}>
                      <td className="font-semibold text-sm" style={{ color: 'var(--color-text-primary)', letterSpacing: '0.2px' }}>{key.replace(/_/g, ' ')}</td>
                      <td className="text-right" style={{ color: 'var(--color-text-secondary)', letterSpacing: '0.2px' }}>
                        {typeof value === 'boolean' ? (value ? '✓ Yes' : '✗ No') : String(value)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
