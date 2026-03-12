// src/components/EEGPlot.js
import React from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const EEGPlot = ({ data }) => {
  // This transforms your mock data into the format Chart.js needs
  const chartData = {
    labels: data.samples,
    datasets: data.channels.map((channel, idx) => ({
      label: channel,
      data: data.data[idx],
      borderColor: `hsl(${idx * 90}, 70%, 50%)`, // Different color per channel
      tension: 0.1
    }))
  };

  const options = {
    responsive: true,
    plugins: {
      legend: { position: 'top' },
      title: { display: true, text: 'Multi-channel EEG' }
    },
    scales: {
      x: { title: { display: true, text: 'Time (samples)' } },
      y: { title: { display: true, text: 'Amplitude (µV)' } }
    }
  };

  return <Line data={chartData} options={options} />;
};

export default EEGPlot;