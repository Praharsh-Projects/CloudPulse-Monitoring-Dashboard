import { useMemo, useState } from "react";
import MetricsChart from "./components/MetricsChart";

const apiBase = import.meta.env.VITE_API_BASE_URL || "http://localhost:8001";

export default function App() {
  const [name, setName] = useState("");
  const [url, setUrl] = useState("");
  const [dashboard, setDashboard] = useState([]);
  const [alerts, setAlerts] = useState([]);

  const canSubmit = useMemo(() => name.trim().length > 1 && url.trim().startsWith("http"), [name, url]);

  const refresh = async () => {
    const [dashboardRes, alertsRes] = await Promise.all([
      fetch(`${apiBase}/dashboard`),
      fetch(`${apiBase}/alerts`)
    ]);
    const dashboardJson = await dashboardRes.json();
    const alertsJson = await alertsRes.json();
    setDashboard(dashboardJson.items || []);
    setAlerts(alertsJson || []);
  };

  const registerService = async (event) => {
    event.preventDefault();
    if (!canSubmit) return;

    await fetch(`${apiBase}/services`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name,
        url,
        latency_threshold_ms: 200,
        error_rate_threshold: 0.2
      })
    });

    setName("");
    setUrl("");
    await refresh();
  };

  const collect = async () => {
    await fetch(`${apiBase}/collect`, { method: "POST" });
    await refresh();
  };

  return (
    <main className="container">
      <header>
        <h1>CloudPulse</h1>
        <p>Cloud-native service monitoring dashboard with latency and error-rate alerting.</p>
      </header>

      <section className="panel">
        <form className="service-form" onSubmit={registerService}>
          <input placeholder="Service name" value={name} onChange={(event) => setName(event.target.value)} />
          <input placeholder="https://api.example.com/health" value={url} onChange={(event) => setUrl(event.target.value)} />
          <button type="submit" disabled={!canSubmit}>Register</button>
          <button type="button" onClick={collect}>Collect Now</button>
          <button type="button" onClick={refresh}>Refresh</button>
        </form>
      </section>

      <section className="panel">
        <h2>Service Metrics</h2>
        <MetricsChart items={dashboard} />
      </section>

      <section className="panel">
        <h2>Alert History</h2>
        <ul className="alerts">
          {alerts.length === 0 ? <li>No alerts yet.</li> : null}
          {alerts.slice(0, 10).map((alert, index) => (
            <li key={`${alert.service_id}-${index}`}>
              Service {alert.service_id}: {alert.message} ({alert.trigger_value})
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
