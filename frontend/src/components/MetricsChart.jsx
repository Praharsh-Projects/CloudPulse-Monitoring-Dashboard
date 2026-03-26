import { Bar } from "react-chartjs-2";
import {
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  BarElement,
  Tooltip
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, BarElement, Legend, Tooltip);

export default function MetricsChart({ items }) {
  const labels = items.map((item) => item.service_name);

  const data = {
    labels,
    datasets: [
      {
        label: "Avg Latency (ms)",
        data: items.map((item) => item.average_latency_ms),
        backgroundColor: "rgba(14, 116, 144, 0.7)"
      },
      {
        label: "Error Rate",
        data: items.map((item) => Number((item.error_rate * 100).toFixed(1))),
        backgroundColor: "rgba(220, 38, 38, 0.7)"
      }
    ]
  };

  const options = {
    responsive: true,
    plugins: {
      legend: { position: "top" }
    },
    scales: {
      y: { beginAtZero: true }
    }
  };

  if (items.length === 0) {
    return <p>No metrics yet. Register a service and collect data.</p>;
  }

  return <Bar data={data} options={options} />;
}
