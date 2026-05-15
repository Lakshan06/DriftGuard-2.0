import { useState, useEffect } from 'react';
import { governanceAPI, modelAPI } from '../services/api';
import { tracedEvaluateGovernance } from '../services/traceIntegration';
import { LoadingSpinner, ErrorMessage } from '../components/Common';
import { StatusBadge } from '../components/StatusBadge';

interface Policy {
  id: number;
  name: string;
  max_allowed_mri: number;
  max_allowed_disparity: number;
  approval_required_above_mri: number;
  active: boolean;
  created_at: string;
}

interface Model {
  id: string;
  name?: string;
  model_name?: string;
  status: string;
  current_risk_score: number;
}

interface EvaluationResult {
  model_id: string;
  status: 'approved' | 'pending' | 'rejected';
  violations: string[];
  recommendations: string[];
}

export function GovernancePage() {
  const [policies, setPolicies] = useState<Policy[]>([]);
  const [models, setModels] = useState<Model[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedModelId, setSelectedModelId] = useState('');
  const [evaluationResult, setEvaluationResult] = useState<EvaluationResult | null>(null);
  const [evaluating, setEvaluating] = useState(false);
  const [explanation, setExplanation] = useState<any>(null);
  const [actionLoading, setActionLoading] = useState(false);
  const [actionSuccess, setActionSuccess] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const results = await Promise.allSettled([
        governanceAPI.getPolicies(),
        modelAPI.getModels(),
      ]);
      
      const policiesRes = results[0].status === 'fulfilled' ? results[0].value : null;
      const modelsRes = results[1].status === 'fulfilled' ? results[1].value : null;
      
      setPolicies(policiesRes?.data || []);
      const modelsList = modelsRes?.data?.items || modelsRes?.data?.models || modelsRes?.data || [];
      setModels(Array.isArray(modelsList) ? modelsList : []);
      setError('');
    } catch (err: any) {
      setError(err.message || 'Failed to load governance data');
    } finally {
      setLoading(false);
    }
  };

  const handleEvaluateGovernance = async () => {
    if (!selectedModelId) {
      setError('Please select a model');
      return;
    }

    try {
      setEvaluating(true);
      setActionSuccess('');
      // Use traced governance evaluation so RunAnywhere performance traces are recorded
      const response = await tracedEvaluateGovernance(selectedModelId);
      setEvaluationResult(response.data);
      
      // Fetch AI transparency explanation
      try {
        const explResponse = await governanceAPI.getGovernanceExplanation(selectedModelId);
        if (explResponse?.data) {
          setExplanation(explResponse.data);
        }
      } catch (e) {
        console.warn('Could not load AI explanation', e);
        setExplanation(null);
      }
      
      setError('');
    } catch (err: any) {
      setError(err.message || 'Evaluation failed');
    } finally {
      setEvaluating(false);
    }
  };

  const handleAction = async (action: 'deploy' | 'override') => {
    if (!selectedModelId) return;
    try {
      setActionLoading(true);
      setError('');
      setActionSuccess('');
      
      const payload = action === 'override' ? { override: true, justification: 'Admin override' } : { override: false };
      await governanceAPI.deployModel(selectedModelId, payload);
      
      setActionSuccess(`Model successfully ${action === 'deploy' ? 'deployed' : 'deployed with override'}`);
      // Refresh models
      fetchData();
    } catch (err: any) {
      setError(err.message || err.response?.data?.detail || `Failed to ${action} model`);
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="page">
      <div className="page-header">
        <h1>⚖️ Governance Management</h1>
        <p>Evaluate models against governance policies</p>
      </div>

      {error && <ErrorMessage message={error} />}

       <div className="governance-section">
         <h2>📋 Active Policies</h2>
         {policies.length > 0 ? (
           <div className="policies-list">
             {policies.map((policy) => (
               <div key={policy.id} className="policy-card">
                 <div className="policy-header">
                   <h3>{policy.name}</h3>
                   <StatusBadge status={policy.active ? 'active' : 'inactive'}>
                     {policy.active ? 'Active' : 'Inactive'}
                   </StatusBadge>
                 </div>
                 <div className="policy-rules">
                   <strong>Policy Thresholds:</strong>
                   <ul>
                     <li>Max MRI (Hard Block): {policy.max_allowed_mri}</li>
                     <li>Max Disparity (At-Risk): {(policy.max_allowed_disparity * 100).toFixed(1)}%</li>
                     <li>Approval Required Above MRI: {policy.approval_required_above_mri}</li>
                   </ul>
                 </div>
               </div>
             ))}
           </div>
         ) : (
           <p>No policies configured</p>
         )}
       </div>

      <div className="governance-section">
        <h2>🔍 Evaluate Model</h2>
        <div className="evaluation-form">
          <div className="form-group">
            <label htmlFor="model-select">Select Model</label>
            <select
              id="model-select"
              value={selectedModelId}
              onChange={(e) => setSelectedModelId(e.target.value)}
            >
              <option value="">-- Choose a model --</option>
              {models.map((model) => (
                <option key={model.id} value={model.id}>
                  {model.name || model.model_name || 'Unknown'} (v{model.status || 'N/A'})
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={handleEvaluateGovernance}
            disabled={!selectedModelId || evaluating}
            className="btn btn-primary"
          >
            {evaluating ? 'Evaluating...' : 'Evaluate Governance'}
          </button>
        </div>

        {evaluationResult && (
          <div className="evaluation-result">
            <h3>Evaluation Result</h3>
            <div className="result-status">
              <span className="label">Status:</span>
              <StatusBadge status={evaluationResult.status}>
                {evaluationResult.status}
              </StatusBadge>
            </div>

            {evaluationResult.violations && evaluationResult.violations.length > 0 && (
              <div className="violations">
                <h4>Violations</h4>
                <ul>
                  {evaluationResult.violations.map((violation, idx) => (
                    <li key={idx}>❌ {violation || 'Unknown violation'}</li>
                  ))}
                </ul>
              </div>
            )}

            {evaluationResult.recommendations && evaluationResult.recommendations.length > 0 && (
              <div className="recommendations">
                <h4>Recommendations</h4>
                <ul>
                  {evaluationResult.recommendations.map((rec, idx) => (
                    <li key={idx}>💡 {rec || 'No details available'}</li>
                  ))}
                </ul>
              </div>
            )}

            {evaluationResult.status === 'approved' && (
              <div className="success-message">
                ✓ Model is ready for deployment
              </div>
            )}
            {evaluationResult.status === 'rejected' && (
              <div className="error-message">
                ✗ Model does not meet governance requirements
              </div>
            )}
            {evaluationResult.status === 'pending' && (
              <div className="warning-message">
                ⚠ Model is at risk and requires manual review
              </div>
            )}

            {/* AI Transparency Panel */}
            {explanation && (
              <div className="transparency-panel" style={{ marginTop: '20px', padding: '15px', backgroundColor: '#f8f9fa', borderLeft: '4px solid #0d6efd', borderRadius: '4px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '10px' }}>
                  <h4 style={{ margin: 0 }}>🤖 AI Transparency & Explainability</h4>
                  {explanation.is_real_ai && <span className="badge badge-success">AI Generated</span>}
                </div>
                <p><strong>Explanation:</strong> {explanation.explanation}</p>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginTop: '10px' }}>
                  <div><strong>Risk Level:</strong> {explanation.risk_level}</div>
                  <div><strong>Drift Status:</strong> {explanation.drift_status}</div>
                  <div><strong>Fairness Status:</strong> {explanation.fairness_status}</div>
                </div>
                {explanation.recommendations && explanation.recommendations.length > 0 && (
                  <div style={{ marginTop: '10px' }}>
                    <strong>Suggested Actions:</strong>
                    <ul style={{ marginTop: '5px', marginBottom: 0 }}>
                      {explanation.recommendations.map((r: string, i: number) => <li key={i}>{r}</li>)}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {/* Governance Actions */}
            <div className="governance-actions" style={{ marginTop: '20px', display: 'flex', gap: '10px' }}>
              {evaluationResult.status === 'approved' && (
                <button 
                  onClick={() => handleAction('deploy')} 
                  disabled={actionLoading}
                  className="btn btn-success"
                  style={{ backgroundColor: '#198754', color: 'white' }}
                >
                  {actionLoading ? 'Deploying...' : '🚀 Deploy Model'}
                </button>
              )}
              
              {(evaluationResult.status === 'pending' || evaluationResult.status === 'rejected') && (
                <button 
                  onClick={() => handleAction('override')} 
                  disabled={actionLoading}
                  className="btn btn-warning"
                  style={{ backgroundColor: '#ffc107', color: 'black' }}
                >
                  {actionLoading ? 'Processing...' : '⚠️ Force Deploy (Override)'}
                </button>
              )}
            </div>
            
            {actionSuccess && (
              <div className="success-message" style={{ marginTop: '15px' }}>
                {actionSuccess}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}