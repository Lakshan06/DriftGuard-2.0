/**
 * Live Drift Chart Component
 * 
 * Real-time visualization of drift metrics (PSI and KS statistics).
 * Features:
 * - Auto-updating chart with WebSocket data
 * - PSI and KS statistics display
 * - Threshold indicators
 * - Historical trend view (last N points)
 */

import React, { useState, useEffect } from 'react';
import { useModelWebSocket } from '../hooks/useWebSocket';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from 'recharts';

interface DriftDataPoint {
  timestamp: string;
  timeLabel: string;
  psi: number;
  ks: number;
  feature: string;
}

interface LiveDriftChartProps {
  modelId: number;
  maxDataPoints?: number;
  psiThreshold?: number;
  ksThreshold?: number;
}

export default function LiveDriftChart({
  modelId,
  maxDataPoints = 20,
  psiThreshold = 0.25,
  ksThreshold = 0.2,
}: LiveDriftChartProps) {
  const [driftData, setDriftData] = useState<DriftDataPoint[]>([]);
  const [latestDrift, setLatestDrift] = useState<{
    psi: number;
    ks: number;
    feature: string;
    driftFlag: boolean;
  } | null>(null);

  // Connect to WebSocket
  const { connected, messages } = useModelWebSocket(modelId);

  useEffect(() => {
    if (messages.length === 0) return;

    const latestMessage = messages[messages.length - 1];

    // Filter for drift_calculated events
    if (latestMessage.type === 'drift_calculated' || latestMessage.event_type === 'drift_calculated') {
      const psi = latestMessage.data?.psi_value || 0;
      const ks = latestMessage.data?.ks_statistic || 0;
      const feature = latestMessage.data?.feature_name || 'unknown';
      const driftFlag = latestMessage.data?.drift_flag || false;
      const timestamp = latestMessage.timestamp || new Date().toISOString();

      // Update latest drift values
      setLatestDrift({
        psi,
        ks,
        feature,
        driftFlag,
      });

      // Add to chart data
      const timeLabel = new Date(timestamp).toLocaleTimeString();
      const newDataPoint: DriftDataPoint = {
        timestamp,
        timeLabel,
        psi,
        ks,
        feature,
      };

      setDriftData((prev) => {
        const updated = [...prev, newDataPoint];
        return updated.slice(-maxDataPoints);
      });
    }
  }, [messages, maxDataPoints]);

  const formatValue = (value: number) => value.toFixed(4);

  const getPSIStatus = (psi: number) => {
    if (psi < 0.1) return { label: 'No Drift', color: 'text-green-600', bgColor: 'bg-green-100' };
    if (psi < psiThreshold) return { label: 'Low Drift', color: 'text-yellow-600', bgColor: 'bg-yellow-100' };
    return { label: 'High Drift', color: 'text-red-600', bgColor: 'bg-red-100' };
  };

  const getKSStatus = (ks: number) => {
    if (ks < 0.1) return { label: 'No Drift', color: 'text-green-600', bgColor: 'bg-green-100' };
    if (ks < ksThreshold) return { label: 'Low Drift', color: 'text-yellow-600', bgColor: 'bg-yellow-100' };
    return { label: 'High Drift', color: 'text-red-600', bgColor: 'bg-red-100' };
  };

  const psiStatus = latestDrift ? getPSIStatus(latestDrift.psi) : null;
  const ksStatus = latestDrift ? getKSStatus(latestDrift.ks) : null;

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <span className="text-xl">📈</span>
          <h3 className="text-lg font-semibold text-gray-900">Live Drift Monitoring</h3>
          {connected ? (
            <span className="px-2 py-1 text-xs font-medium bg-green-100 text-green-800 rounded-full">
              Connected
            </span>
          ) : (
            <span className="px-2 py-1 text-xs font-medium bg-gray-100 text-gray-600 rounded-full">
              Disconnected
            </span>
          )}
        </div>
      </div>

      {/* Current Metrics */}
      {latestDrift && (
        <div className="grid grid-cols-3 gap-4 mb-6">
          <div className="bg-gray-50 rounded-lg p-4">
            <div className="text-sm text-gray-600 mb-1">Feature</div>
            <div className="text-lg font-semibold text-gray-900">{latestDrift.feature}</div>
          </div>
          
          <div className="bg-gray-50 rounded-lg p-4">
            <div className="text-sm text-gray-600 mb-1">PSI (Population Stability Index)</div>
            <div className="flex items-center gap-2">
              <div className="text-2xl font-bold text-gray-900">{formatValue(latestDrift.psi)}</div>
              {psiStatus && (
                <span className={`px-2 py-1 text-xs font-medium rounded ${psiStatus.bgColor} ${psiStatus.color}`}>
                  {psiStatus.label}
                </span>
              )}
            </div>
            <div className="text-xs text-gray-500 mt-1">Threshold: {psiThreshold}</div>
          </div>

          <div className="bg-gray-50 rounded-lg p-4">
            <div className="text-sm text-gray-600 mb-1">KS Statistic</div>
            <div className="flex items-center gap-2">
              <div className="text-2xl font-bold text-gray-900">{formatValue(latestDrift.ks)}</div>
              {ksStatus && (
                <span className={`px-2 py-1 text-xs font-medium rounded ${ksStatus.bgColor} ${ksStatus.color}`}>
                  {ksStatus.label}
                </span>
              )}
            </div>
            <div className="text-xs text-gray-500 mt-1">Threshold: {ksThreshold}</div>
          </div>
        </div>
      )}

      {/* Chart */}
      <div className="mb-4">
        {driftData.length === 0 ? (
          <div className="h-80 flex items-center justify-center text-gray-500 border border-gray-200 rounded-lg bg-gray-50">
            <div className="text-center">
              <div className="text-4xl mb-2">📉</div>
              <p>No drift data yet...</p>
              {!connected && <p className="text-sm mt-1">Waiting for WebSocket connection</p>}
            </div>
          </div>
        ) : (
          <ResponsiveContainer width="100%" height={320}>
            <LineChart data={driftData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis
                dataKey="timeLabel"
                stroke="#6b7280"
                tick={{ fontSize: 12 }}
                tickLine={false}
              />
              <YAxis
                stroke="#6b7280"
                tick={{ fontSize: 12 }}
                tickLine={false}
                domain={[0, 'auto']}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: 'rgba(255, 255, 255, 0.95)',
                  border: '1px solid #e5e7eb',
                  borderRadius: '8px',
                  boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
                }}
                labelStyle={{ color: '#374151', fontWeight: 600 }}
              />
              <Legend
                wrapperStyle={{ paddingTop: '10px' }}
                iconType="line"
              />
              
              {/* Threshold lines */}
              <ReferenceLine
                y={psiThreshold}
                stroke="#f59e0b"
                strokeDasharray="5 5"
                label={{ value: `PSI Threshold (${psiThreshold})`, position: 'right', fill: '#f59e0b', fontSize: 11 }}
              />
              <ReferenceLine
                y={ksThreshold}
                stroke="#ef4444"
                strokeDasharray="5 5"
                label={{ value: `KS Threshold (${ksThreshold})`, position: 'right', fill: '#ef4444', fontSize: 11 }}
              />
              
              {/* Data lines */}
              <Line
                type="monotone"
                dataKey="psi"
                stroke="#3b82f6"
                strokeWidth={2}
                dot={{ fill: '#3b82f6', r: 4 }}
                activeDot={{ r: 6 }}
                name="PSI"
              />
              <Line
                type="monotone"
                dataKey="ks"
                stroke="#8b5cf6"
                strokeWidth={2}
                dot={{ fill: '#8b5cf6', r: 4 }}
                activeDot={{ r: 6 }}
                name="KS Statistic"
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>

      {/* Footer Info */}
      <div className="flex items-center justify-between text-xs text-gray-500 pt-4 border-t border-gray-200">
        <span>
          Data points: {driftData.length} (max: {maxDataPoints})
        </span>
        {latestDrift && latestDrift.driftFlag && (
          <div className="flex items-center gap-2 px-3 py-1 bg-red-50 text-red-700 rounded-full font-medium">
            <span>⚠️</span>
            <span>Drift Detected</span>
          </div>
        )}
      </div>

      {/* Legend */}
      <div className="mt-4 p-3 bg-gray-50 rounded-lg text-xs text-gray-600">
        <div className="font-semibold mb-1">About Drift Metrics:</div>
        <div className="space-y-1">
          <div><strong>PSI:</strong> Measures distribution shift. 0-0.1 = no drift, 0.1-0.25 = low drift, &gt;0.25 = high drift</div>
          <div><strong>KS Statistic:</strong> Max distance between distributions. 0-0.1 = similar, 0.1-0.2 = moderate, &gt;0.2 = significant</div>
        </div>
      </div>
    </div>
  );
}
