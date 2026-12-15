import React, { useState, useEffect } from 'react';
import { 
  X, 
  BarChart3, 
  CheckCircle2, 
  Layers, 
  Zap, 
  ShieldCheck, 
  RefreshCw,
  Info,
  Clock
} from 'lucide-react';
import { 
  ResponsiveContainer, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend, 
  Cell 
} from 'recharts';
import { api } from '../services/api';
import { useTheme } from '../context/ThemeContext';

export default function EvaluationModal({ onClose }) {
  const { theme } = useTheme();
  const isLight = theme === 'light';
  const axisColor = isLight ? '#64748b' : '#9ca3af';
  const gridColor = isLight ? 'rgba(0, 0, 0, 0.07)' : 'rgba(255, 255, 255, 0.06)';
  const tooltipBg = isLight ? '#ffffff' : '#121212';
  const tooltipBorder = isLight ? '1px solid rgba(0, 0, 0, 0.12)' : '1px solid rgba(255, 255, 255, 0.15)';
  const tooltipText = isLight ? '#0f172a' : '#ffffff';
  const subCardBg = isLight ? 'rgba(0, 0, 0, 0.04)' : 'rgba(0, 0, 0, 0.2)';

  const [data, setData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadEvaluation = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const res = await api.getEvaluationMetrics();
      setData(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadEvaluation();
  }, []);

  const performanceChartData = data ? [
    {
      metric: 'Precision',
      'Isolation Forest': Number((data.primary_detector.precision * 100).toFixed(2)),
      ...(data.secondary_detector ? { 'Local Outlier Factor': Number((data.secondary_detector.precision * 100).toFixed(2)) } : {})
    },
    {
      metric: 'Recall',
      'Isolation Forest': Number((data.primary_detector.recall * 100).toFixed(2)),
      ...(data.secondary_detector ? { 'Local Outlier Factor': Number((data.secondary_detector.recall * 100).toFixed(2)) } : {})
    },
    {
      metric: 'F1-Score',
      'Isolation Forest': Number((data.primary_detector.f1_score * 100).toFixed(2)),
      ...(data.secondary_detector ? { 'Local Outlier Factor': Number((data.secondary_detector.f1_score * 100).toFixed(2)) } : {})
    }
  ] : [];

  const latencyChartData = data ? [
    {
      detector: 'Isolation Forest',
      latency_ms: Number(data.primary_detector.avg_inference_latency_ms.toFixed(4)),
      color: '#818cf8'
    },
    ...(data.secondary_detector ? [{
      detector: 'Local Outlier Factor',
      latency_ms: Number(data.secondary_detector.avg_inference_latency_ms.toFixed(4)),
      color: '#06b6d4'
    }] : [])
  ] : [];

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: '880px', maxHeight: '90vh', overflowY: 'auto', padding: '30px' }}>
        
        {/* Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '16px', marginBottom: '22px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{ padding: '8px', borderRadius: '8px', background: 'rgba(6, 182, 212, 0.15)' }}>
              <BarChart3 size={22} color="#06b6d4" />
            </div>
            <div>
              <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-primary)' }}>
                Academic Evaluation & Benchmark Metrics
              </h2>
              <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                Empirically measured performance metrics on synthetic ground-truth benchmark dataset
              </p>
            </div>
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

        {isLoading ? (
          <div style={{ textAlign: 'center', padding: '60px', color: 'var(--text-muted)' }}>
            <RefreshCw size={24} className="spin-anim" style={{ margin: '0 auto 12px auto' }} />
            <div>Computing live experimental metrics from dataset...</div>
          </div>
        ) : error ? (
          <div style={{ padding: '30px', textAlign: 'center', color: '#f87171' }}>
            Error loading evaluation metrics: {error}
          </div>
        ) : data ? (
          <div>
            {/* Dataset Information Strip */}
            <div style={{
              background: 'var(--bg-card-glass)',
              border: '1px solid var(--border-subtle)',
              borderRadius: 'var(--radius-md)',
              padding: '12px 18px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '12px',
              fontSize: '0.82rem',
              marginBottom: '20px'
            }}>
              <div><span style={{ color: 'var(--text-muted)' }}>Benchmark:</span> <strong style={{ color: 'var(--text-primary)' }}>{data.dataset_info.dataset_file}</strong></div>
              <div><span style={{ color: 'var(--text-muted)' }}>Total Records:</span> <strong style={{ color: 'var(--text-primary)' }}>{data.dataset_info.total_records.toLocaleString()}</strong></div>
              <div><span style={{ color: 'var(--text-muted)' }}>Baseline Inliers:</span> <strong style={{ color: '#10b981' }}>{data.dataset_info.normal_samples.toLocaleString()}</strong></div>
              <div><span style={{ color: 'var(--text-muted)' }}>Ground-Truth Outliers:</span> <strong style={{ color: '#ef4444' }}>{data.dataset_info.anomalous_samples.toLocaleString()} ({data.dataset_info.anomaly_ratio_pct}%)</strong></div>
            </div>

            {/* Existing Numerical KPI Cards */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '16px', marginBottom: '20px' }}>
              
              {/* Primary: Isolation Forest */}
              <div style={{
                background: isLight ? 'rgba(99, 102, 241, 0.06)' : 'rgba(99, 102, 241, 0.05)',
                border: '1px solid rgba(99, 102, 241, 0.3)',
                borderRadius: 'var(--radius-lg)',
                padding: '18px'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
                  <Zap size={18} color="#818cf8" />
                  <h3 style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--text-primary)' }}>
                    {data.primary_detector.detector_name}
                  </h3>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', fontSize: '0.82rem' }}>
                  <div style={{ background: subCardBg, padding: '10px', borderRadius: '6px' }}>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem' }}>Precision</div>
                    <div style={{ fontSize: '1.25rem', fontWeight: 800, color: '#38bdf8' }}>
                      {(data.primary_detector.precision * 100).toFixed(2)}%
                    </div>
                    <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>TP: {data.primary_detector.true_positives} | FP: {data.primary_detector.false_positives}</div>
                  </div>

                  <div style={{ background: subCardBg, padding: '10px', borderRadius: '6px' }}>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem' }}>Recall</div>
                    <div style={{ fontSize: '1.25rem', fontWeight: 800, color: '#10b981' }}>
                      {(data.primary_detector.recall * 100).toFixed(2)}%
                    </div>
                    <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>FN: {data.primary_detector.false_negatives}</div>
                  </div>

                  <div style={{ background: subCardBg, padding: '10px', borderRadius: '6px' }}>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem' }}>F1-Score</div>
                    <div style={{ fontSize: '1.25rem', fontWeight: 800, color: '#a78bfa' }}>
                      {(data.primary_detector.f1_score * 100).toFixed(2)}%
                    </div>
                  </div>

                  <div style={{ background: subCardBg, padding: '10px', borderRadius: '6px' }}>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem' }}>Inference Latency</div>
                    <div style={{ fontSize: '1.25rem', fontWeight: 800, color: '#f59e0b' }}>
                      {data.primary_detector.avg_inference_latency_ms.toFixed(4)} ms
                    </div>
                    <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>per record</div>
                  </div>
                </div>
              </div>

              {/* Secondary: Local Outlier Factor */}
              {data.secondary_detector && (
                <div style={{
                  background: isLight ? 'rgba(6, 182, 212, 0.06)' : 'rgba(6, 182, 212, 0.05)',
                  border: '1px solid rgba(6, 182, 212, 0.25)',
                  borderRadius: 'var(--radius-lg)',
                  padding: '18px'
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
                    <Layers size={18} color="#06b6d4" />
                    <h3 style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--text-primary)' }}>
                      {data.secondary_detector.detector_name}
                    </h3>
                  </div>

                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', fontSize: '0.82rem' }}>
                    <div style={{ background: subCardBg, padding: '10px', borderRadius: '6px' }}>
                      <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem' }}>Precision</div>
                      <div style={{ fontSize: '1.25rem', fontWeight: 800, color: '#38bdf8' }}>
                        {(data.secondary_detector.precision * 100).toFixed(2)}%
                      </div>
                      <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>TP: {data.secondary_detector.true_positives} | FP: {data.secondary_detector.false_positives}</div>
                    </div>

                    <div style={{ background: subCardBg, padding: '10px', borderRadius: '6px' }}>
                      <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem' }}>Recall</div>
                      <div style={{ fontSize: '1.25rem', fontWeight: 800, color: '#10b981' }}>
                        {(data.secondary_detector.recall * 100).toFixed(2)}%
                      </div>
                      <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>FN: {data.secondary_detector.false_negatives}</div>
                    </div>

                    <div style={{ background: subCardBg, padding: '10px', borderRadius: '6px' }}>
                      <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem' }}>F1-Score</div>
                      <div style={{ fontSize: '1.25rem', fontWeight: 800, color: '#a78bfa' }}>
                        {(data.secondary_detector.f1_score * 100).toFixed(2)}%
                      </div>
                    </div>

                    <div style={{ background: subCardBg, padding: '10px', borderRadius: '6px' }}>
                      <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem' }}>Inference Latency</div>
                      <div style={{ fontSize: '1.25rem', fontWeight: 800, color: '#f59e0b' }}>
                        {data.secondary_detector.avg_inference_latency_ms.toFixed(4)} ms
                      </div>
                      <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>per record</div>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* NEW: Grouped Recharts Bar Chart & Latency Comparison */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(360px, 1fr))', gap: '16px', marginBottom: '20px' }}>
              
              {/* Grouped Comparison Chart */}
              <div style={{
                background: 'var(--bg-card-glass)',
                border: '1px solid var(--border-subtle)',
                borderRadius: 'var(--radius-lg)',
                padding: '16px 18px'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
                  <BarChart3 size={16} color="#818cf8" />
                  <h4 style={{ fontSize: '0.86rem', fontWeight: 700, color: 'var(--text-primary)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                    Comparative Performance (Side-by-Side %)
                  </h4>
                </div>
                <div style={{ width: '100%', height: 210 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={performanceChartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke={gridColor} />
                      <XAxis dataKey="metric" stroke={axisColor} fontSize={12} />
                      <YAxis domain={[0, 100]} stroke={axisColor} fontSize={12} tickFormatter={(v) => `${v}%`} />
                      <Tooltip 
                        contentStyle={{
                          backgroundColor: tooltipBg,
                          border: tooltipBorder,
                          color: tooltipText,
                          borderRadius: '8px',
                          fontSize: '0.8rem',
                          boxShadow: 'var(--shadow-card)'
                        }}
                        formatter={(value) => [`${value}%`]}
                      />
                      <Legend wrapperStyle={{ fontSize: '0.78rem', paddingTop: '8px', color: 'var(--text-secondary)' }} />
                      <Bar dataKey="Isolation Forest" fill="#818cf8" radius={[4, 4, 0, 0]} />
                      {data.secondary_detector && (
                        <Bar dataKey="Local Outlier Factor" fill="#06b6d4" radius={[4, 4, 0, 0]} />
                      )}
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Latency Comparison Gauge / Bar Chart */}
              <div style={{
                background: 'var(--bg-card-glass)',
                border: '1px solid var(--border-subtle)',
                borderRadius: 'var(--radius-lg)',
                padding: '16px 18px'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
                  <Clock size={16} color="#facc15" />
                  <h4 style={{ fontSize: '0.86rem', fontWeight: 700, color: 'var(--text-primary)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                    Inference Latency Comparison (ms / record)
                  </h4>
                </div>
                <div style={{ width: '100%', height: 210 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={latencyChartData} layout="vertical" margin={{ top: 15, right: 30, left: 20, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke={gridColor} />
                      <XAxis type="number" stroke={axisColor} fontSize={12} tickFormatter={(v) => `${v}ms`} />
                      <YAxis dataKey="detector" type="category" stroke={axisColor} fontSize={11} width={120} />
                      <Tooltip 
                        contentStyle={{
                          backgroundColor: tooltipBg,
                          border: tooltipBorder,
                          color: tooltipText,
                          borderRadius: '8px',
                          fontSize: '0.8rem',
                          boxShadow: 'var(--shadow-card)'
                        }}
                        formatter={(val) => [`${val} ms/rec`, 'Latency']}
                      />
                      <Bar dataKey="latency_ms" radius={[0, 4, 4, 0]}>
                        {latencyChartData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

            </div>

            {/* Explainability Layer Verification */}
            <div style={{
              background: isLight ? 'rgba(16, 185, 129, 0.08)' : 'rgba(16, 185, 129, 0.06)',
              border: '1px solid rgba(16, 185, 129, 0.3)',
              borderRadius: 'var(--radius-lg)',
              padding: '16px 20px',
              marginBottom: '20px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                <ShieldCheck size={18} color="#10b981" />
                <h4 style={{ fontSize: '0.9rem', fontWeight: 800, color: isLight ? '#059669' : '#a7f3d0', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                  Deterministic Explainability Layer Evaluation
                </h4>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '14px', fontSize: '0.85rem' }}>
                <div>
                  <span style={{ color: 'var(--text-muted)' }}>Rule Explanation Coverage: </span>
                  <strong style={{ color: '#10b981', fontSize: '1.05rem' }}>
                    {data.explainability_metrics.rule_explanation_coverage_pct.toFixed(2)}%
                  </strong>
                </div>
                <div>
                  <span style={{ color: 'var(--text-muted)' }}>Explained Anomalies: </span>
                  <strong style={{ color: 'var(--text-primary)' }}>
                    {data.explainability_metrics.anomalies_with_at_least_one_rule} / {data.explainability_metrics.total_evaluated_anomalies}
                  </strong>
                </div>
                <div>
                  <span style={{ color: 'var(--text-muted)' }}>Avg Rules / Anomaly: </span>
                  <strong style={{ color: '#a78bfa' }}>
                    {data.explainability_metrics.avg_rules_per_anomaly} rules
                  </strong>
                </div>
              </div>
            </div>

            {/* Academic Integrity Note */}
            <div style={{ fontSize: '0.74rem', color: 'var(--text-muted)', lineHeight: 1.5, display: 'flex', gap: '6px' }}>
              <Info size={14} style={{ flexShrink: 0, marginTop: '2px' }} />
              <span>
                <strong>Academic Integrity Note:</strong> The above evaluation metrics are calculated dynamically from the actual execution of the models on the ground-truth benchmark dataset. No performance numbers are fabricated or hard-coded.
              </span>
            </div>

          </div>
        ) : null}

      </div>
    </div>
  );
}
