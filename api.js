/**
 * API service for communicating with Flask backend
 */

const API_BASE_URL = 'http://localhost:5000';

/**
 * Health check
 */
export const checkAPIHealth = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/`);
    return await response.json();
  } catch (error) {
    console.error('API Health Check Failed:', error);
    return { status: 'error', message: error.message };
  }
};

/**
 * Get list of available patients
 */
export const getPatients = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/patients`);
    return await response.json();
  } catch (error) {
    console.error('Failed to fetch patients:', error);
    return { patients: [], count: 0 };
  }
};

/**
 * Load a patient session
 */
export const loadSession = async (patientId, fileIndex = 0) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/session/load`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        patient_id: patientId,
        file_index: fileIndex,
      }),
    });
    return await response.json();
  } catch (error) {
    console.error('Failed to load session:', error);
    return { success: false, error: error.message };
  }
};

/**
 * Get current session info
 */
export const getSessionInfo = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/session/info`);
    return await response.json();
  } catch (error) {
    console.error('Failed to get session info:', error);
    return { loaded: false };
  }
};

/**
 * Get EEG window data
 */
export const getEEGWindow = async (time = 0, channels = 4) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/eeg/window?time=${time}&channels=${channels}`
    );
    return await response.json();
  } catch (error) {
    console.error('Failed to fetch EEG window:', error);
    return { success: false, error: error.message };
  }
};

/**
 * Get prediction for a specific time window
 */
export const getPrediction = async (time = 0) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/predict/window?time=${time}`
    );
    return await response.json();
  } catch (error) {
    console.error('Failed to get prediction:', error);
    return { success: false, error: error.message };
  }
};

/**
 * Scan full recording for seizures
 */
export const scanFullRecording = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/scan/full`);
    return await response.json();
  } catch (error) {
    console.error('Failed to scan recording:', error);
    return { success: false, error: error.message };
  }
};

/**
 * Export EEG window data as CSV
 */
export const exportEEGData = async (time = 0) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/export/eeg?time=${time}`
    );
    
    if (response.ok) {
      const blob = await response.blob();
      downloadFile(blob, `eeg_window_${time}s.csv`);
      return { success: true };
    } else {
      return { success: false, error: 'Export failed' };
    }
  } catch (error) {
    console.error('Failed to export EEG:', error);
    return { success: false, error: error.message };
  }
};

/**
 * Export session info as JSON
 */
export const exportSessionInfo = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/export/session`);
    
    if (response.ok) {
      const blob = await response.blob();
      downloadFile(blob, 'session_info.json');
      return { success: true };
    } else {
      return { success: false, error: 'Export failed' };
    }
  } catch (error) {
    console.error('Failed to export session:', error);
    return { success: false, error: error.message };
  }
};

/**
 * Export alerts as JSON
 */
export const exportAlerts = async (alerts) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/export/alerts`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ alerts }),
    });
    
    if (response.ok) {
      const blob = await response.blob();
      downloadFile(blob, 'seizure_alerts.json');
      return { success: true };
    } else {
      return { success: false, error: 'Export failed' };
    }
  } catch (error) {
    console.error('Failed to export alerts:', error);
    return { success: false, error: error.message };
  }
};

/**
 * Export full report as JSON
 */
export const exportFullReport = async (alerts) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/export/report`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ alerts }),
    });
    
    if (response.ok) {
      const blob = await response.blob();
      downloadFile(blob, 'seizure_detection_report.json');
      return { success: true };
    } else {
      return { success: false, error: 'Export failed' };
    }
  } catch (error) {
    console.error('Failed to export report:', error);
    return { success: false, error: error.message };
  }
};

/**
 * Helper function to trigger file download
 */
const downloadFile = (blob, filename) => {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
};