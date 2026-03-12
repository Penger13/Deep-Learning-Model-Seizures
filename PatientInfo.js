// src/components/PatientInfo.js
import React, { useState } from 'react';
import './PatientInfo.css';

const PatientInfo = ({ patient }) => {
  // State for interactive elements
  const [isMonitoring, setIsMonitoring] = useState(patient.monitoringActive);
  const [clinicalNotes, setClinicalNotes] = useState(patient.notes || '');
  const [isEditingNotes, setIsEditingNotes] = useState(false);

  // Toggle monitoring status
  const handleMonitoringToggle = () => {
    const newStatus = !isMonitoring;
    setIsMonitoring(newStatus);
    console.log(`Monitoring ${newStatus ? 'started' : 'paused'} for ${patient.id}`);
  };

  // Handle notes submission
  const handleSaveNotes = () => {
    setIsEditingNotes(false);
    console.log('Notes saved:', clinicalNotes);
  };

  // Export session data
  const handleExportSession = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/export/report', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ alerts: [] }),
      });
      
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = 'session_report.json';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
        console.log('Session data exported!');
      } else {
        alert('Failed to export session data. Make sure a session is loaded.');
      }
    } catch (error) {
      alert('Export failed: ' + error.message);
    }
  };

  // Calculate recording duration
  const getRecordingDuration = () => {
    if (!patient.recordingStartTime) return 'Not started';
    
    const start = new Date(patient.recordingStartTime);
    const now = new Date();
    const diffMs = now - start;
    const diffHrs = Math.floor(diffMs / (1000 * 60 * 60));
    const diffMins = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60));
    
    return `${diffHrs}h ${diffMins}m`;
  };

  return (
    <div className="patient-info-card">
      {/* Header with patient ID and status */}
      <div className="patient-header">
        <h2 className="patient-id">{patient.id}</h2>
        <div className={`status-indicator ${isMonitoring ? 'monitoring' : 'paused'}`}>
          <span className="status-dot"></span>
          {isMonitoring ? 'LIVE MONITORING' : 'PAUSED'}
        </div>
      </div>

      {/* Patient Demographics */}
      <div className="patient-demographics">
        <div className="demographic-item">
          <span className="label">Name:</span>
          <span className="value">{patient.name}</span>
        </div>
        <div className="demographic-item">
          <span className="label">Age:</span>
          <span className="value">{patient.age} years</span>
        </div>
        <div className="demographic-item">
          <span className="label">Gender:</span>
          <span className="value">{patient.gender}</span>
        </div>
        <div className="demographic-item">
          <span className="label">Weight:</span>
          <span className="value">{patient.weight} kg</span>
        </div>
      </div>

      {/* Monitoring Information */}
      <div className="monitoring-info">
        <h3>Session Information</h3>
        <div className="info-grid">
          <div className="info-item">
            <span className="info-label">Recording Started:</span>
            <span className="info-value">
              {patient.recordingStartTime 
                ? new Date(patient.recordingStartTime).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
                : '--:--'}
            </span>
          </div>
          <div className="info-item">
            <span className="info-label">Duration:</span>
            <span className="info-value">{getRecordingDuration()}</span>
          </div>
          <div className="info-item">
            <span className="info-label">Dataset:</span>
            <span className="info-value dataset-badge">{patient.dataset}</span>
          </div>
          <div className="info-item">
            <span className="info-label">Channels:</span>
            <span className="info-value">{patient.channels || '18'}</span>
          </div>
        </div>
      </div>

      {/* Controls Section */}
      <div className="patient-controls">
        <button 
          className={`monitoring-toggle ${isMonitoring ? 'active' : 'paused'}`}
          onClick={handleMonitoringToggle}
        >
          <span className="toggle-icon">
            {isMonitoring ? '⏸️' : '▶️'}
          </span>
          {isMonitoring ? 'Pause Monitoring' : 'Resume Monitoring'}
        </button>

        <button className="export-btn" onClick={handleExportSession}>
          <span className="btn-icon">📥</span>
          Export Session Data
        </button>
      </div>

      {/* Clinical Notes Section */}
      <div className="clinical-notes">
        <h3>Clinical Notes</h3>
        {isEditingNotes ? (
          <div className="notes-editor">
            <textarea
              value={clinicalNotes}
              onChange={(e) => setClinicalNotes(e.target.value)}
              placeholder="Enter clinical observations..."
              rows="3"
            />
            <div className="notes-actions">
              <button className="save-btn" onClick={handleSaveNotes}>
                Save Notes
              </button>
              <button className="cancel-btn" onClick={() => setIsEditingNotes(false)}>
                Cancel
              </button>
            </div>
          </div>
        ) : (
          <div className="notes-display">
            <p className="notes-content">
              {clinicalNotes || 'No notes recorded. Click "Add Notes" to document observations.'}
            </p>
            <button 
              className="edit-notes-btn"
              onClick={() => setIsEditingNotes(true)}
            >
              <span className="btn-icon">📝</span>
              {clinicalNotes ? 'Edit Notes' : 'Add Notes'}
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default PatientInfo;