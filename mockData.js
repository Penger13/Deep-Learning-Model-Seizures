// src/services/mockData.js
export const mockEEGData = {
  channels: ['FP1-F7', 'F7-T7', 'T7-P7', 'P7-O1'],
  // Simulates 4 seconds of data at 128 Hz: 4 * 128 = 512 data points
  samples: Array.from({length: 512}, (_, i) => i * 0.01),
  data: [
    Array.from({length: 512}, () => Math.random() * 100 - 50), // Ch 1
    Array.from({length: 512}, () => Math.random() * 100 - 50), // Ch 2
    // ... add more channels as needed
  ]
};

export const mockAttentionHeatmap = {
  // Attention weights for each time point (0 = low, 1 = high)
  weights: Array.from({length: 512}, () => Math.random())
};

export const mockAlerts = [
  { id: 1, timestamp: "14:32:15", confidence: 0.96, type: "seizure", acknowledged: false },
  { id: 2, timestamp: "14:15:00", confidence: 0.87, type: "possible", acknowledged: true },
];

export const mockPatient = {
  id: 'CHB-MIT-01',
  name: 'John Doe',
  age: 11,
  gender: 'Male',
  weight: 42,
  monitoringActive: true,
  recordingStartTime: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(), // 2 hours ago
  dataset: 'CHB-MIT Scalp EEG',
  channels: 18,
  notes: 'Patient shows focal onset seizures. Last seizure event recorded 48 hours ago.'
};