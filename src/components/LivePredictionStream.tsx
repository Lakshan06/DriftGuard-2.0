/**
 * Live Prediction Stream Component
 * 
 * Displays real-time prediction logs as they arrive via WebSocket.
 * Features:
 * - Scrolling feed of predictions
 * - Color-coded by risk level
 * - Model filtering
 * - Auto-scroll with pause option
 */

import React, { useState, useEffect, useRef } from 'react';
import { useModelWebSocket } from '../hooks/useWebSocket';

interface Prediction {
  prediction_id: number;
  model_id: number;
  model_name?: string;
  input_features: Record<string, any>;
  prediction: number;
  timestamp: string;
  risk_level?: 'low' | 'medium' | 'high';
}

interface LivePredictionStreamProps {
  modelId?: number;
  maxPredictions?: number;
  showFilters?: boolean;
}

export default function LivePredictionStream({
  modelId,
  maxPredictions = 50,
  showFilters = true,
}: LivePredictionStreamProps) {
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [paused, setPaused] = useState(false);
  const [filterRisk, setFilterRisk] = useState<string>('all');
  const scrollRef = useRef<HTMLDivElement>(null);
  const autoScrollRef = useRef(true);

  // Connect to WebSocket
  const { connected, messages } = useModelWebSocket(modelId || null);

  useEffect(() => {
    if (messages.length === 0 || paused) return;

    const latestMessage = messages[messages.length - 1];

    // Filter for prediction_logged events
    if (latestMessage.type === 'prediction_logged' || latestMessage.event_type === 'prediction_logged') {
      const newPrediction: Prediction = {
        prediction_id: latestMessage.data?.prediction_id || latestMessage.prediction_id || Date.now(),
        model_id: latestMessage.model_id || modelId || 0,
        model_name: latestMessage.data?.model_name || 'Unknown Model',
        input_features: latestMessage.data?.input_features || {},
        prediction: latestMessage.data?.prediction || 0,
        timestamp: latestMessage.timestamp || new Date().toISOString(),
        risk_level: getRiskLevel(latestMessage.data?.prediction || 0),
      };

      setPredictions((prev) => {
        const updated = [newPrediction, ...prev];
        return updated.slice(0, maxPredictions);
      });

      // Auto-scroll to top if enabled
      if (autoScrollRef.current && scrollRef.current) {
        scrollRef.current.scrollTop = 0;
      }
    }
  }, [messages, paused, modelId, maxPredictions]);

  const getRiskLevel = (prediction: number): 'low' | 'medium' | 'high' => {
    if (prediction < 0.3) return 'low';
    if (prediction < 0.7) return 'medium';
    return 'high';
  };

  const getRiskColor = (level: 'low' | 'medium' | 'high') => {
    switch (level) {
      case 'low':
        return 'bg-green-100 text-green-800 border-green-300';
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-300';
      case 'high':
        return 'bg-red-100 text-red-800 border-red-300';
    }
  };

  const filteredPredictions = predictions.filter((pred) => {
    if (filterRisk === 'all') return true;
    return pred.risk_level === filterRisk;
  });

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString();
  };

  const formatFeatures = (features: Record<string, any>) => {
    const entries = Object.entries(features);
    if (entries.length === 0) return 'No features';
    if (entries.length <= 3) {
      return entries.map(([key, value]) => `${key}: ${value}`).join(', ');
    }
    return `${entries.length} features`;
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <span className="text-xl">📊</span>
          <h3 className="text-lg font-semibold text-gray-900">Live Prediction Stream</h3>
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

        <div className="flex items-center gap-2">
          {/* Pause/Play */}
          <button
            onClick={() => {
              setPaused(!paused);
              autoScrollRef.current = !paused;
            }}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
            title={paused ? 'Resume' : 'Pause'}
          >
            {paused ? (
              <span>▶️</span>
            ) : (
              <span>⏸️</span>
            )}
          </button>

          {/* Risk Filter */}
          {showFilters && (
            <div className="flex items-center gap-2">
              <span>🔍</span>
              <select
                value={filterRisk}
                onChange={(e) => setFilterRisk(e.target.value)}
                className="text-sm border border-gray-300 rounded-lg px-2 py-1 focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="all">All Risks</option>
                <option value="low">Low Risk</option>
                <option value="medium">Medium Risk</option>
                <option value="high">High Risk</option>
              </select>
            </div>
          )}
        </div>
      </div>

      {/* Predictions Counter */}
      <div className="flex items-center gap-4 mb-4 text-sm text-gray-600">
        <span>Total: {predictions.length}</span>
        {filterRisk !== 'all' && <span>Filtered: {filteredPredictions.length}</span>}
        {paused && <span className="text-orange-600 font-medium">Stream Paused</span>}
      </div>

      {/* Predictions Feed */}
      <div
        ref={scrollRef}
        className="space-y-2 max-h-96 overflow-y-auto"
        style={{ scrollBehavior: 'smooth' }}
      >
        {filteredPredictions.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <div className="text-4xl mb-2">📊</div>
            <p>No predictions yet...</p>
            {!connected && <p className="text-sm mt-1">Waiting for WebSocket connection</p>}
          </div>
        ) : (
          filteredPredictions.map((pred, index) => (
            <div
              key={`${pred.prediction_id}-${index}`}
              className={`p-3 rounded-lg border ${getRiskColor(pred.risk_level || 'low')} transition-all`}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="font-semibold text-sm">
                      Prediction: {pred.prediction.toFixed(4)}
                    </span>
                    <span className={`px-2 py-0.5 text-xs font-medium rounded ${
                      pred.risk_level === 'high'
                        ? 'bg-red-200 text-red-900'
                        : pred.risk_level === 'medium'
                        ? 'bg-yellow-200 text-yellow-900'
                        : 'bg-green-200 text-green-900'
                    }`}>
                      {pred.risk_level?.toUpperCase()}
                    </span>
                  </div>
                  <div className="text-xs text-gray-600">
                    {formatFeatures(pred.input_features)}
                  </div>
                </div>
                <div className="flex flex-col items-end gap-1">
                  <div className="flex items-center gap-1 text-xs text-gray-500">
                    <span>🕒</span>
                    {formatTimestamp(pred.timestamp)}
                  </div>
                  {pred.model_name && (
                    <div className="text-xs text-gray-500">{pred.model_name}</div>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Footer Stats */}
      {predictions.length > 0 && (
        <div className="mt-4 pt-4 border-t border-gray-200 flex items-center justify-between text-xs text-gray-500">
          <span>Showing latest {Math.min(predictions.length, maxPredictions)} predictions</span>
          <div className="flex gap-4">
            <span className="flex items-center gap-1">
              <div className="w-2 h-2 rounded-full bg-green-500"></div>
              Low: {predictions.filter((p) => p.risk_level === 'low').length}
            </span>
            <span className="flex items-center gap-1">
              <div className="w-2 h-2 rounded-full bg-yellow-500"></div>
              Medium: {predictions.filter((p) => p.risk_level === 'medium').length}
            </span>
            <span className="flex items-center gap-1">
              <div className="w-2 h-2 rounded-full bg-red-500"></div>
              High: {predictions.filter((p) => p.risk_level === 'high').length}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
