/**
 * Live Risk Gauge Component
 * 
 * Animated risk score gauge that updates in real-time.
 * Features:
 * - Circular gauge visualization
 * - Color transitions (green → yellow → red)
 * - Risk component breakdown
 * - Smooth animations
 */

import React, { useState, useEffect } from 'react';
import { useModelWebSocket } from '../hooks/useWebSocket';

interface RiskData {
  riskScore: number;
  driftComponent: number;
  fairnessComponent: number;
  timestamp: string;
}

interface LiveRiskGaugeProps {
  modelId: number;
  size?: number;
}

export default function LiveRiskGauge({ modelId, size = 200 }: LiveRiskGaugeProps) {
  const [riskData, setRiskData] = useState<RiskData | null>(null);
  const [animating, setAnimating] = useState(false);

  // Connect to WebSocket
  const { connected, messages } = useModelWebSocket(modelId);

  useEffect(() => {
    if (messages.length === 0) return;

    const latestMessage = messages[messages.length - 1];

    // Filter for risk_updated events
    if (latestMessage.type === 'risk_updated' || latestMessage.event_type === 'risk_updated') {
      const newRiskData: RiskData = {
        riskScore: latestMessage.data?.risk_score || 0,
        driftComponent: latestMessage.data?.drift_component || 0,
        fairnessComponent: latestMessage.data?.fairness_component || 0,
        timestamp: latestMessage.timestamp || new Date().toISOString(),
      };

      setAnimating(true);
      setRiskData(newRiskData);

      setTimeout(() => setAnimating(false), 500);
    }
  }, [messages]);

  const getRiskLevel = (score: number): { label: string; color: string; bgColor: string } => {
    if (score < 30) return { label: 'Low', color: 'text-green-600', bgColor: 'bg-green-100' };
    if (score < 60) return { label: 'Medium', color: 'text-yellow-600', bgColor: 'bg-yellow-100' };
    if (score < 80) return { label: 'High', color: 'text-orange-600', bgColor: 'bg-orange-100' };
    return { label: 'Critical', color: 'text-red-600', bgColor: 'bg-red-100' };
  };

  const getGaugeColor = (score: number): string => {
    if (score < 30) return '#10b981'; // green
    if (score < 60) return '#f59e0b'; // yellow
    if (score < 80) return '#f97316'; // orange
    return '#ef4444'; // red
  };

  const circumference = 2 * Math.PI * 70; // radius = 70
  const progress = riskData ? (riskData.riskScore / 100) * circumference : 0;

  const riskLevel = riskData ? getRiskLevel(riskData.riskScore) : null;

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-2">
          <span className="text-xl">🎯</span>
          <h3 className="text-lg font-semibold text-gray-900">Model Risk Index (MRI)</h3>
          {connected ? (
            <span className="px-2 py-1 text-xs font-medium bg-green-100 text-green-800 rounded-full">
              Live
            </span>
          ) : (
            <span className="px-2 py-1 text-xs font-medium bg-gray-100 text-gray-600 rounded-full">
              Offline
            </span>
          )}
        </div>
      </div>

      {riskData ? (
        <>
          {/* Gauge */}
          <div className="flex justify-center mb-6">
            <div className="relative" style={{ width: size, height: size }}>
              <svg width={size} height={size} className="transform -rotate-90">
                {/* Background circle */}
                <circle
                  cx={size / 2}
                  cy={size / 2}
                  r="70"
                  stroke="#e5e7eb"
                  strokeWidth="12"
                  fill="none"
                />
                {/* Progress circle */}
                <circle
                  cx={size / 2}
                  cy={size / 2}
                  r="70"
                  stroke={getGaugeColor(riskData.riskScore)}
                  strokeWidth="12"
                  fill="none"
                  strokeDasharray={circumference}
                  strokeDashoffset={circumference - progress}
                  strokeLinecap="round"
                  className={`transition-all duration-500 ${animating ? 'opacity-80' : ''}`}
                />
              </svg>
              {/* Center text */}
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <div className={`text-4xl font-bold ${riskLevel?.color} transition-colors duration-500`}>
                  {Math.round(riskData.riskScore)}
                </div>
                <div className="text-sm text-gray-500 mt-1">Risk Score</div>
                {riskLevel && (
                  <div className={`mt-2 px-3 py-1 rounded-full text-xs font-medium ${riskLevel.bgColor} ${riskLevel.color}`}>
                    {riskLevel.label} Risk
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Component Breakdown */}
          <div className="space-y-3 mb-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Drift Component</span>
              <div className="flex items-center gap-2">
                <div className="w-32 h-2 bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-blue-500 transition-all duration-500"
                    style={{ width: `${riskData.driftComponent}%` }}
                  />
                </div>
                <span className="text-sm font-semibold text-gray-900 w-12 text-right">
                  {Math.round(riskData.driftComponent)}%
                </span>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Fairness Component</span>
              <div className="flex items-center gap-2">
                <div className="w-32 h-2 bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-purple-500 transition-all duration-500"
                    style={{ width: `${riskData.fairnessComponent}%` }}
                  />
                </div>
                <span className="text-sm font-semibold text-gray-900 w-12 text-right">
                  {Math.round(riskData.fairnessComponent)}%
                </span>
              </div>
            </div>
          </div>

          {/* Footer */}
          <div className="pt-4 border-t border-gray-200">
            <div className="flex items-center justify-between text-xs text-gray-500">
              <span>Last Updated</span>
              <span>{new Date(riskData.timestamp).toLocaleTimeString()}</span>
            </div>
          </div>
        </>
      ) : (
        <div className="h-64 flex items-center justify-center text-gray-500">
          <div className="text-center">
            <div className="text-4xl mb-2">⏳</div>
            <p>No risk data yet...</p>
            {!connected && <p className="text-sm mt-1">Waiting for WebSocket connection</p>}
          </div>
        </div>
      )}

      {/* Info Box */}
      <div className="mt-4 p-3 bg-blue-50 rounded-lg text-xs text-gray-600">
        <div className="font-semibold mb-1 text-blue-900">About MRI:</div>
        <p>
          The Model Risk Index combines drift and fairness metrics to provide a comprehensive 
          risk assessment. Lower scores indicate better model health.
        </p>
      </div>
    </div>
  );
}
