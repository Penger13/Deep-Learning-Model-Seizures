// src/components/AlertPanel.js
import React, { useState } from 'react';
import './AlertPanel.css'; // We'll create this for styling

const AlertPanel = ({ initialAlerts }) => {
  // State to manage our list of alerts
  const [alerts, setAlerts] = useState(initialAlerts);

  // Function to handle acknowledging an alert by its id
  const handleAcknowledge = (id) => {
    setAlerts(currentAlerts =>
      currentAlerts.map(alert =>
        alert.id === id ? { ...alert, acknowledged: true } : alert
      )
    );
  };

  // Function to get appropriate styling and icon for an alert type
  const getAlertConfig = (type) => {
    switch(type.toLowerCase()) {
      case 'seizure':
        return { className: 'alert-seizure', icon: '🚨', label: 'SEIZURE DETECTED' };
      case 'possible':
        return { className: 'alert-possible', icon: '⚠️', label: 'POSSIBLE SEIZURE' };
      default:
        return { className: 'alert-other', icon: 'ℹ️', label: 'EVENT' };
    }
  };

  // Separate acknowledged and active alerts for display
  const activeAlerts = alerts.filter(alert => !alert.acknowledged);
  const acknowledgedAlerts = alerts.filter(alert => alert.acknowledged);

  return (
    <div className="alert-panel">
      <h2 className="panel-title">Clinical Alerts</h2>
      
      {/* Active Alerts Section */}
      <div className="alerts-section">
        <h3>Active ({activeAlerts.length})</h3>
        {activeAlerts.length === 0 ? (
          <p className="no-alerts">No active alerts. Monitoring...</p>
        ) : (
          <ul className="alerts-list active-list">
            {activeAlerts.map(alert => {
              const config = getAlertConfig(alert.type);
              return (
                <li key={alert.id} className={`alert-item ${config.className}`}>
                  <div className="alert-header">
                    <span className="alert-icon">{config.icon}</span>
                    <span className="alert-type">{config.label}</span>
                    <span className="alert-time">{alert.timestamp}</span>
                  </div>
                  <div className="alert-details">
                    <span className="alert-confidence">
                      Confidence: <strong>{(alert.confidence * 100).toFixed(1)}%</strong>
                    </span>
                    <button 
                      className="acknowledge-btn"
                      onClick={() => handleAcknowledge(alert.id)}
                    >
                      Acknowledge
                    </button>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </div>

      {/* Acknowledged Alerts Section (Collapsible) */}
      {acknowledgedAlerts.length > 0 && (
        <div className="alerts-section acknowledged-section">
          <h3>Acknowledged ({acknowledgedAlerts.length})</h3>
          <ul className="alerts-list acknowledged-list">
            {acknowledgedAlerts.map(alert => {
              const config = getAlertConfig(alert.type);
              return (
                <li key={alert.id} className={`alert-item ${config.className} acknowledged`}>
                  <div className="alert-header">
                    <span className="alert-icon">{config.icon}</span>
                    <span className="alert-type">{config.label}</span>
                    <span className="alert-time">{alert.timestamp}</span>
                    <span className="acknowledged-badge">✓ Acknowledged</span>
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      )}
    </div>
  );
};

export default AlertPanel;