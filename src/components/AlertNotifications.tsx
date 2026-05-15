/**
 * Alert Notifications Component
 * 
 * Displays real-time alert notifications.
 * Features:
 * - Toast-style notifications for new alerts
 * - Severity-based styling (info, warning, critical)
 * - Dismissible alerts
 * - Alert history list
 */

import React, { useState, useEffect } from 'react';
import { useSystemWebSocket } from '../hooks/useWebSocket';

interface Alert {
  alertId: number;
  modelId: number;
  severity: 'info' | 'warning' | 'critical';
  message: string;
  timestamp: string;
  dismissed: boolean;
}

interface AlertNotificationsProps {
  maxAlerts?: number;
  showToast?: boolean;
}

export default function AlertNotifications({ maxAlerts = 10, showToast = true }: AlertNotificationsProps) {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [toastAlert, setToastAlert] = useState<Alert | null>(null);

  // Connect to alerts WebSocket
  const { connected, alerts: wsAlerts } = useSystemWebSocket();

  useEffect(() => {
    if (wsAlerts.length === 0) return;

    const latestMessage = wsAlerts[0]; // Most recent alert

    // Filter for alert_triggered events
    if (latestMessage.type === 'alert_triggered' || latestMessage.event_type === 'alert_triggered') {
      const newAlert: Alert = {
        alertId: latestMessage.data?.alert_id || Date.now(),
        modelId: latestMessage.model_id || 0,
        severity: latestMessage.data?.severity || 'warning',
        message: latestMessage.data?.message || 'Alert triggered',
        timestamp: latestMessage.timestamp || new Date().toISOString(),
        dismissed: false,
      };

      setAlerts((prev) => {
        const updated = [newAlert, ...prev];
        return updated.slice(0, maxAlerts);
      });

      // Show toast notification
      if (showToast) {
        setToastAlert(newAlert);
        setTimeout(() => setToastAlert(null), 5000);
      }
    }
  }, [wsAlerts, maxAlerts, showToast]);

  const dismissAlert = (alertId: number) => {
    setAlerts((prev) =>
      prev.map((alert) => (alert.alertId === alertId ? { ...alert, dismissed: true } : alert))
    );
  };

  const getSeverityStyle = (severity: 'info' | 'warning' | 'critical') => {
    switch (severity) {
      case 'info':
        return { bg: 'bg-blue-100', text: 'text-blue-800', border: 'border-blue-300', icon: 'ℹ️' };
      case 'warning':
        return { bg: 'bg-yellow-100', text: 'text-yellow-800', border: 'border-yellow-300', icon: '⚠️' };
      case 'critical':
        return { bg: 'bg-red-100', text: 'text-red-800', border: 'border-red-300', icon: '🚨' };
    }
  };

  const activeAlerts = alerts.filter((alert) => !alert.dismissed);

  return (
    <>
      {/* Toast Notification */}
      {toastAlert && showToast && (
        <div className="fixed top-4 right-4 z-50 animate-slide-in-right">
          <div
            className={`p-4 rounded-lg shadow-lg border-2 ${
              getSeverityStyle(toastAlert.severity).bg
            } ${getSeverityStyle(toastAlert.severity).border} max-w-md`}
          >
            <div className="flex items-start gap-3">
              <span className="text-2xl">{getSeverityStyle(toastAlert.severity).icon}</span>
              <div className="flex-1">
                <div className={`font-semibold ${getSeverityStyle(toastAlert.severity).text} mb-1`}>
                  {toastAlert.severity.toUpperCase()} Alert
                </div>
                <div className="text-sm text-gray-700">{toastAlert.message}</div>
              </div>
              <button
                onClick={() => setToastAlert(null)}
                className="text-gray-500 hover:text-gray-700 text-lg"
              >
                ✕
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Alert Panel */}
      <div className="bg-white rounded-lg shadow-md p-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <span className="text-xl">🔔</span>
            <h3 className="text-lg font-semibold text-gray-900">Alert Notifications</h3>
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
          {activeAlerts.length > 0 && (
            <div className="px-2 py-1 bg-red-100 text-red-800 text-xs font-semibold rounded-full">
              {activeAlerts.length} Active
            </div>
          )}
        </div>

        {/* Alerts List */}
        <div className="space-y-2 max-h-96 overflow-y-auto">
          {activeAlerts.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <div className="text-4xl mb-2">✅</div>
              <p>No active alerts</p>
              {!connected && <p className="text-sm mt-1">Waiting for WebSocket connection</p>}
            </div>
          ) : (
            activeAlerts.map((alert) => {
              const style = getSeverityStyle(alert.severity);
              return (
                <div
                  key={alert.alertId}
                  className={`p-3 rounded-lg border ${style.bg} ${style.border} transition-all`}
                >
                  <div className="flex items-start gap-3">
                    <span className="text-xl">{style.icon}</span>
                    <div className="flex-1">
                      <div className={`flex items-center gap-2 mb-1`}>
                        <span className={`px-2 py-0.5 text-xs font-semibold uppercase rounded ${style.text}`}>
                          {alert.severity}
                        </span>
                        <span className="text-xs text-gray-500">
                          {new Date(alert.timestamp).toLocaleTimeString()}
                        </span>
                      </div>
                      <div className="text-sm text-gray-700">{alert.message}</div>
                    </div>
                    <button
                      onClick={() => dismissAlert(alert.alertId)}
                      className="text-gray-500 hover:text-gray-700"
                      title="Dismiss"
                    >
                      ✕
                    </button>
                  </div>
                </div>
              );
            })
          )}
        </div>

        {/* Footer Stats */}
        {alerts.length > 0 && (
          <div className="mt-4 pt-4 border-t border-gray-200 flex items-center justify-between text-xs text-gray-500">
            <span>Total alerts: {alerts.length}</span>
            <div className="flex gap-3">
              <span className="flex items-center gap-1">
                <div className="w-2 h-2 rounded-full bg-blue-500"></div>
                Info: {alerts.filter((a) => a.severity === 'info').length}
              </span>
              <span className="flex items-center gap-1">
                <div className="w-2 h-2 rounded-full bg-yellow-500"></div>
                Warning: {alerts.filter((a) => a.severity === 'warning').length}
              </span>
              <span className="flex items-center gap-1">
                <div className="w-2 h-2 rounded-full bg-red-500"></div>
                Critical: {alerts.filter((a) => a.severity === 'critical').length}
              </span>
            </div>
          </div>
        )}
      </div>
    </>
  );
}
