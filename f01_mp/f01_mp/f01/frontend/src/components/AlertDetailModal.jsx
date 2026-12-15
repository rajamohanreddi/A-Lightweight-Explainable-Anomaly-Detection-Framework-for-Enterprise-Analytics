import React, { useState } from 'react';
import { 
  X, 
  ShieldAlert, 
  Cpu, 
  DollarSign, 
  Activity, 
  Clock, 
  Layers, 
  CheckCircle, 
  AlertTriangle,
  Info,
  Save,
  BarChart2
} from 'lucide-react';
import { 
  ResponsiveContainer, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Cell 
} from 'recharts';
import { useTheme } from '../context/ThemeContext';


export default function AlertDetailModal({ alert, onClose, onStatusUpdate }) {
  if (!alert) return null;

  const { theme } = useTheme();
  const isLight = theme === 'light';
  const axisColor = isLight ? '#64748b' : '#9ca3af';
  const gridColor = isLight ? 'rgba(0, 0, 0, 0.07)' : 'rgba(255, 255, 255, 0.06)';
  const tooltipBg = isLight ? '#ffffff' : '#121212';
  const tooltipBorder = isLight ? '1px solid rgba(0, 0, 0, 0.12)' : '1px solid rgba(255, 255, 255, 0.15)';
  const tooltipText = isLight ? '#0f172a' : '#ffffff';

  const [status, setStatus] = useState(alert.status || 'NEW');
  const [notes, setNotes] = useState(alert.notes || '');
  const [isSaving, setIsSaving] = useState(false);

  const handleSave = async () => {
    setIsSaving(true);
    try {
      await onStatusUpdate(alert.id, status, notes);
    } finally {
      setIsSaving(false);
    }
  };

  const inputData = alert.input_data || {};
  const rules = alert.triggered_rules || [];

  const getSeverityBadgeClass = (severity) => {
    switch (severity?.toUpperCase()) {
      case 'CRITICAL': return 'badge badge-critical';
      case 'HIGH': return 'badge badge-high';
      case 'MEDIUM': return 'badge badge-medium';
      case 'LOW': default: return 'badge badge-low';
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ padding: '30px' }}>
        
        {/* Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '18px', marginBottom: '22px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
              <span className={getSeverityBadgeClass(alert.severity)}>
                {alert.severity} SEVERITY
              </span>
              <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--text-primary)', fontSize: '0.95rem' }}>
                {alert.id}
              </span>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>•</span>
              <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
                {new Date(alert.timestamp).toLocaleString()}
              </span>
            </div>
            <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-primary)' }}>
              Incident Explainability & Telemetry Inspection
            </h2>
          </div>
          <button 
            onClick={onClose}
            style={{
              background: 'rgba(255, 255, 255, 0.06)',
              border: 'none',
              borderRadius: '8px',
              padding: '6px',
              color: 'var(--text-secondary)',
              cursor: 'pointer'
            }}
          >
            <X size={20} />
          </button>
        </div>

        {/* Top Metric Strip */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))',
          gap: '12px',
          marginBottom: '24px'
        }}>
          <div style={{ background: 'var(--bg-card-glass)', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', padding: '12px 14px' }}>
            <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Anomaly Score</div>
            <div style={{ fontSize: '1.35rem', fontWeight: 800, color: alert.is_anomaly ? '#ef4444' : '#10b981', marginTop: '2px' }}>
              {alert.anomaly_score.toFixed(1)} <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>/ 100</span>
            </div>
            <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>Detector: {alert.detector_used}</div>
          </div>

          <div style={{ background: 'var(--bg-card-glass)', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', padding: '12px 14px' }}>
            <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Priority Score</div>
            <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-primary)', marginTop: '2px' }}>
              {alert.priority_score.toFixed(1)} <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>/ 100</span>
            </div>
            <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>Weighted multi-factor</div>
          </div>

          <div style={{ background: 'var(--bg-card-glass)', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', padding: '12px 14px' }}>
            <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Confidence</div>
            <div style={{ fontSize: '1.35rem', fontWeight: 800, color: '#06b6d4', marginTop: '2px' }}>
              {alert.confidence.toFixed(1)}%
            </div>
            <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>Evidence corroboration</div>
          </div>

          <div style={{ background: 'var(--bg-card-glass)', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', padding: '12px 14px' }}>
            <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Triggered Rules</div>
            <div style={{ fontSize: '1.35rem', fontWeight: 800, color: '#a855f7', marginTop: '2px' }}>
              {rules.length}
            </div>
            <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>Max dev: {alert.max_deviation_multiplier?.toFixed(1)}x</div>
          </div>
        </div>

        {/* 1. Natural Language Rule Justification (PRIMARY VIVA / ACADEMIC SECTION) */}
        <div style={{
          background: isLight ? 'rgba(99, 102, 241, 0.08)' : 'linear-gradient(135deg, rgba(99, 102, 241, 0.12), rgba(6, 182, 212, 0.08))',
          border: '1px solid rgba(99, 102, 241, 0.35)',
          borderRadius: 'var(--radius-lg)',
          padding: '18px 20px',
          marginBottom: '24px',
          boxShadow: isLight ? '0 4px 14px rgba(99, 102, 241, 0.08)' : '0 0 20px rgba(99, 102, 241, 0.1)'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
            <Info size={18} color="#818cf8" />
            <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-primary)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
              Deterministic Rule-Based Justification
            </h4>
          </div>
          <p style={{ fontSize: '0.92rem', color: 'var(--text-primary)', lineHeight: 1.6, fontWeight: 500 }}>
            "{alert.human_readable_justification}"
          </p>
        </div>

        {/* 2. Structured Triggered Rules Breakdown */}
        {rules.length > 0 && (
          <div style={{ marginBottom: '24px' }}>
            <h4 style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.04em', marginBottom: '12px' }}>
              Triggered Domain Rules & Exact Multipliers
            </h4>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {rules.map((rule, idx) => (
                <div key={idx} style={{
                  background: 'var(--bg-card-glass)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: 'var(--radius-md)',
                  padding: '12px 16px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  flexWrap: 'wrap',
                  gap: '10px'
                }}>
                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem', fontWeight: 700, color: '#ef4444' }}>
                        {rule.rule_id}
                      </span>
                      <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>•</span>
                      <span style={{ fontSize: '0.82rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                        {rule.rule_name}
                      </span>
                    </div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', marginTop: '3px' }}>
                      Observed: <strong style={{ color: 'var(--text-primary)' }}>{rule.actual_value}</strong> vs Baseline Threshold: <strong style={{ color: 'var(--text-secondary)' }}>{rule.threshold_value}</strong>
                    </div>
                  </div>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span style={{
                      background: 'rgba(239, 68, 68, 0.12)',
                      border: '1px solid rgba(239, 68, 68, 0.3)',
                      color: '#ef4444',
                      fontWeight: 800,
                      fontSize: '0.82rem',
                      padding: '3px 10px',
                      borderRadius: '6px'
                    }}>
                      {rule.deviation_multiplier.toFixed(2)}x Baseline
                    </span>
                  </div>
                </div>
              ))}
            </div>

            {/* Rule Multiplier Horizontal Bar Chart */}
            <div style={{
              background: 'var(--bg-card-glass)',
              border: '1px solid var(--border-subtle)',
              borderRadius: 'var(--radius-md)',
              padding: '14px 16px',
              marginTop: '12px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                <BarChart2 size={15} color="#ef4444" />
                <span style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-primary)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                  Relative Severity: Deviation Multipliers vs Baseline
                </span>
              </div>
              <div style={{ width: '100%', height: Math.max(120, rules.length * 36) }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={rules.map(r => ({
                      rule_id: r.rule_id,
                      multiplier: Number(r.deviation_multiplier.toFixed(2)),
                      rule_name: r.rule_name
                    }))}
                    layout="vertical"
                    margin={{ top: 5, right: 40, left: 10, bottom: 5 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke={gridColor} />
                    <XAxis type="number" stroke={axisColor} fontSize={11} tickFormatter={(v) => `${v}x`} />
                    <YAxis dataKey="rule_id" type="category" stroke={axisColor} fontSize={10} width={180} tick={{ fill: '#ef4444', fontWeight: 600 }} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: tooltipBg,
                        border: tooltipBorder,
                        color: tooltipText,
                        borderRadius: '8px',
                        fontSize: '0.8rem',
                        boxShadow: 'var(--shadow-card)'
                      }}
                      formatter={(val, name, props) => [`${val}x Baseline (${props.payload.rule_name})`, 'Deviation Multiplier']}
                    />
                    <Bar dataKey="multiplier" fill="#ef4444" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}

        {/* 3. Original Telemetry Feature Grid */}
        <div style={{ marginBottom: '24px' }}>
          <h4 style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.04em', marginBottom: '12px' }}>
            Original Enterprise Record Telemetry Snapshot
          </h4>
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
            gap: '10px',
            background: isLight ? 'rgba(0, 0, 0, 0.03)' : 'rgba(0, 0, 0, 0.25)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '14px'
          }}>
            {Object.entries(inputData).map(([key, val]) => (
              <div key={key} style={{ fontSize: '0.78rem' }}>
                <span style={{ color: 'var(--text-muted)', display: 'block' }}>{key.replace(/_/g, ' ')}</span>
                <span style={{ fontWeight: 600, color: 'var(--text-primary)', fontFamily: 'var(--font-mono)' }}>
                  {typeof val === 'number' ? val.toLocaleString() : String(val)}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* 4. Analyst Investigation & Status Workflow */}
        <div style={{
          background: 'var(--bg-card-glass)',
          border: '1px solid var(--border-subtle)',
          borderRadius: 'var(--radius-md)',
          padding: '16px',
          display: 'flex',
          flexDirection: 'column',
          gap: '12px'
        }}>
          <h4 style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
            Analyst Workflow & Resolution
          </h4>

          <div style={{ display: 'flex', gap: '12px', alignItems: 'center', flexWrap: 'wrap' }}>
            <label style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Status:</label>
            <select
              value={status}
              onChange={(e) => setStatus(e.target.value)}
              style={{
                background: 'var(--bg-primary)',
                border: '1px solid var(--border-subtle)',
                color: 'var(--text-primary)',
                padding: '6px 12px',
                borderRadius: '6px',
                fontSize: '0.82rem',
                outline: 'none',
                fontFamily: 'inherit'
              }}
            >
              <option value="NEW">NEW</option>
              <option value="ACKNOWLEDGED">ACKNOWLEDGED</option>
              <option value="RESOLVED">RESOLVED</option>
            </select>

            <input 
              type="text"
              placeholder="Investigation notes or mitigation actions..."
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              style={{
                flex: 1,
                minWidth: '220px',
                background: 'var(--bg-primary)',
                border: '1px solid var(--border-subtle)',
                color: 'var(--text-primary)',
                padding: '6px 12px',
                borderRadius: '6px',
                fontSize: '0.82rem',
                outline: 'none',
                fontFamily: 'inherit'
              }}
            />

            <button 
              className="btn btn-primary" 
              onClick={handleSave}
              disabled={isSaving}
              style={{ padding: '6px 14px' }}
            >
              <Save size={15} />
              <span>{isSaving ? 'Saving...' : 'Update Status'}</span>
            </button>
          </div>
        </div>

      </div>
    </div>
  );
}
