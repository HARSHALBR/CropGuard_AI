/**
 * CropGuard AI — API Client
 * Handles all communication with the FastAPI backend.
 */

const API_BASE = '/api';

/**
 * Upload images and run full analysis pipeline.
 * @param {File[]} files - Image files to analyze
 * @param {string} location - City name or coordinates
 * @returns {Promise<object>} Analysis response
 */
export async function analyzeImages(files, location = 'New Delhi') {
  const formData = new FormData();
  files.forEach((file) => formData.append('images', file));
  formData.append('location', location);

  const response = await fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: 'Analysis failed' }));
    throw new Error(error.detail?.error || error.error || `Server error: ${response.status}`);
  }

  return response.json();
}

/**
 * Get image URL for display.
 * @param {string} path - Relative path from API response
 * @returns {string} Full URL
 */
export function getImageUrl(path) {
  if (!path) return '';
  if (path.startsWith('http')) return path;
  return path;
}

/**
 * Health check.
 * @returns {Promise<object>}
 */
export async function healthCheck() {
  const response = await fetch(`${API_BASE}/health`);
  return response.json();
}
