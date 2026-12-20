// API Configuration
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
export const API_TIMEOUT = 30000; // 30 seconds

export const API_ENDPOINTS = {
  ask: `${API_BASE_URL}/ask`,
  index: `${API_BASE_URL}/index`,
};
