import React, { useState } from 'react';
import { 
  X, 
  Play, 
  Sparkles, 
  Cpu, 
  DollarSign, 
  Activity, 
  Server, 
  CheckCircle2, 
  AlertTriangle,
  Info
} from 'lucide-react';
import { api } from '../services/api';

const PRESETS = [
  {
    name: 'Normal Operations',
    description: 'Routine baseline traffic',
    data: {
      transaction_amount: 110.0,
      transaction_frequency: 2,
      response_time: 85.0,
      cpu_utilization: 32.0,
      memory_utilization: 45.0,
      error_rate: 0.2,
      login_count: 3,
      request_volume: 160,
      network_volume: 850.0,
      service: 'payment-gateway',
      status_code: 200
    }
  },
  {
    name: 'Transaction Spike',
    description: 'Sudden high-value transfer',
    data: {
      transaction_amount: 6850.0,
      transaction_frequency: 16,
      response_time: 120.0,
      cpu_utilization: 35.0,
      memory_utilization: 48.0,
      error_rate: 0.1,
      login_count: 2,
      request_volume: 190,
      network_volume: 950.0,
      service: 'payment-gateway',
      status_code: 200
    }
  },
  {
    name: 'Host Infrastructure Stress',
    description: 'Extreme CPU & Memory load',
    data: {
      transaction_amount: 95.0,
      transaction_frequency: 2,
      response_time: 420.0,
      cpu_utilization: 97.8,
      memory_utilization: 95.5,
      error_rate: 1.8,
      login_count: 3,
      request_volume: 240,
      network_volume: 1400.0,
      service: 'order-service',
      status_code: 200
    }
  },
  {
    name: 'Application Degradation',
    description: 'Severe timeouts & error rate',
    data: {
      transaction_amount: 140.0,
      transaction_frequency: 3,
      response_time: 3200.0,
      cpu_utilization: 68.0,
      memory_utilization: 62.0,
      error_rate: 24.5,
      login_count: 4,
      request_volume: 280,
      network_volume: 1200.0,
      service: 'inventory-service',
      status_code: 503
    }
  },
  {
    name: 'Credential Velocity / Burst',
    description: 'Mass login attempts / DDoS',
    data: {
      transaction_amount: 0.0,
      transaction_frequency: 0,
      response_time: 195.0,
      cpu_utilization: 62.0,
      memory_utilization: 56.0,
      error_rate: 5.2,
      login_count: 95,
      request_volume: 4600,
      network_volume: 22000.0,
      service: 'auth-service',
      status_code: 401
    }
  },
  {
    name: 'Multi-Layer Compound Failure',
    description: 'Multiple concurrent subsystem breaches',
    data: {
      transaction_amount: 5400.0,
      transaction_frequency: 14,
      response_time: 2100.0,
      cpu_utilization: 95.0,
      memory_utilization: 92.0,
      error_rate: 28.0,
      login_count: 45,
      request_volume: 3200,
      network_volume: 16000.0,
      service: 'payment-gateway',
      status_code: 500
    }
  }
];

export default function RealTimeSimulator({ onClose, onRecordAnalyzed }) {
  const [formData, setFormData] = useState(PRESETS[0].data);
  const [persistToDb, setPersistToDb] = useState(true);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [latencyMs, setLatencyMs] = useState(null);

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: Number(value) || value
    }));
  };

  const handlePresetSelect = (preset) => {
    setFormData(preset.data);
    setResult(null);
  };

  const handleRunAnalysis = async () => {
    setIsAnalyzing(true);
    const start = performance.now();
    try {
      let res;
      if (persistToDb) {
        res = await api.analyzeRecord(formData);
        if (onRecordAnalyzed) onRecordAnalyzed();
      } else {
        res = await api.previewRecord(formData);
      }
      const elapsed = (performance.now() - start).toFixed(2);
      setResult(res);
      setLatencyMs(elapsed);
    } catch (err) {
      alert(`Simulation error: ${err.message}`);
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: '920px', padding: '30px' }}>
        
        {/* Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '16px', marginBottom: '20px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Activity size={20} color="#a855f7" />
              <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-primary)' }}>
                Real-Time Telemetry Anomaly Simulator
              </h2>
            </div>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '2px' }}>
              Inject custom telemetry dimensions to test Isolation Forest scoring and deterministic rule justifications in real-time.
            </p>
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

        {/* Preset Selector */}
        <div style={{ marginBottom: '20px' }}>
          <label style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.04em', display: 'block', marginBottom: '8px' }}>
            Quick Scenario Presets:
          </label>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(135px, 1fr))', gap: '8px' }}>
            {PRESETS.map((preset, idx) => (
              <button
                key={idx}
                onClick={() => handlePresetSelect(preset)}
                style={{
                  background: JSON.stringify(formData) === JSON.stringify(preset.data) ? 'rgba(99, 102, 241, 0.18)' : 'var(--bg-card-glass)',
                  border: `1px solid ${JSON.stringify(formData) === JSON.stringify(preset.data) ? 'var(--accent-primary)' : 'var(--border-subtle)'}`,
                  borderRadius: 'var(--radius-md)',
                  padding: '8px 10px',
                  color: 'var(--text-primary)',
                  cursor: 'pointer',
                  textAlign: 'left',
                  transition: 'all 0.15s ease'
                }}
              >
                <div style={{ fontSize: '0.78rem', fontWeight: 700 }}>{preset.name}</div>
                <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)', marginTop: '2px' }}>{preset.description}</div>
              </button>
            ))}
          </div>
        </div>

        {/* Form Inputs Grid */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '14px',
          background: 'var(--bg-card-glass)',
          border: '1px solid var(--border-subtle)',
          borderRadius: 'var(--radius-lg)',
          padding: '18px',
          marginBottom: '20px'
        }}>
          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>Transaction Amount ($)</label>
            <input 
              type="number" 
              value={formData.transaction_amount} 
              onChange={(e) => handleInputChange('transaction_amount', e.target.value)}
              style={{ width: '100%', background: 'var(--bg-primary)', border: '1px solid var(--border-subtle)', color: 'var(--text-primary)', padding: '6px 10px', borderRadius: '6px', fontSize: '0.85rem' }}
            />
          </div>

          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>Txn Frequency (txn/min)</label>
            <input 
              type="number" 
              value={formData.transaction_frequency} 
              onChange={(e) => handleInputChange('transaction_frequency', e.target.value)}
              style={{ width: '100%', background: 'var(--bg-primary)', border: '1px solid var(--border-subtle)', color: 'var(--text-primary)', padding: '6px 10px', borderRadius: '6px', fontSize: '0.85rem' }}
            />
          </div>

          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>Response Time / Latency (ms)</label>
            <input 
              type="number" 
              value={formData.response_time} 
              onChange={(e) => handleInputChange('response_time', e.target.value)}
              style={{ width: '100%', background: 'var(--bg-primary)', border: '1px solid var(--border-subtle)', color: 'var(--text-primary)', padding: '6px 10px', borderRadius: '6px', fontSize: '0.85rem' }}
            />
          </div>

          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>CPU Utilization (%)</label>
            <input 
              type="number" 
              value={formData.cpu_utilization} 
              onChange={(e) => handleInputChange('cpu_utilization', e.target.value)}
              style={{ width: '100%', background: 'var(--bg-primary)', border: '1px solid var(--border-subtle)', color: 'var(--text-primary)', padding: '6px 10px', borderRadius: '6px', fontSize: '0.85rem' }}
            />
          </div>

          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>Memory Utilization (%)</label>
            <input 
              type="number" 
              value={formData.memory_utilization} 
              onChange={(e) => handleInputChange('memory_utilization', e.target.value)}
              style={{ width: '100%', background: 'var(--bg-primary)', border: '1px solid var(--border-subtle)', color: 'var(--text-primary)', padding: '6px 10px', borderRadius: '6px', fontSize: '0.85rem' }}
            />
          </div>

          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>Error Rate (%)</label>
            <input 
              type="number" 
              value={formData.error_rate} 
              onChange={(e) => handleInputChange('error_rate', e.target.value)}
              style={{ width: '100%', background: 'var(--bg-primary)', border: '1px solid var(--border-subtle)', color: 'var(--text-primary)', padding: '6px 10px', borderRadius: '6px', fontSize: '0.85rem' }}
            />
          </div>

          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>Login Count (logins/min)</label>
            <input 
              type="number" 
              value={formData.login_count} 
              onChange={(e) => handleInputChange('login_count', e.target.value)}
              style={{ width: '100%', background: 'var(--bg-primary)', border: '1px solid var(--border-subtle)', color: 'var(--text-primary)', padding: '6px 10px', borderRadius: '6px', fontSize: '0.85rem' }}
            />
          </div>

          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>Request Volume (req/min)</label>
            <input 
              type="number" 
              value={formData.request_volume} 
              onChange={(e) => handleInputChange('request_volume', e.target.value)}
              style={{ width: '100%', background: 'var(--bg-primary)', border: '1px solid var(--border-subtle)', color: 'var(--text-primary)', padding: '6px 10px', borderRadius: '6px', fontSize: '0.85rem' }}
            />
          </div>
        </div>

        {/* Action Controls */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '22px' }}>
          <label style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.82rem', color: 'var(--text-secondary)', cursor: 'pointer' }}>
            <input 
              type="checkbox" 
              checked={persistToDb} 
              onChange={(e) => setPersistToDb(e.target.checked)} 
              style={{ accentColor: 'var(--accent-primary)' }}
            />
            <span>Persist result as active alert in database</span>
          </label>

          <button 
            className="btn btn-primary"
            onClick={handleRunAnalysis}
            disabled={isAnalyzing}
            style={{ padding: '9px 24px', fontSize: '0.9rem' }}
          >
            <Play size={16} />
            <span>{isAnalyzing ? 'Evaluating Pipeline...' : 'Run Real-Time Analysis'}</span>
          </button>
        </div>

        {/* Output Results View */}
        {result && (
          <div style={{
            background: 'var(--bg-secondary)',
            border: `1px solid ${result.is_anomaly ? 'rgba(239, 68, 68, 0.4)' : 'rgba(16, 185, 129, 0.4)'}`,
            borderRadius: 'var(--radius-lg)',
            padding: '20px',
            boxShadow: 'var(--shadow-card)',
            animation: 'fadeIn 0.25s ease-out'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <span className={result.severity === 'CRITICAL' ? 'badge badge-critical' : result.severity === 'HIGH' ? 'badge badge-high' : result.severity === 'MEDIUM' ? 'badge badge-medium' : 'badge badge-low'}>
                  {result.severity}
                </span>
                <h3 style={{ fontSize: '1.05rem', fontWeight: 800, color: 'var(--text-primary)' }}>
                  {result.is_anomaly ? 'Anomaly Detected' : 'Normal Telemetry Verified'}
                </h3>
              </div>
              <span style={{ fontSize: '0.75rem', color: 'var(--accent-primary)', fontFamily: 'var(--font-mono)' }}>
                Pipeline Latency: {latencyMs} ms
              </span>
            </div>

            {/* Score Strip */}
            <div style={{ display: 'flex', gap: '18px', marginBottom: '16px', fontSize: '0.85rem' }}>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>Anomaly Score: </span>
                <strong style={{ color: result.anomaly_score >= 50 ? '#ef4444' : '#10b981' }}>{result.anomaly_score.toFixed(1)}/100</strong>
              </div>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>Priority: </span>
                <strong style={{ color: 'var(--text-primary)' }}>{result.priority_score.toFixed(1)}/100</strong>
              </div>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>Confidence: </span>
                <strong style={{ color: '#06b6d4' }}>{result.confidence.toFixed(1)}%</strong>
              </div>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>Rules Triggered: </span>
                <strong style={{ color: '#a855f7' }}>{result.triggered_rules.length}</strong>
              </div>
            </div>

            {/* Plain-Text Grounded Explanation */}
            <div style={{
              background: 'var(--bg-card-hover)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '8px',
              padding: '12px 16px',
              fontSize: '0.88rem',
              color: 'var(--text-primary)',
              lineHeight: 1.5
            }}>
              <strong>Human-Readable Justification:</strong> {result.human_readable_justification}
            </div>
          </div>
        )}

      </div>
    </div>
  );
}
