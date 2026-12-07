import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || (import.meta.env.DEV ? '/api' : 'https://thinkesports.onrender.com/api');

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: { "Content-Type": "application/json" },
});

/**
 * JWT Bearer token interceptor.
 * Reads token from localStorage (key: 'player_token') and attaches as Authorization header.
 */
client.interceptors.request.use((config) => {
  const token = localStorage.getItem("player_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      error.friendlyMessage = error.response.data?.error || (error.response.data?.errors || [])[0] || "Something went wrong.";
    } else {
      error.friendlyMessage = "Network error. Please check your connection.";
    }
    // Auto-logout on 401
    if (error.response?.status === 401) {
      localStorage.removeItem("player_token");
      localStorage.removeItem("player_data");
      window.location.href = "/enter";
    }
    return Promise.reject(error);
  }
);

export default client;