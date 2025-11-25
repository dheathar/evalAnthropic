import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Don't redirect on /auth/me 401 - let App.js handle it
    if (error.response?.status === 401 && !error.config.url.includes('/auth/me')) {
      // Redirect to login if unauthorized (but not during auth check)
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
