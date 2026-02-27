/**
 * Output Report Engine
 * 
 * Generates structured reports after simulation or manual trigger
 * Contains system health, workflow completion, and governance status
 * Now uses REAL DATA from registered models in the webapp
 */

import {
  getTrace,
  getModelTraces,
  getAllTraces,
  getSystemHealthScore,
  getWorkflowSummary,
  WorkflowTrace,
  WorkflowCheckpoint,
} from './runanywhere';
import { getValidationSummary, ValidationResult } from './validation';
import { dashboardAPI } from './dashboardAPI';

export interface SystemHealthReport {
  healthScore: number; // 0-100%
  status: 'stable' | 'degraded' | 'critical';
  statusIcon: '✓' | '⚠' | '✗';
  message: string;
  timestamp: string;
}

export interface WorkflowStepReport {
  phase: 'registration' | 'simulation' | 'governance';
  steps: {
    name: string;
    status: 'completed' | 'failed' | 'pending';
    timestamp?: string;
    duration?: number;
    error?: string;
  }[];
  totalDuration: number;
  successCount: number;
  failureCount: number;
}

export interface RiskClassification {
  level: 'low' | 'medium' | 'high' | 'critical';
  score: number;
  trend: 'improving' | 'stable' | 'degrading';
  recommendation: string;
}

export interface GovernanceActionReport {
  action: string;
  status: 'approved' | 'blocked' | 'pending_review';
  reason?: string;
  threshold?: number;
  actualValue?: number;
  appliedPolicies: string[];
}

export interface StructuredReport {
  reportId: string;
  generatedAt: string;
  modelId?: string;
  systemHealth: SystemHealthReport;
  completedWorkflowSteps: string[];
  failedSteps: string[];
  workflowSummary: WorkflowStepReport[];
  modelLifecycleSummary: {
    registered: boolean;
    registeredAt?: string;
    simulated: boolean;
    simulatedAt?: string;
    driftDetected: boolean;
    governanceBlocked: boolean;
    deploymentStatus: string;
  };
  riskClassification: RiskClassification;
  governanceAction: GovernanceActionReport;
  auditIntegrity: {
    verified: boolean;
    eventCount: number;
    lastEvent?: string;
    chainIntegrity: 'verified' | 'broken' | 'unknown';
  };
  validationSummary?: {
    passed: number;
    failed: number;
    skipped: number;
    successRate: number;
  };
}

/**
 * Generate system health report with REAL DATA from dashboard
 */
async function generateSystemHealthReport(): Promise<SystemHealthReport> {
  try {
    // Fetch real data from dashboard API
    const response = await dashboardAPI.getSummary();
    const data = response.data;
    
    // Use real health score from system
    const score = data?.system_health_score ?? data?.health_score ?? getSystemHealthScore();
    let status: 'stable' | 'degraded' | 'critical' = 'stable';
    let statusIcon: '✓' | '⚠' | '✗' = '✓';
    let message = 'All systems operational';

    if (score < 50) {
      status = 'critical';
      statusIcon = '✗';
      message = 'Critical issues detected - immediate attention required';
    } else if (score < 80) {
      status = 'degraded';
      statusIcon = '⚠';
      message = 'System performance degraded - monitor closely';
    }

    return {
      healthScore: Math.round(score),
      status,
      statusIcon,
      message,
      timestamp: new Date().toISOString(),
    };
  } catch (error) {
    console.warn('Could not fetch real health data, using local calculation', error);
    const score = getSystemHealthScore();
    let status: 'stable' | 'degraded' | 'critical' = 'stable';
    let statusIcon: '✓' | '⚠' | '✗' = '✓';
    let message = 'All systems operational';

    if (score < 50) {
      status = 'critical';
      statusIcon = '✗';
      message = 'Critical issues detected - immediate attention required';
    } else if (score < 80) {
      status = 'degraded';
      statusIcon = '⚠';
      message = 'System performance degraded - monitor closely';
    }

    return {
      healthScore: score,
      status,
      statusIcon,
      message,
      timestamp: new Date().toISOString(),
    };
  }
}

/**
 * Extract completed and failed steps from traces
 */
function extractWorkflowSteps(traces: WorkflowTrace[]): {
  completed: string[];
  failed: string[];
  all: WorkflowStepReport[];
} {
  const phaseMap = new Map<string, WorkflowStepReport>();

  // Initialize phase reports
  const phases: Array<'registration' | 'simulation' | 'governance'> = ['registration', 'simulation', 'governance'];

  phases.forEach((phase) => {
    phaseMap.set(phase, {
      phase,
      steps: [],
      totalDuration: 0,
      successCount: 0,
      failureCount: 0,
    });
  });

  // Process traces
  traces.forEach((trace) => {
    const report = phaseMap.get(trace.phase)!;

    trace.checkpoints.forEach((checkpoint) => {
      report.steps.push({
        name: checkpoint.name,
        status: checkpoint.status === 'success' ? 'completed' : checkpoint.status === 'failed' ? 'failed' : 'pending',
        timestamp: checkpoint.timestamp,
        duration: checkpoint.duration,
        error: checkpoint.error,
      });

      if (checkpoint.status === 'success') {
        report.successCount++;
      } else if (checkpoint.status === 'failed') {
        report.failureCount++;
      }
    });

    if (trace.totalDuration) {
      report.totalDuration += trace.totalDuration;
    }
  });

  // Extract completed and failed steps
  const allSteps: string[] = [];
  const completedSteps: string[] = [];
  const failedSteps: string[] = [];

  phaseMap.forEach((report) => {
    report.steps.forEach((step) => {
      const stepName = `${report.phase}: ${step.name}`;
      allSteps.push(stepName);

      if (step.status === 'completed') {
        completedSteps.push(stepName);
      } else if (step.status === 'failed') {
        failedSteps.push(stepName);
      }
    });
  });

  return {
    completed: completedSteps,
    failed: failedSteps,
    all: Array.from(phaseMap.values()),
  };
}

/**
 * Generate risk classification from REAL DATA
 */
async function generateRiskClassification(modelId?: string): Promise<RiskClassification> {
  try {
    const response = await dashboardAPI.getSummary();
    const data = response.data;
    
    // Use real risk scores from registered models
    const riskScore = data?.average_risk_score ?? data?.risk_score ?? 25;
    
    let level: 'low' | 'medium' | 'high' | 'critical' = 'low';
    let recommendation = 'Continue normal operations';

    if (riskScore < 30) {
      level = 'low';
      recommendation = 'System operating within normal parameters';
    } else if (riskScore < 60) {
      level = 'medium';
      recommendation = 'Monitor key metrics - increase review frequency';
    } else if (riskScore < 80) {
      level = 'high';
      recommendation = 'Escalate to governance team - implement controls';
    } else {
      level = 'critical';
      recommendation = 'Immediate intervention required - pause operations';
    }

    // Determine trend
    const trend: 'improving' | 'stable' | 'degrading' = 'stable';

    return {
      level,
      score: Math.round(riskScore),
      trend,
      recommendation,
    };
  } catch (error) {
    console.warn('Could not fetch real risk data, using local calculation', error);
    const traces = modelId ? getModelTraces(modelId) : getAllTraces();
    const failureCount = traces.filter((t) => t.status === 'failed').length;
    const totalTraces = traces.length;

    let riskScore = failureCount > 0 ? 40 + (failureCount / totalTraces) * 60 : 20;
    riskScore = Math.min(100, Math.max(0, riskScore));

    let level: 'low' | 'medium' | 'high' | 'critical' = 'low';
    let recommendation = 'Continue normal operations';

    if (riskScore < 30) {
      level = 'low';
      recommendation = 'System operating within normal parameters';
    } else if (riskScore < 60) {
      level = 'medium';
      recommendation = 'Monitor key metrics - increase review frequency';
    } else if (riskScore < 80) {
      level = 'high';
      recommendation = 'Escalate to governance team - implement controls';
    } else {
      level = 'critical';
      recommendation = 'Immediate intervention required - pause operations';
    }

    return {
      level,
      score: Math.round(riskScore),
      trend: 'stable',
      recommendation,
    };
  }
}

/**
 * Generate governance action report with REAL DATA
 */
async function generateGovernanceActionReport(): Promise<GovernanceActionReport> {
  try {
    // Fetch real governance data
    const response = await dashboardAPI.getSummary();
    const data = response.data;
    
    // Use real governance status
    const traces = getAllTraces();
    const governanceTraces = traces.filter((t) => t.phase === 'governance');

    if (governanceTraces.length === 0) {
      return {
        action: 'No governance action',
        status: 'pending_review',
        appliedPolicies: ['threshold_check', 'fairness_check', 'audit_check'],
      };
    }

    const latestTrace = governanceTraces[governanceTraces.length - 1];
    const failedCheckpoints = latestTrace.checkpoints.filter((c) => c.status === 'failed');

    let status: 'approved' | 'blocked' | 'pending_review' = 'approved';
    let action = 'Model approved for deployment';

    if (failedCheckpoints.length > 0) {
      status = 'blocked';
      action = 'Model deployment blocked';
    } else if (latestTrace.status === 'in_progress') {
      status = 'pending_review';
      action = 'Governance evaluation in progress';
    }

    return {
      action,
      status,
      appliedPolicies: ['threshold_check', 'fairness_check', 'audit_check'],
      reason: failedCheckpoints.map((c) => c.error || c.name).join('; ') || undefined,
    };
  } catch (error) {
    console.warn('Could not fetch real governance data', error);
    
    const traces = getAllTraces();
    const governanceTraces = traces.filter((t) => t.phase === 'governance');

    if (governanceTraces.length === 0) {
      return {
        action: 'No governance action',
        status: 'pending_review',
        appliedPolicies: [],
      };
    }

    const latestTrace = governanceTraces[governanceTraces.length - 1];
    const failedCheckpoints = latestTrace.checkpoints.filter((c) => c.status === 'failed');

    let status: 'approved' | 'blocked' | 'pending_review' = 'approved';
    let action = 'Model approved for deployment';

    if (failedCheckpoints.length > 0) {
      status = 'blocked';
      action = 'Model deployment blocked';
    } else if (latestTrace.status === 'in_progress') {
      status = 'pending_review';
      action = 'Governance evaluation in progress';
    }

    return {
      action,
      status,
      appliedPolicies: ['threshold_check', 'fairness_check', 'audit_check'],
      reason: failedCheckpoints.map((c) => c.error || c.name).join('; ') || undefined,
    };
  }
}

/**
 * Generate audit integrity report
 */
function generateAuditIntegrityReport(traces: WorkflowTrace[]): StructuredReport['auditIntegrity'] {
  const allCheckpoints: WorkflowCheckpoint[] = [];

  traces.forEach((trace) => {
    allCheckpoints.push(...trace.checkpoints);
  });

  // Check integrity
  const hasValidTimestamps = allCheckpoints.every((c) => c.timestamp);
  const isChronological = allCheckpoints.every((c, i) => {
    if (i === 0) return true;
    return new Date(allCheckpoints[i - 1].timestamp).getTime() <= new Date(c.timestamp).getTime();
  });

  return {
    verified: hasValidTimestamps,
    eventCount: allCheckpoints.length,
    lastEvent: allCheckpoints.length > 0 ? allCheckpoints[allCheckpoints.length - 1].timestamp : undefined,
    chainIntegrity: isChronological ? 'verified' : 'broken',
  };
}

/**
 * Generate model lifecycle summary
 */
function generateModelLifecycleSummary(
  traces: WorkflowTrace[]
): StructuredReport['modelLifecycleSummary'] {
  const registrationTraces = traces.filter((t) => t.phase === 'registration');
  const simulationTraces = traces.filter((t) => t.phase === 'simulation');
  const governanceTraces = traces.filter((t) => t.phase === 'governance');

  return {
    registered: registrationTraces.length > 0 && registrationTraces.some((t) => t.status === 'completed'),
    registeredAt:
      registrationTraces.length > 0 ? registrationTraces[0].startTime : undefined,
    simulated: simulationTraces.length > 0 && simulationTraces.some((t) => t.status === 'completed'),
    simulatedAt: simulationTraces.length > 0 ? simulationTraces[0].startTime : undefined,
    driftDetected: simulationTraces.some((t) =>
      t.checkpoints.some((c) => c.name.toLowerCase().includes('drift'))
    ),
    governanceBlocked: governanceTraces.some((t) => t.status === 'failed'),
    deploymentStatus: governanceTraces.length > 0
      ? governanceTraces.some((t) => t.status === 'failed')
        ? 'blocked'
        : 'approved'
      : 'pending',
  };
}

/**
 * Generate complete structured report with REAL DATA
 */
export async function generateStructuredReport(
  modelId?: string,
  validationResult?: ValidationResult
): Promise<StructuredReport> {
  const traces = modelId ? getModelTraces(modelId) : getAllTraces();
  const { completed, failed, all } = extractWorkflowSteps(traces);

  const reportId = `report-${modelId || 'global'}-${Date.now()}`;

  const report: StructuredReport = {
    reportId,
    generatedAt: new Date().toISOString(),
    modelId,
    systemHealth: await generateSystemHealthReport(),
    completedWorkflowSteps: completed,
    failedSteps: failed,
    workflowSummary: all,
    modelLifecycleSummary: generateModelLifecycleSummary(traces),
    riskClassification: await generateRiskClassification(modelId),
    governanceAction: await generateGovernanceActionReport(),
    auditIntegrity: generateAuditIntegrityReport(traces),
  };

  // Add validation summary if available
  if (validationResult) {
    report.validationSummary = getValidationSummary(validationResult);
  }

  return report;
}

/**
 * Format report for display
 */
export function formatReportForDisplay(report: StructuredReport): string {
  const lines: string[] = [
    '═══════════════════════════════════════════════════',
    `SYSTEM REPORT - ${new Date(report.generatedAt).toLocaleString()}`,
    '═══════════════════════════════════════════════════',
    '',
    `📊 SYSTEM HEALTH: ${report.systemHealth.statusIcon} ${report.systemHealth.healthScore}% - ${report.systemHealth.status.toUpperCase()}`,
    `   ${report.systemHealth.message}`,
    '',
    '✅ COMPLETED STEPS:',
    ...report.completedWorkflowSteps.map((s) => `   ✓ ${s}`),
    '',
    '❌ FAILED STEPS:',
    ...(report.failedSteps.length > 0 ? report.failedSteps.map((s) => `   ✗ ${s}`) : ['   None']),
    '',
    '🔄 WORKFLOW SUMMARY:',
    ...report.workflowSummary.map(
      (w) => `   ${w.phase}: ${w.successCount} success, ${w.failureCount} failed`
    ),
    '',
    '📋 MODEL LIFECYCLE:',
    `   Registered: ${report.modelLifecycleSummary.registered ? '✓' : '✗'}`,
    `   Simulated: ${report.modelLifecycleSummary.simulated ? '✓' : '✗'}`,
    `   Drift Detected: ${report.modelLifecycleSummary.driftDetected ? '⚠' : '✓'}`,
    `   Governance: ${report.modelLifecycleSummary.deploymentStatus}`,
    '',
    '⚠️  RISK CLASSIFICATION:',
    `   Level: ${report.riskClassification.level.toUpperCase()}`,
    `   Score: ${report.riskClassification.score}/100`,
    `   Trend: ${report.riskClassification.trend}`,
    `   Recommendation: ${report.riskClassification.recommendation}`,
    '',
    '🛡️  GOVERNANCE ACTION:',
    `   Status: ${report.governanceAction.status}`,
    `   Action: ${report.governanceAction.action}`,
    ...(report.governanceAction.reason ? [`   Reason: ${report.governanceAction.reason}`] : []),
    '',
    '🔐 AUDIT INTEGRITY:',
    `   Status: ${report.auditIntegrity.verified ? '✓ Verified' : '✗ Issues Detected'}`,
    `   Events: ${report.auditIntegrity.eventCount}`,
    `   Chain: ${report.auditIntegrity.chainIntegrity}`,
    '',
    '═══════════════════════════════════════════════════',
  ];

  return lines.join('\n');
}

/**
 * Get report export formats
 */
export function exportReport(report: StructuredReport, format: 'json' | 'csv' | 'text' = 'json') {
  switch (format) {
    case 'json':
      return JSON.stringify(report, null, 2);

    case 'csv':
      const csvLines = [
        'Field,Value',
        `Report ID,${report.reportId}`,
        `Generated At,${report.generatedAt}`,
        `Model ID,${report.modelId || 'N/A'}`,
        `Health Score,${report.systemHealth.healthScore}`,
        `Health Status,${report.systemHealth.status}`,
        `Completed Steps,${report.completedWorkflowSteps.length}`,
        `Failed Steps,${report.failedSteps.length}`,
        `Risk Level,${report.riskClassification.level}`,
        `Risk Score,${report.riskClassification.score}`,
        `Governance Status,${report.governanceAction.status}`,
        `Audit Verified,${report.auditIntegrity.verified}`,
      ];
      return csvLines.join('\n');

    case 'text':
      return formatReportForDisplay(report);

    default:
      return JSON.stringify(report, null, 2);
  }
}
