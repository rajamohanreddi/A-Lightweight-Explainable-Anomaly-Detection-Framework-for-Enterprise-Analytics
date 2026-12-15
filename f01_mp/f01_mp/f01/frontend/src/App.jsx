import React, { useState, useEffect, useCallback } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useNavigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import SummaryCards from './components/SummaryCards';
import AnalyticsCharts from './components/AnalyticsCharts';
import AlertsTable from './components/AlertsTable';
import AlertDetailModal from './components/AlertDetailModal';
import RealTimeSimulator from './components/RealTimeSimulator';
import EvaluationModal from './components/EvaluationModal';
import Login from './pages/Login';
import Register from './pages/Register';
import { api, tokenStorage } from './services/api';

function Dashboard({ currentUser, onLogout, showToast }) {
  const [systemStatus, setSystemStatus] = useState(null);
  const [stats, setStats] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [totalAlerts, setTotalAlerts] = useState(0);
  const [page, setPage] = useState(1);
  const pageSize = 20;

  const [filters, setFilters] = useState({
    severity: 'ALL',
    status: 'ALL',
    is_anomaly: null,
    search: ''
  });

  const [selectedAlert, setSelectedAlert] = useState(null);
  const [isSimulatorOpen, setIsSimulatorOpen] = useState(false);
  const [isEvaluationOpen, setIsEvaluationOpen] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const loadData = useCallback(async () => {
    setIsRefreshing(true);
    try {
      const [healthResult, statsResult, alertsResult] = await Promise.allSettled([
        api.getHealth(),
        api.getDashboardStats(),
        api.getAlerts({
          skip: (page - 1) * pageSize,
          limit: pageSize,
          severity: filters.severity,
          status: filters.status,
          is_anomaly: filters.is_anomaly,
          search: filters.search
        })
      ]);

      if (healthResult.status === 'fulfilled') {
        setSystemStatus(healthResult.value);
      } else {
        console.warn("Health check error:", healthResult.reason);
      }

      if (statsResult.status === 'fulfilled') {
        setStats(statsResult.value);
      } else {
        console.warn("Dashboard stats error:", statsResult.reason);
      }

      if (alertsResult.status === 'fulfilled') {
        setAlerts(alertsResult.value.alerts || []);
        setTotalAlerts(alertsResult.value.total || 0);
      } else {
        console.warn("Alerts fetch error:", alertsResult.reason);
      }

      // If all three failed, notify user
      if (healthResult.status === 'rejected' && statsResult.status === 'rejected' && alertsResult.status === 'rejected') {
        showToast('Backend connection unreachable. Please verify server is active.', 'error');
      }
    } catch (err) {
      console.error("Failed to load dashboard telemetry:", err);
    } finally {
      setIsRefreshing(false);
    }
  }, [page, filters, showToast]);

  useEffect(() => {
    loadData();
    // Background polling every 20 seconds
    const interval = setInterval(loadData, 20000);
    return () => clearInterval(interval);
  }, [loadData]);

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
    setPage(1);
  };

  const handleSeedDemo = async () => {
    try {
      const res = await api.seedDemoAnomalies();
      showToast(res.message || 'Demo records successfully generated!', 'success');
      loadData();
    } catch (err) {
      showToast(`Error generating demo data: ${err.message}`, 'error');
    }
  };

  const handleStatusUpdate = async (alertId, newStatus, notes) => {
    try {
      const updated = await api.updateAlertStatus(alertId, newStatus, notes);
      setSelectedAlert(updated);
      showToast(`Alert ${alertId} status changed to ${newStatus}`, 'success');
      loadData();
    } catch (err) {
      showToast(`Failed to update status: ${err.message}`, 'error');
    }
  };

  return (
    <div className="app-container">
      {/* Navigation & Header */}
      <Navbar 
        onOpenSimulator={() => setIsSimulatorOpen(true)}
        onOpenEvaluation={() => setIsEvaluationOpen(true)}
        onSeedDemo={handleSeedDemo}
        onRefresh={loadData}
        isRefreshing={isRefreshing}
        systemStatus={systemStatus}
        onSelectAlert={setSelectedAlert}
        currentUser={currentUser}
        onLogout={onLogout}
        showToast={showToast}
      />

      {/* KPI Cards */}
      <SummaryCards stats={stats} isLoading={isRefreshing} />

      {/* Charts */}
      <AnalyticsCharts stats={stats} isLoading={isRefreshing} />

      {/* Alerts Feed */}
      <AlertsTable 
        alerts={alerts}
        total={totalAlerts}
        page={page}
        pageSize={pageSize}
        onPageChange={setPage}
        filters={filters}
        onFilterChange={handleFilterChange}
        onSelectAlert={setSelectedAlert}
        isLoading={isRefreshing}
      />

      {/* Alert Detail & Explainability Modal */}
      {selectedAlert && (
        <AlertDetailModal 
          alert={selectedAlert}
          onClose={() => setSelectedAlert(null)}
          onStatusUpdate={handleStatusUpdate}
        />
      )}

      {/* Real-Time Live Simulator */}
      {isSimulatorOpen && (
        <RealTimeSimulator 
          onClose={() => setIsSimulatorOpen(false)}
          onRecordAnalyzed={loadData}
        />
      )}

      {/* Academic Evaluation Benchmarks Modal */}
      {isEvaluationOpen && (
        <EvaluationModal 
          onClose={() => setIsEvaluationOpen(false)}
        />
      )}
    </div>
  );
}

function AppContent() {
  const [currentUser, setCurrentUser] = useState(tokenStorage.getUser());
  const [toast, setToast] = useState(null);
  const navigate = useNavigate();

  const showToast = useCallback((message, type = 'success') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  }, []);

  useEffect(() => {
    // Validate stored token
    const token = tokenStorage.get();
    if (token) {
      api.getMe()
        .then(user => {
          setCurrentUser(user);
          tokenStorage.setUser(user);
        })
        .catch(() => {
          tokenStorage.clear();
          setCurrentUser(null);
          navigate('/login');
        });
    }

    const handleExpired = () => {
      setCurrentUser(null);
      navigate('/login');
      showToast('Session expired. Please sign in again.', 'error');
    };

    window.addEventListener('auth:expired', handleExpired);
    return () => window.removeEventListener('auth:expired', handleExpired);
  }, [navigate, showToast]);

  const handleLoginSuccess = (user, token) => {
    setCurrentUser(user);
    showToast(`Welcome, ${user.email}!`, 'success');
    navigate('/');
  };

  const handleRegisterSuccess = (user, token) => {
    setCurrentUser(user);
    showToast(`Account created! Welcome, ${user.email}`, 'success');
    navigate('/');
  };

  const handleLogout = () => {
    api.logout();
    setCurrentUser(null);
    showToast('Signed out successfully.', 'success');
    navigate('/login');
  };

  const isAuthenticated = !!tokenStorage.get();

  return (
    <>
      {/* Toast Notification */}
      {toast && (
        <div style={{
          position: 'fixed',
          bottom: '24px',
          right: '24px',
          background: toast.type === 'error' ? '#ef4444' : '#10b981',
          color: '#ffffff',
          padding: '12px 20px',
          borderRadius: '8px',
          boxShadow: '0 8px 30px rgba(0,0,0,0.5)',
          fontSize: '0.85rem',
          fontWeight: 600,
          zIndex: 2000,
          animation: 'slideUp 0.2s ease-out'
        }}>
          {toast.message}
        </div>
      )}

      <Routes>
        <Route 
          path="/login" 
          element={
            isAuthenticated ? (
              <Navigate to="/" replace />
            ) : (
              <Login 
                onLoginSuccess={handleLoginSuccess}
                onNavigateToRegister={() => navigate('/register')}
              />
            )
          } 
        />
        <Route 
          path="/register" 
          element={
            isAuthenticated ? (
              <Navigate to="/" replace />
            ) : (
              <Register 
                onRegisterSuccess={handleRegisterSuccess}
                onNavigateToLogin={() => navigate('/login')}
              />
            )
          } 
        />
        <Route 
          path="/" 
          element={
            isAuthenticated ? (
              <Dashboard 
                currentUser={currentUser} 
                onLogout={handleLogout} 
                showToast={showToast} 
              />
            ) : (
              <Navigate to="/login" replace />
            )
          } 
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppContent />
    </BrowserRouter>
  );
}
