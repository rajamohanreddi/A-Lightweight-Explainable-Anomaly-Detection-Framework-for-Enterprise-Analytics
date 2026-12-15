/**
 * API Client Service
 * ==================
 * Encapsulates all backend REST API calls with JWT Bearer authentication,
 * error handling, response parsing, and configurable base URL.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

export const tokenStorage = {
  get: () => localStorage.getItem('auth_token'),
  set: (token) => localStorage.setItem('auth_token', token),
  remove: () => localStorage.removeItem('auth_token'),
  getUser: () => {
    try {
      const u = localStorage.getItem('auth_user');
      return u ? JSON.parse(u) : null;
    } catch {
      return null;
    }
  },
  setUser: (user) => localStorage.setItem('auth_user', JSON.stringify(user)),
  removeUser: () => localStorage.removeItem('auth_user'),
  clear: () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('auth_user');
  }
};

function getAuthHeaders(headers = {}) {
  const token = tokenStorage.get();
  const authHeaders = { ...headers };
  if (token) {
    authHeaders['Authorization'] = `Bearer ${token}`;
  }
  return authHeaders;
}

async function handleResponse(response) {
  if (!response.ok) {
    let errorDetail = `HTTP Error ${response.status}: ${response.statusText}`;
    try {
      const errJson = await response.json();
      if (errJson && errJson.detail) {
        errorDetail = errJson.detail;
      }
    } catch {
      // Keep default text
    }

    if (response.status === 401) {
      // Clear expired credentials
      tokenStorage.clear();
      window.dispatchEvent(new CustomEvent('auth:expired'));
    }

    throw new Error(errorDetail);
  }
  return await response.json();
}

export const api = {
  // Authentication Endpoints
  async register(email, password) {
    const res = await fetch(`${API_BASE_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    const data = await handleResponse(res);
    if (data.access_token) {
      tokenStorage.set(data.access_token);
      tokenStorage.setUser(data.user);
    }
    return data;
  },

  async login(email, password) {
    const res = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    const data = await handleResponse(res);
    if (data.access_token) {
      tokenStorage.set(data.access_token);
      tokenStorage.setUser(data.user);
    }
    return data;
  },

  async getMe() {
    const res = await fetch(`${API_BASE_URL}/auth/me`, {
      headers: getAuthHeaders()
    });
    return handleResponse(res);
  },

  logout() {
    tokenStorage.clear();
  },

  // System Health (Public)
  async getHealth() {
    const res = await fetch(`${API_BASE_URL}/health`);
    return handleResponse(res);
  },

  // Dashboard Summary & Charts (Protected)
  async getDashboardStats() {
    const res = await fetch(`${API_BASE_URL}/dashboard/stats`, {
      headers: getAuthHeaders()
    });
    return handleResponse(res);
  },

  // Alerts Management (Protected)
  async getAlerts({ skip = 0, limit = 50, severity, status, is_anomaly, search } = {}) {
    const params = new URLSearchParams();
    params.append('skip', skip);
    params.append('limit', limit);
    if (severity && severity !== 'ALL') params.append('severity', severity);
    if (status && status !== 'ALL') params.append('status', status);
    if (is_anomaly !== undefined && is_anomaly !== null) params.append('is_anomaly', is_anomaly);
    if (search) params.append('search', search);

    const res = await fetch(`${API_BASE_URL}/alerts?${params.toString()}`, {
      headers: getAuthHeaders()
    });
    return handleResponse(res);
  },

  async getAlertById(alertId) {
    const res = await fetch(`${API_BASE_URL}/alerts/${alertId}`, {
      headers: getAuthHeaders()
    });
    return handleResponse(res);
  },

  async updateAlertStatus(alertId, newStatus, notes = '') {
    const res = await fetch(`${API_BASE_URL}/alerts/${alertId}/status`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ status: newStatus, notes })
    });
    return handleResponse(res);
  },

  // Real-Time Analysis & Simulation (Protected)
  async analyzeRecord(recordData) {
    const res = await fetch(`${API_BASE_URL}/analyze`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(recordData)
    });
    return handleResponse(res);
  },

  async previewRecord(recordData) {
    const res = await fetch(`${API_BASE_URL}/analyze/preview`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(recordData)
    });
    return handleResponse(res);
  },

  // Custom Dataset Upload (Protected)
  async uploadDataset(file) {
    const formData = new FormData();
    formData.append('file', file);

    const res = await fetch(`${API_BASE_URL}/analysis/upload-dataset`, {
      method: 'POST',
      headers: getAuthHeaders(), // Let browser set multipart/form-data boundary automatically
      body: formData
    });
    return handleResponse(res);
  },

  // Live Demonstration Seeder (Protected)
  async seedDemoAnomalies() {
    const res = await fetch(`${API_BASE_URL}/demo/seed-anomalies`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    return handleResponse(res);
  },

  // Academic Evaluation Benchmarks (Protected)
  async getEvaluationMetrics() {
    const res = await fetch(`${API_BASE_URL}/evaluation`, {
      headers: getAuthHeaders()
    });
    return handleResponse(res);
  }
};
