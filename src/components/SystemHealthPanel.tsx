/**
 * System Health Panel Component
 * 
 * Displays real-time system health metrics.
 * Features:
 * - Predictions per second
 * - Active WebSocket connections
 * - System health status
 * - CPU/Memory usage
 */

import React, { useState, useEffect } from 'react';
import { useSystemWebSocket } from '../hooks/useWebSocket';

interface SystemHealthData {
  predictionsPerSecond: number;
  activeConnections: number;
  healthStatus: 'healthy' | 'degraded' | 'unhealthy';
  cpuUsage?: number;
  memoryUsage?: number;
  timestamp: string;
}

export default function SystemHealthPanel() {
  const [healthData, setHealthData] = useState<SystemHealthData | null>(null);

  // Connect to system WebSocket
  const { connected, systemHealth } = useSystemWebSocket();

  useEffect(() => {
    if (!systemHealth) return;

    // Parse system_health_update events
    if (systemHealth.type === 'system_health_update' || systemHealth.event_type === 'system_health_update') {
      const newHealthData: SystemHealthData = {
        predictionsPerSecond: systemHealth.data?.predictions_per_second || 0,
        activeConnections: systemHealth.data?.active_connections || 0,
        healthStatus: systemHealth.data?.health_status || 'healthy',
        cpuUsage: systemHealth.data?.cpu_usage,
        memoryUsage: systemHealth.data?.memory_usage,
        timestamp: systemHealth.timestamp || new Date().toISOString(),
      };

      setHealthData(newHealthData);
    }
  }, [systemHealth]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy':
        return { bg: 'bg-green-100', text: 'text-green-800', dot: 'bg-green-500' };
      case 'degraded':
        return { bg: 'bg-yellow-100', text: 'text-yellow-800', dot: 'bg-yellow-500' };
      case 'unhealthy':
        return { bg: 'bg-red-100', text: 'text-red-800', dot: 'bg-red-500' };
      default:
        return { bg: 'bg-gray-100', text: 'text-gray-800', dot: 'bg-gray-500' };
    }
  };

  const statusColor = healthData ? getStatusColor(healthData.healthStatus) : getStatusColor('unknown');

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <span className="text-xl">💚</span>
          <h3 className="text-lg font-semibold text-gray-900">System Health</h3>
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
        {healthData && (
          <div className={`flex items-center gap-2 px-3 py-1 rounded-full ${statusColor.bg} ${statusColor.text}`}>
            <div className={`w-2 h-2 rounded-full ${statusColor.dot} animate-pulse`}></div>
            <span className="text-sm font-medium capitalize">{healthData.healthStatus}</span>
          </div>
        )}
      </div>

      {healthData ? (
        <>
          {/* Metrics Grid */}
          <div className="grid grid-cols-2 gap-4 mb-4">
            {/* Predictions Per Second */}
            <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <span className="text-2xl">⚡</span>
                <span className="text-sm text-gray-600">Predictions/sec</span>
              </div>
              <div className="text-3xl font-bold text-gray-900">
                {healthData.predictionsPerSecond.toFixed(1)}
              </div>
            </div>

            {/* Active Connections */}
            <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <span className="text-2xl">🔌</span>
                <span className="text-sm text-gray-600">Connections</span>
              </div>
              <div className="text-3xl font-bold text-gray-900">
                {healthData.activeConnections}
              </div>
            </div>
          </div>

          {/* CPU & Memory Usage */}
          {(healthData.cpuUsage !== undefined || healthData.memoryUsage !== undefined) && (
            <div className="space-y-3 mb-4">
              {healthData.cpuUsage !== undefined && (
                <div>
                  <div className="flex items-center justify-between text-sm mb-1">
                    <span className="text-gray-600">CPU Usage</span>
                    <span className="font-semibold text-gray-900">{healthData.cpuUsage.toFixed(1)}%</span>
                  </div>
                  <div className="w-full h-2 bg-gray-200 rounded-full overflow-hidden">
                    <div
                      className={`h-full transition-all duration-500 ${
                        healthData.cpuUsage > 80
                          ? 'bg-red-500'
                          : healthData.cpuUsage > 60
                          ? 'bg-yellow-500'
                          : 'bg-green-500'
                      }`}
                      style={{ width: `${Math.min(healthData.cpuUsage, 100)}%` }}
                    />
                  </div>
                </div>
              )}

              {healthData.memoryUsage !== undefined && (
                <div>
                  <div className="flex items-center justify-between text-sm mb-1">
                    <span className="text-gray-600">Memory Usage</span>
                    <span className="font-semibold text-gray-900">{healthData.memoryUsage.toFixed(1)}%</span>
                  </div>
                  <div className="w-full h-2 bg-gray-200 rounded-full overflow-hidden">
                    <div
                      className={`h-full transition-all duration-500 ${
                        healthData.memoryUsage > 80
                          ? 'bg-red-500'
                          : healthData.memoryUsage > 60
                          ? 'bg-yellow-500'
                          : 'bg-green-500'
                      }`}
                      style={{ width: `${Math.min(healthData.memoryUsage, 100)}%` }}
                    />
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Footer */}
          <div className="pt-4 border-t border-gray-200">
            <div className="flex items-center justify-between text-xs text-gray-500">
              <span>Last Updated</span>
              <span>{new Date(healthData.timestamp).toLocaleTimeString()}</span>
            </div>
          </div>
        </>
      ) : (
        <div className="h-48 flex items-center justify-center text-gray-500">
          <div className="text-center">
            <div className="text-4xl mb-2">⏳</div>
            <p>Loading system health...</p>
            {!connected && <p className="text-sm mt-1">Waiting for WebSocket connection</p>}
          </div>
        </div>
      )}
    </div>
  );
}
