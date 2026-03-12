// src/App.js
import React, { useState, useEffect, useCallback } from 'react';

// Import components
import PatientInfo from './components/PatientInfo';
import EEGPlot from './components/EEGPlot';
import Heatmap from './components/Heatmap';
import AlertPanel from './components/AlertPanel';

// Import API service
import {
  checkAPIHealth,
  getPatients,
  loadSession,
  getPrediction,
  scanFullRecording,
  exportEEGData,
  exportSessionInfo,
  exportAlerts,
  exportFullReport,
} from './services/api';

// Import styles
import './App.css';

function App() {
  // API and connection state
  const [apiStatus, setApiStatus] = useState('connecting');
  const [patients, setPatients] = useState([]);
  
  // Session state
  const [selectedPatient, setSelectedPatient] = useState('chb01');
  const [selectedFile, setSelectedFile] = useState(0);
  const [sessionInfo, setSessionInfo] = useState(null);
  const [isSessionLoaded, setIsSessionLoaded] = useState(false);
  
  // EEG and prediction state
  const [currentTime, setCurrentTime] = useState(0);
  const [eegData, setEegData] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [attentionWeights, setAttentionWeights] = useState([]);
  const [alerts, setAlerts] = useState([]);
  
  // UI state
  const [isLoading, setIsLoading] = useState(false);
  const [isScanning, setIsScanning] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);

  // Check API health on mount
  useEffect(() => {
    const checkAPI = async () => {
      const health = await checkAPIHealth();
      if (health.status === 'running') {
        setApiStatus('connected');
        // Fetch available patients
        const patientData = await getPatients();
        setPatients(patientData.patients || []);
      } else {
        setApiStatus('error');
      }
    };
    checkAPI();
  }, []);

  // Load session handler
  const handleLoadSession = async () => {
    setIsLoading(true);
    const result = await loadSession(selectedPatient, selectedFile);
    
    if (result.success) {
      setSessionInfo(result);
      setIsSessionLoaded(true);
      setCurrentTime(0);
      setAlerts([]);
      
      // Load first window
      await handleGetPrediction(0);
    } else {
      alert('Failed to load session: ' + result.error);
    }
    setIsLoading(false);
  };

  // Get prediction for current time
  const handleGetPrediction = useCallback(async (time) => {
    const result = await getPrediction(time);
    
    if (result.success) {
      // Update EEG data
      setEegData({
        channels: result.eeg.channels,
        samples: result.eeg.samples,
        data: result.eeg.data,
      });
      
      // Update prediction
      setPrediction(result.prediction);
      
      // Update attention weights
      if (result.prediction.attention_weights) {
        setAttentionWeights(result.prediction.attention_weights);
      }
      
      // Add alert if seizure detected
      if (result.prediction.prediction === 'seizure') {
        const newAlert = {
          id: Date.now(),
          timestamp: new Date().toLocaleTimeString(),
          confidence: result.prediction.confidence,
          type: 'seizure',
          acknowledged: false,
          windowStart: result.window_time.start,
          windowEnd: result.window_time.end,
        };
        setAlerts(prev => [newAlert, ...prev]);
      }
    }
  }, []);

  // Scan full recording
  const handleScanRecording = async () => {
    setIsScanning(true);
    const result = await scanFullRecording();
    
    if (result.success) {
      // Create alerts for all detections
      const newAlerts = result.results
        .filter(r => r.prediction === 'seizure')
        .map((r, idx) => ({
          id: Date.now() + idx,
          timestamp: `${r.start_time.toFixed(1)}s - ${r.end_time.toFixed(1)}s`,
          confidence: r.confidence,
          type: 'seizure',
          acknowledged: false,
          windowStart: r.start_time,
          windowEnd: r.end_time,
        }));
      
      setAlerts(newAlerts);
      
      alert(`Scan complete!\n\nTotal windows: ${result.total_windows}\nSeizures detected: ${result.detections}\nActual seizures in file: ${result.actual_seizures.length > 0 ? result.actual_seizures.map(s => `${s[0]}s-${s[1]}s`).join(', ') : 'None'}`);
    }
    setIsScanning(false);
  };

  // Playback controls
  const handleTimeChange = (newTime) => {
    setCurrentTime(newTime);
    handleGetPrediction(newTime);
  };

  const handleStepForward = () => {
    if (sessionInfo) {
      const newTime = Math.min(currentTime + 4, sessionInfo.duration - 4);
      handleTimeChange(newTime);
    }
  };

  const handleStepBackward = () => {
    const newTime = Math.max(currentTime - 4, 0);
    handleTimeChange(newTime);
  };

  // Auto-play functionality
  useEffect(() => {
    let interval;
    if (isPlaying && sessionInfo) {
      interval = setInterval(() => {
        setCurrentTime(prev => {
          const newTime = prev + 2;
          if (newTime >= sessionInfo.duration - 4) {
            setIsPlaying(false);
            return prev;
          }
          handleGetPrediction(newTime);
          return newTime;
        });
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [isPlaying, sessionInfo, handleGetPrediction]);

  // Export handlers
  const handleExportEEG = async () => {
    const result = await exportEEGData(currentTime);
    if (result.success) {
      console.log('EEG data exported successfully');
    } else {
      alert('Failed to export EEG data: ' + result.error);
    }
  };

  const handleExportSession = async () => {
    const result = await exportSessionInfo();
    if (result.success) {
      console.log('Session info exported successfully');
    } else {
      alert('Failed to export session info: ' + result.error);
    }
  };

  const handleExportAlerts = async () => {
    const result = await exportAlerts(alerts);
    if (result.success) {
      console.log('Alerts exported successfully');
    } else {
      alert('Failed to export alerts: ' + result.error);
    }
  };

  const handleExportReport = async () => {
    const result = await exportFullReport(alerts);
    if (result.success) {
      console.log('Report exported successfully');
    } else {
      alert('Failed to export report: ' + result.error);
    }
  };

  // Create patient object for PatientInfo component
  const patientData = {
    id: selectedPatient.toUpperCase(),
    name: sessionInfo ? sessionInfo.filename : 'Not Loaded',
    age: 'N/A',
    gender: 'N/A',
    weight: 'N/A',
    monitoringActive: isSessionLoaded,
    recordingStartTime: isSessionLoaded ? new Date().toISOString() : null,
    dataset: 'CHB-MIT Scalp EEG',
    channels: sessionInfo ? sessionInfo.n_channels : 0,
    notes: sessionInfo ? `Seizure times: ${sessionInfo.seizure_times.length > 0 ? sessionInfo.seizure_times.map(s => `${s[0]}s-${s[1]}s`).join(', ') : 'None in this file'}` : '',
  };

  return (
    <div className="App">
      {/* Header Section */}
      <header className="app-header">
        <div className="header-content">
          <h1 className="header-title">EEG Seizure Detection Dashboard</h1>
          <p className="header-subtitle">Real-time monitoring with CNN-LSTM-Attention</p>
        </div>
        <div className="header-status">
          <div className="system-status">
            <span className={`status-indicator ${apiStatus === 'connected' ? 'connected' : 'disconnected'}`}></span>
            <span>API: {apiStatus === 'connected' ? 'Connected' : apiStatus === 'connecting' ? 'Connecting...' : 'Disconnected'}</span>
          </div>
          <div className="timestamp">
            Last Update: {new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
          </div>
        </div>
      </header>

      {/* Patient Section (Left Column) */}
      <section className="patient-section">
        {/* Session Loader */}
        <div className="session-loader">
          <h3>📂 Load Session</h3>
          <div className="loader-controls">
            <select 
              value={selectedPatient} 
              onChange={(e) => setSelectedPatient(e.target.value)}
              disabled={isLoading}
            >
              {patients.length > 0 ? (
                patients.map(p => (
                  <option key={p.id} value={p.id}>
                    {p.id} ({p.edf_files} files)
                  </option>
                ))
              ) : (
                <option value="chb01">chb01</option>
              )}
            </select>
            
            <select
              value={selectedFile}
              onChange={(e) => setSelectedFile(parseInt(e.target.value))}
              disabled={isLoading}
            >
              {sessionInfo && sessionInfo.file_list ? (
                sessionInfo.file_list.map((f, idx) => (
                  <option key={idx} value={idx}>{f}</option>
                ))
              ) : (
                <option value={0}>File 0</option>
              )}
            </select>
            
            <button 
              onClick={handleLoadSession} 
              disabled={isLoading || apiStatus !== 'connected'}
              className="load-btn"
            >
              {isLoading ? 'Loading...' : 'Load Session'}
            </button>
          </div>
        </div>

        <PatientInfo patient={patientData} />
      </section>

      {/* Visualization Section (Center Column) */}
      <section className="visualization-section">
        <div className="viz-container">
          <h2 className="viz-title">EEG & Model Analysis</h2>
          
          {/* Playback Controls */}
          {isSessionLoaded && (
            <div className="playback-controls">
              <button onClick={handleStepBackward} disabled={currentTime <= 0}>⏮ -4s</button>
              <button onClick={() => setIsPlaying(!isPlaying)}>
                {isPlaying ? '⏸ Pause' : '▶ Play'}
              </button>
              <button onClick={handleStepForward} disabled={!sessionInfo || currentTime >= sessionInfo.duration - 4}>+4s ⏭</button>
              <button onClick={handleScanRecording} disabled={isScanning} className="scan-btn">
                {isScanning ? '🔍 Scanning...' : '🔍 Scan Full Recording'}
              </button>
              
              {/* Export Buttons */}
              <button onClick={handleExportEEG} className="export-btn" title="Export EEG Window (CSV)">
                📊 EEG
              </button>
              <button onClick={handleExportReport} className="export-btn" title="Export Full Report">
                📄 Report
              </button>
              
              <div className="time-display">
                <span>Time: {currentTime.toFixed(1)}s / {sessionInfo ? sessionInfo.duration.toFixed(1) : 0}s</span>
              </div>
              
              <input
                type="range"
                min={0}
                max={sessionInfo ? sessionInfo.duration - 4 : 100}
                value={currentTime}
                onChange={(e) => handleTimeChange(parseFloat(e.target.value))}
                className="time-slider"
              />
            </div>
          )}
          
          {/* Prediction Display */}
          {prediction && (
            <div className={`prediction-display ${prediction.prediction === 'seizure' ? 'seizure' : 'normal'}`}>
              <span className="prediction-label">
                {prediction.prediction === 'seizure' ? '🚨 SEIZURE DETECTED' : '✅ Normal'}
              </span>
              <span className="prediction-confidence">
                Confidence: {(prediction.confidence * 100).toFixed(1)}%
              </span>
              <span className="prediction-probs">
                (Normal: {(prediction.probabilities.normal * 100).toFixed(1)}% | 
                Seizure: {(prediction.probabilities.seizure * 100).toFixed(1)}%)
              </span>
            </div>
          )}
          
          {/* EEG Plot Card */}
          <div className="viz-card">
            {eegData ? (
              <EEGPlot data={eegData} />
            ) : (
              <div className="placeholder">
                <p>📊 Load a session to view EEG data</p>
              </div>
            )}
          </div>
          
          {/* Attention Heatmap Card */}
          <div className="viz-card">
            {attentionWeights.length > 0 ? (
              <Heatmap weights={attentionWeights} />
            ) : (
              <div className="placeholder">
                <p>🧠 Attention weights will appear here</p>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* Alerts Section (Right Column) */}
      <section className="alerts-section">
        <AlertPanel initialAlerts={alerts} />
      </section>
    </div>
  );
}

export default App;