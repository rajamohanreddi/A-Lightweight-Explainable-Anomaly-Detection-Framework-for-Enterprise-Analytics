import React from 'react';
import { 
  Database, 
  AlertTriangle, 
  Flame, 
  ShieldAlert, 
  Gauge, 
  TrendingUp 
} from 'lucide-react';

export default function SummaryCards({ stats, isLoading }) {
  const isLoaded = !!stats;
  const totalRecords = stats?.total_records ?? 0;
  const totalAnomalies = stats?.total_anomalies ?? 0;
  const anomalyRate = totalRecords > 0 ? ((totalAnomalies / totalRecords) * 100).toFixed(1) : '0.0';

  const cards = [
    {
      title: 'Processed Records',
      value: isLoaded ? totalRecords.toLocaleString() : '---',
      subtitle: isLoaded ? `${stats.normal_records || 0} baseline records` : 'Loading telemetry...',
      icon: Database,
      color: '#6366f1',
      bgGlow: 'rgba(99, 102, 241, 0.1)'
    },
    {
      title: 'Flagged Anomalies',
      value: isLoaded ? totalAnomalies.toLocaleString() : '---',
      subtitle: isLoaded ? `${anomalyRate}% anomaly rate` : 'Evaluating records...',
      icon: AlertTriangle,
      color: '#f59e0b',
      bgGlow: 'rgba(245, 158, 11, 0.1)'
    },
    {
      title: 'Critical Tiers',
      value: isLoaded ? (stats.critical_count || 0).toLocaleString() : '---',
      subtitle: isLoaded ? `${stats.high_count || 0} high severity` : 'Calculating SLA...',
      icon: Flame,
      color: '#ef4444',
      bgGlow: 'rgba(239, 68, 68, 0.1)'
    },
    {
      title: 'Avg Anomaly Score',
      value: isLoaded ? (stats.anomaly_avg_score ? `${stats.anomaly_avg_score}/100` : '0/100') : '---',
      subtitle: 'Higher indicates outlier extremity',
      icon: Gauge,
      color: '#a855f7',
      bgGlow: 'rgba(168, 85, 247, 0.1)'
    },
    {
      title: 'Detection Confidence',
      value: isLoaded ? (stats.anomaly_avg_confidence ? `${stats.anomaly_avg_confidence}%` : '0%') : '---',
      subtitle: 'Multi-factor evidence weight',
      icon: ShieldAlert,
      color: '#06b6d4',
      bgGlow: 'rgba(6, 182, 212, 0.1)'
    },
    {
      title: 'Avg Priority Score',
      value: isLoaded ? (stats.anomaly_avg_priority ? `${stats.anomaly_avg_priority}/100` : '0/100') : '---',
      subtitle: 'Tri-factor ranked priority',
      icon: TrendingUp,
      color: '#ec4899',
      bgGlow: 'rgba(236, 72, 153, 0.1)'
    }
  ];

  return (
    <div style={{
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
      gap: '16px',
      marginBottom: '24px'
    }}>
      {cards.map((card, idx) => {
        const Icon = card.icon;
        return (
          <div key={idx} className="glass-card" style={{
            padding: '18px 20px',
            position: 'relative',
            overflow: 'hidden'
          }}>
            {/* Ambient Corner Glow */}
            <div style={{
              position: 'absolute',
              top: '-20px',
              right: '-20px',
              width: '80px',
              height: '80px',
              borderRadius: '50%',
              background: card.bgGlow,
              filter: 'blur(20px)',
              pointerEvents: 'none'
            }}></div>

            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px' }}>
              <span style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                {card.title}
              </span>
              <div style={{
                padding: '6px',
                borderRadius: '8px',
                background: `rgba(${card.color === '#6366f1' ? '99, 102, 241' : card.color === '#ef4444' ? '239, 68, 68' : '6, 182, 212'}, 0.12)`
              }}>
                <Icon size={18} color={card.color} />
              </div>
            </div>

            <div style={{ fontSize: '1.65rem', fontWeight: 800, color: 'var(--text-primary)', letterSpacing: '-0.02em', lineHeight: 1.1 }}>
              {card.value}
            </div>

            <div style={{ fontSize: '0.74rem', color: 'var(--text-muted)', marginTop: '6px' }}>
              {card.subtitle}
            </div>
          </div>
        );
      })}
    </div>
  );
}
