import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const fetchHealth = async () => {
  const { data } = await api.get('/health');
  return data;
};

export const fetchStats = async () => {
  const { data } = await api.get('/stats');
  return data;
};

export const fetchTrends = async () => {
  const { data } = await api.get('/trends');
  return data;
};

export const fetchEvents = async (params = {}) => {
  const cleanParams = Object.fromEntries(
    Object.entries(params).filter(([, v]) => v !== '' && v !== null && v !== undefined)
  );
  const { data } = await api.get('/events', { params: cleanParams });
  return data;
};

export const fetchSuspiciousIPs = async () => {
  const { data } = await api.get('/suspicious-ips');
  return data;
};

export const fetchIPActivity = async (ipAddress) => {
  const { data } = await api.get(`/ip/${encodeURIComponent(ipAddress)}`);
  return data;
};

export const simulateSingleLogin = async (payload) => {
  const { data } = await api.post('/simulate', payload);
  return data;
};

export const simulateRepeatedLogin = async (payload) => {
  const { data } = await api.post('/simulate/repeated', payload);
  return data;
};

export const generateSampleAttacks = async (count = 25) => {
  const { data } = await api.post('/simulate/sample', { count });
  return data;
};

export default api;
