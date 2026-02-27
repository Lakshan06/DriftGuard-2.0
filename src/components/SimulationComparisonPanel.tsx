/**
 * Simulation Comparison Panel
 * 
 * Compare execution duration between simulated models
 */

import { useState, useEffect } from 'react';
import { getTracesByPhase } from '../services/runanywhere';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import '../styles/simulation-comparison.css';

export function SimulationComparisonPanel() {
  const [data, setData] = useState<any[]>([]);

  useEffect(() => {
    const simTraces = getTracesByPhase('simulation');
    const chartData = simTraces
      .filter((t) => t.modelId)
      .map((trace, idx) => ({
        model: trace.modelId?.substring(0, 8) || `Model ${idx + 1}`,
        duration: trace.totalDuration || 0,
      }))
      .sort((a, b) => b.duration - a.duration)
      .slice(0, 5); // Top 5

    setData(chartData);
  }, []);

  if (data.length === 0) return null;

  return (
    <div className="simulation-comparison-panel">
      <h4>Simulation Duration Comparison</h4>
      <div className="comparison-chart">
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
            <XAxis dataKey="model" stroke="rgba(255,255,255,0.6)" />
            <YAxis stroke="rgba(255,255,255,0.6)" />
            <Tooltip
              contentStyle={{ backgroundColor: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(255,255,255,0.1)' }}
              formatter={(value) => `${value}ms`}
            />
            <Bar dataKey="duration" fill="#3b82f6" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
