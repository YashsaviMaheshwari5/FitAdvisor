/**
 * API configuration helper.
 * Reads backend URL from Vercel/Vite environment variables (VITE_API_URL).
 * Defaults to empty string in local development to use Vite's proxy.
 */
export const API_BASE_URL = import.meta.env.VITE_API_URL
  ? import.meta.env.VITE_API_URL.replace(/\/+$/, '')
  : '';

export const apiUrl = (endpoint) => {
  const cleanEndpoint = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
  return `${API_BASE_URL}${cleanEndpoint}`;
};
