// src/components/Heatmap.js
import React from 'react';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
} from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip);

const Heatmap = ({ weights }) => {
  // Create labels for each time point (0 to 511)
  const labels = weights.map((_, index) => index);

  const data = {
    labels: labels,
    datasets: [
      {
        label: 'Attention Weight',
        data: weights,
        // Create a color gradient: blue (low) -> yellow -> red (high)
        backgroundColor: weights.map(value => {
          const hue = value * 120; // 0 (blue) to 120 (red) on color wheel
          return `hsl(${hue}, 80%, 50%)`;
        }),
        borderWidth: 0,
      }
    ]
  };

  const options = {
    responsive: true,
    plugins: {
      legend: { display: false },
      title: {
        display: true,
        text: 'Model Attention Heatmap',
        font: { size: 16 }
      }
    },
    scales: {
      x: {
        display: true,
        title: { display: true, text: 'Time Sample' }
      },
      y: {
        display: true,
        beginAtZero: true,
        max: 1.0,
        title: { display: true, text: 'Attention Weight' }
      }
    }
  };

  return <Bar data={data} options={options} />;
};

export default Heatmap;