import React, { useState, useEffect, useRef } from 'react';
import { 
  ShieldAlert, 
  Activity, 
  Sparkles, 
  BarChart3, 
  RefreshCw,
  CheckCircle2,
  AlertCircle,
  Bell,
  Upload,
  User,
  LogOut,
  Clock,
  ChevronRight,
  Sun,
  Moon
} from 'lucide-react';
import { api } from '../services/api';
import { useTheme } from '../context/ThemeContext';

export default function Navbar({ 
  onOpenSimulator, 
  onOpenEvaluation, 
  onSeedDemo, 
  onRefresh, 
  isRefreshing,
  systemStatus,
  onSelectAlert,
  currentUser,
  onLogout,
  showToast
}) {
  const { theme, toggleTheme } = useTheme();
  const isHealthy = systemStatus && systemStatus.status === 'healthy';
  const [isBellOpen, setIsBellOpen] = useState(false);
  const [recentAlerts, setRecentAlerts] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [isUploading, setIsUploading] = useState(false);
  const fileInputRef = useRef(null);
  const bellRef = useRef(null);

  const fetchRecentAlerts = async () => {
    try {
      const res = await api.getAlerts({ limit: 10 });
      if (res && res.alerts) {
        setRecentAlerts(res.alerts);
        const unresolved = res.alerts.filter(a => a.status !== 'RESOLVED').length;
        setUnreadCount(unresolved);
      }
    } catch {
      // Silently fail if not authenticated yet
    }
  };

  useEffect(() => {
    fetchRecentAlerts();
  }, [isRefreshing]);

  // Click outside to close bell dropdown
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (bellRef.current && !bellRef.current.contains(e.target)) {
        setIsBellOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleFileSelect = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith('.csv')) {
      if (showToast) showToast('Please select a valid .csv file.', 'error');
      return;
    }

    setIsUploading(true);
    if (showToast) showToast('Analyzing dataset with ML pipeline & domain rule engine...', 'info');
    try {
      const result = await api.uploadDataset(file);
      if (showToast) {
        showToast(result.message || `Analyzed ${result.rows_processed} records!`, 'success');
      }
      if (onRefresh) onRefresh();
      fetchRecentAlerts();
    } catch (err) {
      if (showToast) {
        showToast(`Dataset upload failed: ${err.message}`, 'error');
      }
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const getSeverityBadgeStyle = (severity) => {
    switch (severity?.toUpperCase()) {
      case 'CRITICAL':
        return { background: 'var(--sev-crit-bg)', color: 'var(--sev-crit)', border: '1px solid rgba(239, 68, 68, 0.35)' };
      case 'HIGH':
        return { background: 'var(--sev-high-bg)', color: 'var(--sev-high)', border: '1px solid rgba(249, 115, 22, 0.35)' };
      case 'MEDIUM':
        return { background: 'var(--sev-med-bg)', color: 'var(--sev-med)', border: '1px solid rgba(245, 158, 11, 0.35)' };
      case 'LOW':
      default:
        return { background: 'var(--sev-low-bg)', color: 'var(--sev-low)', border: '1px solid rgba(16, 185, 129, 0.35)' };
    }
  };

  return (
    <header className="navbar-container" style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      padding: '16px 0 28px 0',
      borderBottom: '1px solid var(--border-subtle)',
      marginBottom: '28px',
      flexWrap: 'wrap',
      gap: '16px'
    }}>
      {/* Brand & Title */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
        <div style={{
          width: '46px',
          height: '46px',
          borderRadius: 'var(--radius-md)',
          background: 'linear-gradient(135deg, #4f46e5, #06b6d4)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 0 20px rgba(79, 70, 229, 0.4)'
        }}>
          <ShieldAlert size={26} color="#ffffff" />
        </div>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <h1 style={{ 
              fontSize: '1.35rem', 
              fontWeight: 800, 
              letterSpacing: '-0.02em',
              color: 'var(--text-primary)'
            }}>
              Explainable Anomaly Intelligence
            </h1>
            <span style={{
              background: 'rgba(99, 102, 241, 0.15)',
              border: '1px solid rgba(99, 102, 241, 0.3)',
              color: 'var(--accent-primary)',
              fontSize: '0.68rem',
              fontWeight: 700,
              padding: '2px 8px',
              borderRadius: '4px',
              letterSpacing: '0.05em'
            }}>
              v1.0 ACADEMIC
            </span>
          </div>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '2px' }}>
            Lightweight Enterprise Telemetry Scoring & Deterministic Rule-Based Justification
          </p>
        </div>
      </div>

      {/* System Status Pill & Action Buttons */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
        {/* Live Status Pill */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          padding: '6px 12px',
          background: isHealthy ? 'var(--sev-low-bg)' : 'var(--sev-crit-bg)',
          border: `1px solid ${isHealthy ? 'rgba(16, 185, 129, 0.25)' : 'rgba(239, 68, 68, 0.25)'}`,
          borderRadius: '9999px',
          fontSize: '0.75rem',
          fontWeight: 600,
          color: isHealthy ? 'var(--sev-low)' : 'var(--sev-crit)'
        }}>
          <span style={{
            width: '8px',
            height: '8px',
            borderRadius: '50%',
            backgroundColor: isHealthy ? 'var(--sev-low)' : 'var(--sev-crit)',
            boxShadow: `0 0 8px ${isHealthy ? 'var(--sev-low)' : 'var(--sev-crit)'}`
          }}></span>
          <span>{isHealthy ? 'Backend Active' : 'Connecting...'}</span>
          <span style={{ color: 'var(--text-muted)' }}>|</span>
          <span style={{ color: 'var(--text-secondary)' }}>Isolation Forest</span>
        </div>

        {/* Global Notification Bell */}
        <div style={{ position: 'relative' }} ref={bellRef}>
          <button 
            className="btn btn-secondary" 
            onClick={() => setIsBellOpen(!isBellOpen)}
            style={{ 
              position: 'relative', 
              padding: '8px 12px',
              background: isBellOpen ? 'var(--bg-card-hover)' : undefined
            }}
            title="Recent Alerts & Notifications"
          >
            <Bell size={16} color="#38bdf8" />
            {unreadCount > 0 && (
              <span style={{
                position: 'absolute',
                top: '-4px',
                right: '-4px',
                background: '#ef4444',
                color: '#ffffff',
                borderRadius: '9999px',
                fontSize: '0.65rem',
                fontWeight: 800,
                padding: '1px 5px',
                lineHeight: 1.2,
                boxShadow: '0 0 8px rgba(239, 68, 68, 0.8)'
              }}>
                {unreadCount}
              </span>
            )}
          </button>

          {/* Notification Dropdown Popover */}
          {isBellOpen && (
            <div className="glass-card" style={{
              position: 'absolute',
              top: 'calc(100% + 8px)',
              right: 0,
              width: '380px',
              maxHeight: '440px',
              overflowY: 'auto',
              zIndex: 1000,
              padding: '16px',
              boxShadow: theme === 'light' ? '0 16px 40px rgba(0, 0, 0, 0.15)' : '0 16px 40px rgba(0, 0, 0, 0.65)',
              background: 'var(--bg-secondary)',
              border: '1px solid var(--border-focus)'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '8px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Bell size={15} color="#38bdf8" />
                  <span style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-primary)' }}>Operational Alert Feed</span>
                </div>
                <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                  {unreadCount} unresolved
                </span>
              </div>

              {recentAlerts.length === 0 ? (
                <div style={{ padding: '24px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.8rem' }}>
                  No recent alerts detected.
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  {recentAlerts.map((alert) => (
                    <div 
                      key={alert.id}
                      onClick={() => {
                        if (onSelectAlert) onSelectAlert(alert);
                        setIsBellOpen(false);
                      }}
                      style={{
                        background: 'var(--bg-card-glass)',
                        border: '1px solid var(--border-subtle)',
                        borderRadius: 'var(--radius-md)',
                        padding: '10px 12px',
                        cursor: 'pointer',
                        transition: 'background 0.15s ease'
                      }}
                      onMouseEnter={(e) => e.currentTarget.style.background = 'var(--bg-card-hover)'}
                      onMouseLeave={(e) => e.currentTarget.style.background = 'var(--bg-card-glass)'}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                        <span style={{
                          ...getSeverityBadgeStyle(alert.severity),
                          fontSize: '0.65rem',
                          fontWeight: 700,
                          padding: '2px 6px',
                          borderRadius: '4px'
                        }}>
                          {alert.severity}
                        </span>
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                          <Clock size={11} />
                          {new Date(alert.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '3px' }}>
                        {alert.id}
                      </div>
                      <div style={{ 
                        fontSize: '0.74rem', 
                        color: 'var(--text-secondary)',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap'
                      }}>
                        {alert.human_readable_justification || 'Anomaly alert detected.'}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Theme Toggle Button */}
        <button 
          className="btn btn-secondary" 
          onClick={toggleTheme}
          title={theme === 'dark' ? 'Dark theme active (click for Light)' : 'Light theme active (click for Dark)'}
        >
          {theme === 'dark' ? (
            <Moon size={15} color="#a1a1aa" />
          ) : (
            <Sun size={15} color="#f59e0b" />
          )}
          <span>{theme === 'dark' ? 'Dark' : 'Light'}</span>
        </button>

        {/* Refresh Button */}
        <button 
          className="btn btn-secondary" 
          onClick={onRefresh}
          disabled={isRefreshing}
          title="Refresh dashboard metrics"
        >
          <RefreshCw size={15} className={isRefreshing ? 'spin-anim' : ''} />
          <span>Refresh</span>
        </button>

        {/* Evaluation Benchmarks Button */}
        <button 
          className="btn btn-secondary" 
          onClick={onOpenEvaluation}
          title="View Academic Evaluation Benchmarks"
        >
          <BarChart3 size={16} color="#06b6d4" />
          <span>Evaluation</span>
        </button>

        {/* Live Simulator Button */}
        <button 
          className="btn btn-secondary" 
          onClick={onOpenSimulator}
          title="Test real-time custom telemetry"
        >
          <Activity size={16} color="#a855f7" />
          <span>Live Simulator</span>
        </button>

        <button 
          className="btn btn-secondary" 
          onClick={() => fileInputRef.current?.click()}
          disabled={isUploading}
          title="Upload custom enterprise telemetry dataset (.csv)"
        >
          <Upload size={16} color="#34d399" className={isUploading ? 'spin-anim' : ''} />
          <span>{isUploading ? 'Analyzing Dataset...' : 'Upload Dataset'}</span>
        </button>
        <input 
          type="file" 
          ref={fileInputRef} 
          accept=".csv" 
          style={{ display: 'none' }} 
          onChange={handleFileSelect} 
        />

        {/* Seed Demo Button */}
        <button 
          className="btn btn-demo" 
          onClick={onSeedDemo}
          title="Inject realistic demonstration anomalies for presentation"
        >
          <Sparkles size={16} />
          <span>Demo Data</span>
        </button>

        {/* User Account / Logout Control */}
        {currentUser && (
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            padding: '5px 12px',
            background: 'var(--bg-card-glass)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            fontSize: '0.78rem'
          }}>
            <User size={14} color="var(--accent-primary)" />
            <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{currentUser.email}</span>
            <button 
              onClick={onLogout}
              style={{
                background: 'none',
                border: 'none',
                color: 'var(--sev-crit)',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '4px',
                fontSize: '0.74rem',
                fontWeight: 600,
                padding: '2px 4px',
                borderRadius: '4px',
                marginLeft: '4px'
              }}
              title="Sign Out"
            >
              <LogOut size={13} />
              <span>Logout</span>
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
