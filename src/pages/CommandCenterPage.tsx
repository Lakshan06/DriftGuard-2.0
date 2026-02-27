import React, { useEffect, useState } from 'react';
import { dashboardAPI } from '../services/dashboardAPI';
import {
  ExecutiveSummaryCard,
  RiskOverviewChart,
  DeploymentTrendChart,
  ComplianceDistributionWidget,
  GovernanceSimulationPanel
} from '../components/CommandCenter';
import '../styles/command-center.css';

export function CommandCenterPage() {
  const [summary, setSummary] = useState<any>(null);
  const [riskTrends, setRiskTrends] = useState<any>(null);
  const [deploymentTrends, setDeploymentTrends] = useState<any>(null);
  const [complianceDistribution, setComplianceDistribution] = useState<any>(null);
  const [executiveSummary, setExecutiveSummary] = useState<any>(null);
  
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [timeRange, setTimeRange] = useState(30);

  useEffect(() => {
    loadDashboard();
  }, [timeRange]);

  const loadDashboard = async () => {
    try {
      setLoading(true);
      setError(null);

      // Load all dashboard data in parallel with better error isolation
      const results = await Promise.allSettled([
        dashboardAPI.getSummary(),
        dashboardAPI.getRiskTrends(timeRange),
        dashboardAPI.getDeploymentTrends(timeRange),
        dashboardAPI.getComplianceDistribution(),
        dashboardAPI.getExecutiveSummary()
      ]);

      // Process each result with error handling
      const summaryRes = results[0].status === 'fulfilled' ? results[0].value : null;
      const riskTrendsRes = results[1].status === 'fulfilled' ? results[1].value : null;
      const deploymentTrendsRes = results[2].status === 'fulfilled' ? results[2].value : null;
      const complianceRes = results[3].status === 'fulfilled' ? results[3].value : null;
      const executiveRes = results[4].status === 'fulfilled' ? results[4].value : null;

      // Set data with safe defaults for missing responses
      setSummary(summaryRes?.data || { error: 'Failed to load' });
      setRiskTrends(riskTrendsRes?.data || { trends: [] });
      setDeploymentTrends(deploymentTrendsRes?.data || { deployments: [] });
      setComplianceDistribution(complianceRes?.data || { total_models: 0 });
      setExecutiveSummary(executiveRes?.data || { narrative: 'System status unavailable' });

      setLoading(false);
    } catch (err: any) {
      setError('Failed to load dashboard data: ' + (err.message || 'Unknown error'));
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="command-center-loading">
        <div className="spinner" />
        <p>Loading Executive Command Center...</p>
      </div>
    );
  }

  return (
    <div className="animate-fade-in">
      <div className="mb-8">
        <h1 style={{ color: 'var(--color-text-primary)', letterSpacing: '0.5px' }}>Executive Command Center</h1>
        <p className="text-secondary mt-2" style={{ letterSpacing: '0.3px' }}>Real-time system overview and governance status</p>
      </div>

      {error && (
        <div className="glass-card p-6 mb-8 border-2" style={{ borderColor: 'var(--color-danger)' }}>
          <div className="flex items-center justify-between gap-4">
            <div>
              <h4 style={{ color: 'var(--color-danger-light)', letterSpacing: '0.3px' }}>⚠️ Error</h4>
              <p className="text-secondary" style={{ letterSpacing: '0.2px' }}>{error}</p>
            </div>
            <button onClick={() => setError(null)} className="btn-ghost">✕</button>
          </div>
        </div>
      )}

      {/* Time Range Selector */}
      <div className="glass-card p-4 mb-8 flex items-center justify-between">
        <span className="text-secondary" style={{ fontWeight: 'var(--font-weight-semibold)', letterSpacing: '0.3px' }}>Time Range:</span>
        <select 
          value={timeRange} 
          onChange={(e) => setTimeRange(Number(e.target.value))}
          className="glass-card btn-secondary"
          style={{
            padding: 'var(--spacing-2) var(--spacing-4)',
            fontSize: 'var(--font-size-sm)',
            cursor: 'pointer',
            background: 'rgba(30, 45, 90, 0.7)',
            color: 'var(--color-text-primary)',
            border: '1px solid var(--color-border)',
            borderRadius: 'var(--radius-lg)',
            fontWeight: 'var(--font-weight-semibold)'
          }}
        >
          <option value={7}>Last 7 Days</option>
          <option value={30}>Last 30 Days</option>
          <option value={90}>Last 90 Days</option>
        </select>
        <button onClick={loadDashboard} className="btn-primary btn-sm">↻ Refresh</button>
      </div>

      {/* Executive Narrative */}
      {executiveSummary && !executiveSummary.error && (
        <div className="glass-card card mb-8 animate-slide-up">
          <div className="card-header">
            <h3 style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px' }}>Executive Narrative</h3>
            {executiveSummary.sdk_available && (
              <div className="badge badge-success">AI-Powered Analysis</div>
            )}
          </div>
          <p style={{ color: 'var(--color-text-primary)', fontSize: 'var(--font-size-lg)', lineHeight: 'var(--line-height-relaxed)' }}>
            {executiveSummary.narrative || 'System operating normally'}
          </p>
        </div>
      )}

      {/* Summary Cards Grid */}
      <div className="mb-8">
        <h3 className="mb-6" style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px' }}>System Overview</h3>
        <div className="animate-slide-up">
          <ExecutiveSummaryCard data={summary} />
        </div>
      </div>

      {/* Charts Grid */}
      <div className="mb-8">
        <h3 className="mb-6" style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px' }}>Trends & Distribution</h3>
        <div className="grid grid-cols-2">
          <div className="glass-card card animate-slide-up">
            <RiskOverviewChart data={riskTrends} />
          </div>
          <div className="glass-card card animate-slide-up">
            <DeploymentTrendChart data={deploymentTrends} />
          </div>
          <div className="glass-card card animate-slide-up col-span-2">
            <ComplianceDistributionWidget data={complianceDistribution} />
          </div>
        </div>
      </div>

      {/* Governance Simulation */}
      <div className="mb-8">
        <h3 className="mb-6" style={{ color: 'var(--color-text-primary)', letterSpacing: '0.3px' }}>Governance Simulation Mode</h3>
        <div className="glass-card card animate-slide-up">
          <GovernanceSimulationPanel />
        </div>
      </div>

      {/* Footer */}
      <footer className="text-center mt-16" style={{ paddingBottom: 'var(--spacing-8)', fontSize: 'var(--font-size-sm)', color: 'var(--color-text-secondary)', letterSpacing: '0.3px' }}>
        <p>Phase 7: Executive Command Center • Read-only • Safe Sandbox</p>
      </footer>
    </div>
  );
}
