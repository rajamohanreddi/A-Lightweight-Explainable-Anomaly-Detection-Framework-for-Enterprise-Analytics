import React from 'react';
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  BarChart,
  Bar
} from 'recharts';
import { useTheme } from '../context/ThemeContext';

const SEVERITY_COLORS = {
  LOW: '#10b981',
  MEDIUM: '#f59e0b',
  HIGH: '#f97316',
  CRITICAL: '#ef4444'
};

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div style={{
        background: 'var(--bg-secondary)',
        border: '1px solid var(--border-subtle)',
        padding: '10px 14px',
        borderRadius: '8px',
        fontSize: '0.8rem',
        boxShadow: 'var(--shadow-card)',
        color: 'var(--text-primary)'
      }}>
        {label && <div style={{ color: 'var(--text-secondary)', marginBottom: '4px' }}>Time: {label}</div>}
        {payload.map((item, index) => (
          <div key={index} style={{ color: item.color || 'var(--text-primary)', fontWeight: 600, display: 'flex', gap: '8px' }}>
            <span>{item.name}:</span>
            <span>{item.value}</span>
          </div>
        ))}
      </div>
    );
  }
  return null;
};

export default function AnalyticsCharts({ stats, isLoading }) {
  const { theme } = useTheme();
  const isLight = theme === 'light';
  const axisColor = isLight ? '#64748b' : '#9ca3af';

  const severityData = stats?.severity_distribution || [];
  const timelineData = stats?.timeline || [];
  const topRules = stats?.top_triggered_rules || [];
  const totalAnomalies = stats?.total_anomalies || 0;

  return (
    <div style={{
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
      gap: '18px',
      marginBottom: '24px'
    }}>
      {/* 1. Real-Time Telemetry Timeline */}
      <div className="glass-card" style={{ padding: '20px', gridColumn: 'span 2', minWidth: '320px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
          <div>
            <h3 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-primary)' }}>
              Real-Time Alert Stream & Priority Scores
            </h3>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              Recent stream sequence showing Anomaly Score vs Composite Priority Score
            </p>
          </div>
          <div style={{ display: 'flex', gap: '14px', fontSize: '0.75rem' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#818cf8' }}>
              <span style={{ width: '10px', height: '10px', backgroundColor: '#6366f1', borderRadius: '2px' }}></span>
              Anomaly Score
            </span>
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#38bdf8' }}>
              <span style={{ width: '10px', height: '10px', backgroundColor: '#06b6d4', borderRadius: '2px' }}></span>
              Priority Score
            </span>
          </div>
        </div>

        <div style={{ width: '100%', height: 210 }}>
          {timelineData.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={timelineData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorAnomaly" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6366f1" stopOpacity={0.22} />
                    <stop offset="95%" stopColor="#6366f1" stopOpacity={0.0} />
                  </linearGradient>
                  <linearGradient id="colorPriority" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.15} />
                    <stop offset="95%" stopColor="#06b6d4" stopOpacity={0.0} />
                  </linearGradient>
                </defs>
                <XAxis dataKey="time" stroke={axisColor} fontSize={11} tickLine={false} />
                <YAxis domain={[0, 100]} stroke={axisColor} fontSize={11} tickLine={false} />
                <Tooltip content={<CustomTooltip />} />
                <Area type="monotone" dataKey="anomaly_score" name="Anomaly Score" stroke="#6366f1" strokeWidth={2} fillOpacity={1} fill="url(#colorAnomaly)" />
                <Area type="monotone" dataKey="priority_score" name="Priority Score" stroke="#06b6d4" strokeWidth={2} strokeDasharray="3 3" fillOpacity={1} fill="url(#colorPriority)" />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
              No telemetry stream points available. Click "Seed Demo Data" above.
            </div>
          )}
        </div>
      </div>

      {/* 2. Severity Tier Distribution */}
      <div className="glass-card" style={{ padding: '20px', minWidth: '280px' }}>
        <h3 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '4px' }}>
          Severity Distribution
        </h3>
        <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '10px' }}>
          Categorized by deterministic score thresholds
        </p>

        <div style={{ width: '100%', height: 210, position: 'relative' }}>
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={severityData}
                dataKey="count"
                nameKey="name"
                cx="50%"
                cy="50%"
                innerRadius={55}
                outerRadius={80}
                paddingAngle={4}
              >
                {severityData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={SEVERITY_COLORS[entry.name] || '#6b7280'} stroke="transparent" />
                ))}
              </Pie>
              <Tooltip content={<CustomTooltip />} />
            </PieChart>
          </ResponsiveContainer>
          {/* Centered Total Label */}
          <div style={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            textAlign: 'center',
            pointerEvents: 'none'
          }}>
            <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--text-primary)' }}>
              {totalAnomalies}
            </div>
            <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>
              Anomalies
            </div>
          </div>
        </div>
      </div>

      {/* 3. Top Triggered Domain Rules */}
      <div className="glass-card" style={{ padding: '20px', gridColumn: 'span 3', minWidth: '320px' }}>
        <h3 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '4px' }}>
          Top Triggered Domain Rules (Deterministic Justification Frequencies)
        </h3>
        <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '14px' }}>
          Empirical counts of specific statistical and business threshold violations
        </p>

        <div style={{ width: '100%', height: 160 }}>
          {topRules.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={topRules} layout="vertical" margin={{ top: 5, right: 20, left: 160, bottom: 5 }}>
                <XAxis type="number" stroke={axisColor} fontSize={11} tickLine={false} />
                <YAxis dataKey="name" type="category" stroke={axisColor} fontSize={11} tickLine={false} width={150} />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="count" name="Violations" fill="#6366f1" radius={[0, 4, 4, 0]}>
                  {topRules.map((entry, index) => (
                    <Cell key={`bar-${index}`} fill={index === 0 ? '#ef4444' : index === 1 ? '#f97316' : '#6366f1'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
              No rules triggered yet.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
