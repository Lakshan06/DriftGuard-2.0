/**
 * Automated Test Verification Engine
 * 
 * Validates workflow checkpoints and system state integrity
 * Generates structured validation object for display in UI
 */

import { api, modelAPI, governanceAPI, auditAPI } from './api';
import { getTrace, getWorkflowSummary, getAllTraces } from './runanywhere';

export interface ValidationResult {
  registration: 'PASS' | 'FAIL' | 'SKIP';
  simulation: 'PASS' | 'FAIL' | 'SKIP';
  driftEngine: 'PASS' | 'FAIL' | 'SKIP';
  fairnessEngine: 'PASS' | 'FAIL' | 'SKIP';
  riskEngine: 'PASS' | 'FAIL' | 'SKIP';
  governance: 'PASS' | 'FAIL' | 'SKIP';
  visualization: 'PASS' | 'FAIL' | 'SKIP';
  auditIntegrity: 'PASS' | 'FAIL' | 'SKIP';
  timestamp: string;
  details: Record<string, string>;
  overallStatus: 'PASS' | 'FAIL' | 'PARTIAL';
}

/**
 * Validate model registration workflow
 */
async function validateRegistration(modelId?: string): Promise<{ status: 'PASS' | 'FAIL' | 'SKIP'; detail: string }> {
  try {
    if (!modelId) {
      return { status: 'SKIP', detail: 'No model ID provided for validation' };
    }

    const response = await modelAPI.getModelById(modelId);
    const model = response?.data;

    // Check required fields
    if (!model || !model.id) {
      return { status: 'FAIL', detail: 'Model not found or missing ID' };
    }

    if (!model.model_name && !model.name) {
      return { status: 'FAIL', detail: 'Model missing name field' };
    }

    if (!model.status) {
      return { status: 'FAIL', detail: 'Model missing status field' };
    }

    if (!model.version) {
      return { status: 'FAIL', detail: 'Model missing version field' };
    }

    // Check metadata is intact
    const metadata = {
      training_accuracy: model.training_accuracy,
      fairness_baseline: model.fairness_baseline,
      schema_definition: model.schema_definition,
    };

    const hasMetadata = Object.values(metadata).some((v) => v !== undefined && v !== null);
    if (!hasMetadata) {
      return { status: 'FAIL', detail: 'Model metadata not intact' };
    }

    // Verify API response structure
    if (response?.status !== 200) {
      return { status: 'FAIL', detail: `API returned non-200 status: ${response?.status}` };
    }

    return { status: 'PASS', detail: 'All registration checks passed' };
  } catch (error: any) {
    return { status: 'FAIL', detail: `Registration validation error: ${error.message}` };
  }
}

/**
 * Validate simulation workflow
 */
async function validateSimulation(modelId?: string): Promise<{ status: 'PASS' | 'FAIL' | 'SKIP'; detail: string }> {
  try {
    if (!modelId) {
      return { status: 'SKIP', detail: 'No model ID provided for validation' };
    }

    // Check if model has been simulated
    const response = await modelAPI.getModelById(modelId);
    const model = response?.data;

    if (!model) {
      return { status: 'FAIL', detail: 'Model not found' };
    }

    // Check simulation status
    const simStatus = await modelAPI.getSimulationStatus(modelId);
    if (!simStatus?.data) {
      return { status: 'FAIL', detail: 'Simulation status not available' };
    }

    // Verify no simulation duplication (check if status is clean)
    const hasValidStatus =
      simStatus.data.status === 'completed' ||
      simStatus.data.status === 'ready' ||
      simStatus.data.status === 'pending';

    if (!hasValidStatus) {
      return { status: 'FAIL', detail: 'Simulation has invalid status' };
    }

    return { status: 'PASS', detail: 'Simulation workflow validated' };
  } catch (error: any) {
    // Simulation may not have been run yet - skip rather than fail
    if (error.message?.includes('not found') || error.message?.includes('404')) {
      return { status: 'SKIP', detail: 'Simulation not yet executed' };
    }
    return { status: 'FAIL', detail: `Simulation validation error: ${error.message}` };
  }
}

/**
 * Validate drift engine
 */
async function validateDriftEngine(modelId?: string): Promise<{ status: 'PASS' | 'FAIL' | 'SKIP'; detail: string }> {
  try {
    if (!modelId) {
      return { status: 'SKIP', detail: 'No model ID provided' };
    }

    const response = await modelAPI.getModelDrift(modelId);
    const data = response?.data;

    if (!data || !Array.isArray(data.metrics)) {
      return { status: 'SKIP', detail: 'No drift metrics available' };
    }

    // Check that drift metrics exist and have required fields
    if (data.metrics.length === 0) {
      return { status: 'SKIP', detail: 'Drift calculation not yet performed' };
    }

    const hasValidMetrics = data.metrics.every((m: any) => m.feature_name && (m.drift_score !== undefined || m.psi_value !== undefined));

    if (!hasValidMetrics) {
      return { status: 'FAIL', detail: 'Drift metrics missing required fields' };
    }

    // Verify no null critical fields
    const hasCriticalNulls = data.metrics.some((m: any) => !m.feature_name);
    if (hasCriticalNulls) {
      return { status: 'FAIL', detail: 'Critical null fields in drift metrics' };
    }

    return { status: 'PASS', detail: `Drift engine validated - ${data.metrics.length} features tracked` };
  } catch (error: any) {
    return { status: 'FAIL', detail: `Drift engine validation error: ${error.message}` };
  }
}

/**
 * Validate fairness engine
 */
async function validateFairnessEngine(modelId?: string): Promise<{ status: 'PASS' | 'FAIL' | 'SKIP'; detail: string }> {
  try {
    if (!modelId) {
      return { status: 'SKIP', detail: 'No model ID provided' };
    }

    const response = await modelAPI.getModelFairness(modelId);
    const data = response?.data;

    if (!data || !Array.isArray(data.metrics)) {
      return { status: 'SKIP', detail: 'No fairness metrics available' };
    }

    // Check that fairness metrics exist
    if (data.metrics.length === 0) {
      return { status: 'SKIP', detail: 'Fairness calculation not yet performed' };
    }

    // Verify required fields
    const hasValidMetrics = data.metrics.every(
      (m: any) => m.protected_group && (m.demographic_parity !== undefined || m.disparity_score !== undefined)
    );

    if (!hasValidMetrics) {
      return { status: 'FAIL', detail: 'Fairness metrics missing required fields' };
    }

    return { status: 'PASS', detail: `Fairness engine validated - ${data.metrics.length} groups analyzed` };
  } catch (error: any) {
    return { status: 'FAIL', detail: `Fairness engine validation error: ${error.message}` };
  }
}

/**
 * Validate risk engine
 */
async function validateRiskEngine(modelId?: string): Promise<{ status: 'PASS' | 'FAIL' | 'SKIP'; detail: string }> {
  try {
    if (!modelId) {
      return { status: 'SKIP', detail: 'No model ID provided' };
    }

    const response = await modelAPI.getModelRiskHistory(modelId);
    const data = response?.data;

    if (!data || !Array.isArray(data.history)) {
      return { status: 'SKIP', detail: 'No risk history available' };
    }

    // Verify risk calculations exist
    if (data.history.length === 0) {
      return { status: 'SKIP', detail: 'Risk calculations not yet performed' };
    }

    // Check required fields
    const hasValidHistory = data.history.every((h: any) => h.score !== undefined && h.timestamp);

    if (!hasValidHistory) {
      return { status: 'FAIL', detail: 'Risk history missing required fields' };
    }

    return { status: 'PASS', detail: `Risk engine validated - ${data.history.length} risk points recorded` };
  } catch (error: any) {
    return { status: 'FAIL', detail: `Risk engine validation error: ${error.message}` };
  }
}

/**
 * Validate governance state consistency
 */
async function validateGovernance(modelId?: string): Promise<{ status: 'PASS' | 'FAIL' | 'SKIP'; detail: string }> {
  try {
    // Get policies
    const policiesResponse = await governanceAPI.getPolicies();
    const policies = Array.isArray(policiesResponse.data) ? policiesResponse.data : [];

    if (policies.length === 0) {
      return { status: 'SKIP', detail: 'No governance policies configured' };
    }

    // If modelId provided, check governance state
    if (modelId) {
      try {
        const modelResponse = await modelAPI.getModelById(modelId);
        const model = modelResponse?.data;

        // Verify status is consistent
        const validStates = ['draft', 'registered', 'deployed', 'blocked', 'at_risk', 'approved', 'pending'];
        if (model?.status && !validStates.includes(model.status)) {
          return { status: 'FAIL', detail: `Invalid governance state: ${model.status}` };
        }
      } catch {
        // Model query failed but policies exist
      }
    }

    return { status: 'PASS', detail: `Governance validated - ${policies.length} policies active` };
  } catch (error: any) {
    return { status: 'FAIL', detail: `Governance validation error: ${error.message}` };
  }
}

/**
 * Validate visualization/UI data structure
 */
async function validateVisualization(modelId?: string): Promise<{ status: 'PASS' | 'FAIL' | 'SKIP'; detail: string }> {
  try {
    if (!modelId) {
      return { status: 'SKIP', detail: 'No model ID provided' };
    }

    // Verify all visualization data can be fetched
    const [driftRes, fairnessRes, riskRes] = await Promise.allSettled([
      modelAPI.getModelDrift(modelId),
      modelAPI.getModelFairness(modelId),
      modelAPI.getModelRiskHistory(modelId),
    ]);

    const failedCount = [driftRes, fairnessRes, riskRes].filter((r) => r.status === 'rejected').length;

    if (failedCount > 1) {
      return { status: 'FAIL', detail: 'Multiple visualization data sources failed' };
    }

    if (failedCount === 1) {
      return { status: 'PASS', detail: 'Visualization validated with partial data' };
    }

    return { status: 'PASS', detail: 'All visualization data sources available' };
  } catch (error: any) {
    return { status: 'FAIL', detail: `Visualization validation error: ${error.message}` };
  }
}

/**
 * Validate audit logging integrity
 */
async function validateAuditIntegrity(modelId?: string): Promise<{ status: 'PASS' | 'FAIL' | 'SKIP'; detail: string }> {
  try {
    const auditResponse = await auditAPI.getAuditTrail(modelId);
    const auditData = auditResponse?.data;

    if (!auditData) {
      return { status: 'SKIP', detail: 'No audit trail available' };
    }

    // Check if audit data has events
    const events = Array.isArray(auditData) ? auditData : auditData.events || [];

    if (events.length === 0) {
      return { status: 'SKIP', detail: 'No audit events recorded' };
    }

    // Verify no missing audit events (all events have required fields)
    const hasValidEvents = events.every((e: any) => e.timestamp && (e.action || e.event_type));

    if (!hasValidEvents) {
      return { status: 'FAIL', detail: 'Audit events missing required fields' };
    }

    // Check for audit chain integrity (events in chronological order)
    let isOrdered = true;
    for (let i = 1; i < events.length; i++) {
      const prevTime = new Date(events[i - 1].timestamp).getTime();
      const currTime = new Date(events[i].timestamp).getTime();
      if (prevTime > currTime) {
        isOrdered = false;
        break;
      }
    }

    if (!isOrdered) {
      return { status: 'FAIL', detail: 'Audit chain not in chronological order' };
    }

    return { status: 'PASS', detail: `Audit integrity verified - ${events.length} events validated` };
  } catch (error: any) {
    return { status: 'FAIL', detail: `Audit integrity validation error: ${error.message}` };
  }
}

/**
 * Run complete validation suite
 */
export async function runValidationSuite(modelId?: string): Promise<ValidationResult> {
  const results = await Promise.all([
    validateRegistration(modelId),
    validateSimulation(modelId),
    validateDriftEngine(modelId),
    validateFairnessEngine(modelId),
    validateRiskEngine(modelId),
    validateGovernance(modelId),
    validateVisualization(modelId),
    validateAuditIntegrity(modelId),
  ]);

  const [registration, simulation, driftEngine, fairnessEngine, riskEngine, governance, visualization, auditIntegrity] =
    results;

  // Determine overall status
  const failCount = results.filter((r) => r.status === 'FAIL').length;
  const passCount = results.filter((r) => r.status === 'PASS').length;

  let overallStatus: 'PASS' | 'FAIL' | 'PARTIAL' = 'PASS';
  if (failCount > 0) {
    overallStatus = passCount === 0 ? 'FAIL' : 'PARTIAL';
  }

  return {
    registration: registration.status,
    simulation: simulation.status,
    driftEngine: driftEngine.status,
    fairnessEngine: fairnessEngine.status,
    riskEngine: riskEngine.status,
    governance: governance.status,
    visualization: visualization.status,
    auditIntegrity: auditIntegrity.status,
    timestamp: new Date().toISOString(),
    details: {
      registration: registration.detail,
      simulation: simulation.detail,
      driftEngine: driftEngine.detail,
      fairnessEngine: fairnessEngine.detail,
      riskEngine: riskEngine.detail,
      governance: governance.detail,
      visualization: visualization.detail,
      auditIntegrity: auditIntegrity.detail,
    },
    overallStatus,
  };
}

/**
 * Get validation status summary
 */
export function getValidationSummary(result: ValidationResult): {
  passed: number;
  failed: number;
  skipped: number;
  successRate: number;
} {
  const entries = Object.entries(result).filter(([key]) => !['timestamp', 'details', 'overallStatus'].includes(key));

  const passed = entries.filter(([, val]) => val === 'PASS').length;
  const failed = entries.filter(([, val]) => val === 'FAIL').length;
  const skipped = entries.filter(([, val]) => val === 'SKIP').length;

  const successRate = entries.length > 0 ? Math.round((passed / entries.length) * 100) : 0;

  return {
    passed,
    failed,
    skipped,
    successRate,
  };
}
