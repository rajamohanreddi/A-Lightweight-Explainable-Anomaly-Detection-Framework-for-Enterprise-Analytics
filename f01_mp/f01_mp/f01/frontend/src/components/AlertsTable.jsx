import React from 'react';
import { 
  Search, 
  Filter, 
  ChevronRight, 
  AlertCircle, 
  CheckCircle2, 
  Clock, 
  Layers,
  ChevronLeft
} from 'lucide-react';

export default function AlertsTable({ 
  alerts, 
  total, 
  page, 
  pageSize, 
  onPageChange,
  filters, 
  onFilterChange, 
  onSelectAlert,
  isLoading 
}) {
  const totalPages = Math.ceil(total / pageSize) || 1;

  const getSeverityBadgeClass = (severity) => {
    switch (severity?.toUpperCase()) {
      case 'CRITICAL': return 'badge badge-critical';
      case 'HIGH': return 'badge badge-high';
      case 'MEDIUM': return 'badge badge-medium';
      case 'LOW': default: return 'badge badge-low';
    }
  };

  const getStatusBadgeClass = (status) => {
    switch (status?.toUpperCase()) {
      case 'RESOLVED': return 'badge-status badge-status-resolved';
      case 'ACKNOWLEDGED': return 'badge-status badge-status-acknowledged';
      case 'NEW': default: return 'badge-status badge-status-new';
    }
  };

  const formatTime = (ts) => {
    if (!ts) return 'N/A';
    const date = new Date(ts);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }) + ' ' + date.toLocaleDateString([], { month: 'short', day: 'numeric' });
  };

  return (
    <div className="glass-card" style={{ padding: '24px' }}>
      {/* Table Header & Controls */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '16px',
        marginBottom: '20px'
      }}>
        <div>
          <h2 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--text-primary)' }}>
            Enterprise Alerts & Telemetry Feed
          </h2>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Showing {alerts.length} of {total} records • Ranked by Composite Priority Score
          </p>
        </div>

        {/* Filter Toolbar */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
          {/* Search Input */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            background: 'var(--bg-card-glass)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '6px 12px'
          }}>
            <Search size={15} color="var(--text-muted)" />
            <input 
              type="text" 
              placeholder="Search alert ID or text..."
              value={filters.search || ''}
              onChange={(e) => onFilterChange({ ...filters, search: e.target.value })}
              style={{
                background: 'transparent',
                border: 'none',
                color: 'var(--text-primary)',
                fontSize: '0.82rem',
                outline: 'none',
                width: '170px',
                fontFamily: 'inherit'
              }}
            />
          </div>

          {/* Severity Filter */}
          <select 
            value={filters.severity || 'ALL'}
            onChange={(e) => onFilterChange({ ...filters, severity: e.target.value })}
            style={{
              background: 'var(--bg-card-glass)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
              padding: '7px 12px',
              borderRadius: 'var(--radius-md)',
              fontSize: '0.82rem',
              outline: 'none',
              fontFamily: 'inherit',
              cursor: 'pointer'
            }}
          >
            <option value="ALL" style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>All Severities</option>
            <option value="CRITICAL" style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>Critical</option>
            <option value="HIGH" style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>High</option>
            <option value="MEDIUM" style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>Medium</option>
            <option value="LOW" style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>Low</option>
          </select>

          {/* Status Filter */}
          <select 
            value={filters.status || 'ALL'}
            onChange={(e) => onFilterChange({ ...filters, status: e.target.value })}
            style={{
              background: 'var(--bg-card-glass)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
              padding: '7px 12px',
              borderRadius: 'var(--radius-md)',
              fontSize: '0.82rem',
              outline: 'none',
              fontFamily: 'inherit',
              cursor: 'pointer'
            }}
          >
            <option value="ALL" style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>All Statuses</option>
            <option value="NEW" style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>New</option>
            <option value="ACKNOWLEDGED" style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>Acknowledged</option>
            <option value="RESOLVED" style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>Resolved</option>
          </select>

          {/* Anomaly Only Toggle */}
          <button
            className="btn"
            onClick={() => onFilterChange({ ...filters, is_anomaly: filters.is_anomaly ? null : true })}
            style={{
              background: filters.is_anomaly ? 'rgba(99, 102, 241, 0.15)' : 'var(--bg-card-glass)',
              borderColor: filters.is_anomaly ? 'var(--accent-primary)' : 'var(--border-subtle)',
              color: filters.is_anomaly ? 'var(--accent-primary)' : 'var(--text-secondary)',
              fontSize: '0.82rem',
              padding: '6px 12px'
            }}
          >
            <Filter size={14} />
            <span>{filters.is_anomaly ? 'Anomalies Only (Active)' : 'All Records'}</span>
          </button>
        </div>
      </div>

      {/* Table Container */}
      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.85rem' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border-subtle)', color: 'var(--text-muted)', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
              <th style={{ padding: '12px 14px' }}>Severity</th>
              <th style={{ padding: '12px 14px' }}>Alert ID</th>
              <th style={{ padding: '12px 14px' }}>Time</th>
              <th style={{ padding: '12px 14px' }}>Anomaly Score</th>
              <th style={{ padding: '12px 14px' }}>Priority</th>
              <th style={{ padding: '12px 14px' }}>Confidence</th>
              <th style={{ padding: '12px 14px' }}>Rule Justification (Explainability)</th>
              <th style={{ padding: '12px 14px' }}>Status</th>
              <th style={{ padding: '12px 14px', textAlign: 'right' }}>Action</th>
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr>
                <td colSpan="9" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
                  Loading alerts feed...
                </td>
              </tr>
            ) : alerts.length === 0 ? (
              <tr>
                <td colSpan="9" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
                  No alerts match the selected criteria.
                </td>
              </tr>
            ) : (
              alerts.map((alert) => {
                const isCrit = alert.severity === 'CRITICAL';
                const isHigh = alert.severity === 'HIGH';
                return (
                  <tr 
                    key={alert.id}
                    onClick={() => onSelectAlert(alert)}
                    style={{
                      borderBottom: '1px solid var(--border-subtle)',
                      cursor: 'pointer',
                      transition: 'background 0.15s ease',
                      background: isCrit ? 'rgba(239, 68, 68, 0.03)' : isHigh ? 'rgba(249, 115, 22, 0.03)' : 'transparent'
                    }}
                    onMouseEnter={(e) => e.currentTarget.style.background = 'var(--bg-card-hover)'}
                    onMouseLeave={(e) => e.currentTarget.style.background = isCrit ? 'rgba(239, 68, 68, 0.03)' : isHigh ? 'rgba(249, 115, 22, 0.03)' : 'transparent'}
                  >
                    {/* Severity Badge */}
                    <td style={{ padding: '14px' }}>
                      <span className={getSeverityBadgeClass(alert.severity)}>
                        {alert.severity}
                      </span>
                    </td>

                    {/* Alert ID */}
                    <td style={{ padding: '14px', fontFamily: 'var(--font-mono)', fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.8rem' }}>
                      {alert.id}
                    </td>

                    {/* Timestamp */}
                    <td style={{ padding: '14px', color: 'var(--text-secondary)', fontSize: '0.78rem' }}>
                      {formatTime(alert.timestamp)}
                    </td>

                    {/* Anomaly Score with Visual Bar */}
                    <td style={{ padding: '14px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <div style={{
                          width: '45px',
                          height: '6px',
                          background: 'var(--border-subtle)',
                          borderRadius: '3px',
                          overflow: 'hidden'
                        }}>
                          <div style={{
                            width: `${Math.min(100, alert.anomaly_score)}%`,
                            height: '100%',
                            background: alert.anomaly_score >= 75 ? '#ef4444' : alert.anomaly_score >= 50 ? '#f59e0b' : '#10b981'
                          }}></div>
                        </div>
                        <span style={{ fontWeight: 700, color: alert.is_anomaly ? '#ef4444' : '#10b981' }}>
                          {alert.anomaly_score.toFixed(1)}
                        </span>
                      </div>
                    </td>

                    {/* Priority Score */}
                    <td style={{ padding: '14px', fontWeight: 800, color: 'var(--text-primary)' }}>
                      {alert.priority_score.toFixed(1)}
                    </td>

                    {/* Confidence % */}
                    <td style={{ padding: '14px', color: '#06b6d4', fontWeight: 600 }}>
                      {alert.confidence.toFixed(1)}%
                    </td>

                    {/* Human-Readable Justification Snippet */}
                    <td style={{ padding: '14px', maxWidth: '320px' }}>
                      <div style={{
                        whiteSpace: 'nowrap',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        color: 'var(--text-primary)',
                        fontSize: '0.82rem'
                      }} title={alert.human_readable_justification}>
                        {alert.human_readable_justification}
                      </div>
                      {alert.triggered_rules && alert.triggered_rules.length > 0 && (
                        <div style={{ display: 'flex', gap: '4px', marginTop: '4px' }}>
                          <span style={{
                            fontSize: '0.68rem',
                            padding: '1px 6px',
                            borderRadius: '3px',
                            background: 'rgba(99, 102, 241, 0.15)',
                            color: '#a5b4fc',
                            fontWeight: 600
                          }}>
                            {alert.triggered_rules.length} rule{alert.triggered_rules.length > 1 ? 's' : ''} triggered
                          </span>
                        </div>
                      )}
                    </td>

                    {/* Status */}
                    <td style={{ padding: '14px' }}>
                      <span className={getStatusBadgeClass(alert.status)}>
                        {alert.status}
                      </span>
                    </td>

                    {/* Inspect Action */}
                    <td style={{ padding: '14px', textAlign: 'right' }}>
                      <button 
                        className="btn btn-secondary"
                        style={{ padding: '4px 10px', fontSize: '0.75rem' }}
                        onClick={(e) => {
                          e.stopPropagation();
                          onSelectAlert(alert);
                        }}
                      >
                        <span>Explain</span>
                        <ChevronRight size={14} />
                      </button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination Controls */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        marginTop: '20px',
        paddingTop: '16px',
        borderTop: '1px solid var(--border-subtle)',
        fontSize: '0.82rem',
        color: 'var(--text-secondary)'
      }}>
        <div>
          Page {page} of {totalPages}
        </div>
        <div style={{ display: 'flex', gap: '8px' }}>
          <button 
            className="btn btn-secondary" 
            disabled={page <= 1}
            onClick={() => onPageChange(page - 1)}
            style={{ padding: '6px 12px' }}
          >
            <ChevronLeft size={14} />
            <span>Previous</span>
          </button>
          <button 
            className="btn btn-secondary" 
            disabled={page >= totalPages}
            onClick={() => onPageChange(page + 1)}
            style={{ padding: '6px 12px' }}
          >
            <span>Next</span>
            <ChevronRight size={14} />
          </button>
        </div>
      </div>
    </div>
  );
}
