import React, { useState, useCallback, useMemo } from "react";
import { useDropzone } from "react-dropzone";
import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  BarChart as RechartsBarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
} from "recharts";
import {
  FileUp,
  ShieldCheck,
  AlertTriangle,
  Cpu,
  Workflow,
  Siren,
  User,
  BarChart2,
  LayoutDashboard,
} from "lucide-react";

// NOTE: The separate App.css file has been removed. All styles are now included directly in this file.

// --- Dashboard Page ---
const Dashboard = ({ data }) => {
  const { summaryCards, predictionSummary, anomalyBreakdown } = data;

  const StatCard = ({ title, value, description, Icon, iconClass }) => (
    <div className="stat-card">
      <div className="stat-card-header">
        <h3>{title}</h3>
        <Icon className={`icon ${iconClass}`} />
      </div>
      <p className="stat-card-value">{value.toLocaleString()}</p>
      <p className="stat-card-description">{description}</p>
    </div>
  );

  const PredictionCard = ({ title, value, Icon, iconClass }) => (
    <div className="prediction-card">
      <Icon className={`icon large-icon ${iconClass}`} />
      <div className="prediction-card-info">
        <h3>{title}</h3>
        <p>{value.toLocaleString()}</p>
      </div>
    </div>
  );

  const AnomalyCard = ({ type, value }) => (
    <div className="anomaly-card">
      <p className="anomaly-card-value">{value.toLocaleString()}</p>
      <p className="anomaly-card-type">{type}</p>
    </div>
  );

  return (
    <div className="page-content">
      <header className="page-header">
        <div>
          <h1>Security Dashboard</h1>
          <p>Overview of network threat analytics</p>
        </div>
        <div className="header-actions">
          <div className="status-indicator">
            <span className="status-dot active"></span>
            System Active
          </div>
          <button className="button refresh-button">Refresh Data</button>
        </div>
      </header>

      <main>
        <section className="card-grid four-cols">
          <StatCard
            title="Total Analyzed"
            value={summaryCards.totalAnalyzed}
            description="last 24 hours"
            Icon={BarChart2}
            iconClass="icon-blue"
          />
          <StatCard
            title="Normal Traffic"
            value={summaryCards.normalTraffic}
            description={`${
              summaryCards.totalAnalyzed > 0
                ? (
                    (summaryCards.normalTraffic / summaryCards.totalAnalyzed) *
                    100
                  ).toFixed(0)
                : 0
            }% of total`}
            Icon={ShieldCheck}
            iconClass="icon-green"
          />
          <StatCard
            title="Suspicious"
            value={summaryCards.suspicious}
            description="Requires attention"
            Icon={AlertTriangle}
            iconClass="icon-orange"
          />
          <StatCard
            title="Threats Detected"
            value={summaryCards.threatsDetected}
            description={`${summaryCards.threatRate}% threat rate`}
            Icon={Siren}
            iconClass="icon-red"
          />
        </section>

        <h2 className="section-title">Prediction Summary</h2>
        <section className="card-grid three-cols">
          <PredictionCard
            title="Normal"
            value={predictionSummary.Normal}
            Icon={ShieldCheck}
            iconClass="icon-green"
          />
          <PredictionCard
            title="Suspicious"
            value={predictionSummary.Suspicious}
            Icon={User}
            iconClass="icon-orange"
          />
          <PredictionCard
            title="Anomaly Detected"
            value={predictionSummary["Anomaly Detected"]}
            Icon={AlertTriangle}
            iconClass="icon-red"
          />
        </section>

        <h2 className="section-title">Anomaly Breakdown</h2>
        <section className="card-grid four-cols">
          {Object.entries(anomalyBreakdown).map(([key, value]) => (
            <AnomalyCard key={key} type={key} value={value} />
          ))}
        </section>
      </main>
    </div>
  );
};

// --- Analysis Page ---
const AnalysisPage = ({
  data,
  handleFileUpload,
  isLoading,
  error,
  selectedFile,
  setSelectedFile,
}) => {
  const onDrop = useCallback(
    (acceptedFiles) => {
      setSelectedFile(acceptedFiles[0]);
    },
    [setSelectedFile]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "text/csv": [".csv"] },
  });

  const TrafficDonutChart = () => {
    const chartData = [
      {
        name: "Normal",
        value: data.trafficDistribution.Normal,
        color: "#38a169",
      },
      {
        name: "Suspicious",
        value: data.trafficDistribution.Suspicious,
        color: "#dd6b20",
      },
      {
        name: "Anomaly",
        value: data.trafficDistribution.Anomaly,
        color: "#e53e3e",
      },
    ];

    const total = chartData.reduce((sum, entry) => sum + entry.value, 0);
    if (total === 0) {
      return (
        <div className="chart-placeholder">
          Upload data to see traffic distribution.
        </div>
      );
    }

    return (
      <div className="chart-container">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              dataKey="value"
              nameKey="name"
              cx="50%"
              cy="50%"
              innerRadius={60}
              outerRadius={80}
              fill="#8884d8"
              paddingAngle={5}
            >
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </div>
    );
  };

  const AnomalyBarChart = () => {
    const chartData = Object.entries(data.anomalyTypes).map(
      ([name, value]) => ({ name, value })
    );
    const total = chartData.reduce((sum, entry) => sum + entry.value, 0);
    if (total === 0) {
      return (
        <div className="chart-placeholder">
          Upload data to see anomaly types.
        </div>
      );
    }

    return (
      <div className="chart-container">
        <ResponsiveContainer width="100%" height="100%">
          <RechartsBarChart
            data={chartData}
            margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
          >
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="value" fill="#e53e3e" />
          </RechartsBarChart>
        </ResponsiveContainer>
      </div>
    );
  };

  return (
    <div className="page-content">
      <header className="page-header">
        <div>
          <h1>Traffic Analysis</h1>
          <p>Upload network traffic data for ML-powered threat detection</p>
        </div>
      </header>
      <div className="analysis-grid">
        <div className="uploader-and-charts">
          <div className="card">
            <h2>Upload Network Traffic Data</h2>
            <div
              {...getRootProps({
                className: `dropzone ${isDragActive ? "active" : ""}`,
              })}
            >
              <input {...getInputProps()} />
              <FileUp className="icon large-icon" />
              <p>Drag & drop your CSV file here, or click to browse</p>
            </div>
            {selectedFile && (
              <p className="selected-file">Selected: {selectedFile.name}</p>
            )}
            <div className="upload-actions">
              <p className="upload-info">Supported format: CSV (max 10MB)</p>
              <button
                onClick={handleFileUpload}
                disabled={!selectedFile || isLoading}
                className="button analyze-button"
              >
                {isLoading ? "Analyzing..." : "Analyze Traffic"}
              </button>
            </div>
            {error && <p className="error-message">{error}</p>}
          </div>
          <div className="card-grid two-cols">
            <div className="card">
              <h2>Traffic Distribution</h2>
              <TrafficDonutChart />
            </div>
            <div className="card">
              <h2>Anomaly Types</h2>
              <AnomalyBarChart />
            </div>
          </div>
        </div>

        <div className="system-info">
          <div className="card">
            <h2>System Status</h2>
            <ul className="status-list">
              <li>
                <Cpu className="icon icon-green" /> ML Models{" "}
                <span className="status-badge green">Operational</span>
              </li>
              <li>
                <Workflow className="icon icon-green" /> Data Pipeline{" "}
                <span className="status-badge green">Active</span>
              </li>
              <li>
                <Siren className="icon icon-green" /> Threat Detection{" "}
                <span className="status-badge green">Running</span>
              </li>
              <li>
                <AlertTriangle className="icon icon-orange" /> Alert System{" "}
                <span className="status-badge orange">12 Pending</span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

// --- Sidebar ---
const Sidebar = ({ activePage, setActivePage, threatStatus }) => (
  <aside className="sidebar">
    <div className="sidebar-header">
      <ShieldCheck className="icon logo" />
      <h1>NetShield AI</h1>
    </div>
    <nav className="sidebar-nav">
      <a
        href="#dashboard"
        className={activePage === "dashboard" ? "active" : ""}
        onClick={() => setActivePage("dashboard")}
      >
        <LayoutDashboard className="icon" /> Dashboard
      </a>
      <a
        href="#analysis"
        className={activePage === "analysis" ? "active" : ""}
        onClick={() => setActivePage("analysis")}
      >
        <BarChart2 className="icon" /> Analysis
      </a>
    </nav>
    <div className="sidebar-status">
      <h2>Threat Status</h2>
      <p>
        <span className="status-dot active"></span> System Active
      </p>
      <p>
        <span className="status-dot warning"></span> Alerts:{" "}
        {threatStatus.alerts}
      </p>
      <div className="analyzed-stats">
        <span>Analyzed</span>
        <p>{threatStatus.analyzed}</p>
      </div>
    </div>
    <div className="sidebar-footer">
      <div className="user-profile">
        <div className="avatar">SA</div>
        <div>
          <p>Security Analyst</p>
          <span>ML Operations</span>
        </div>
      </div>
    </div>
  </aside>
);

// --- Main App Component ---
export default function App() {
  const [activePage, setActivePage] = useState("analysis"); // Start on analysis page
  const [selectedFile, setSelectedFile] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const [dashboardData, setDashboardData] = useState({
    summaryCards: {
      totalAnalyzed: 0,
      normalTraffic: 0,
      suspicious: 0,
      threatsDetected: 0,
      threatRate: 0,
    },
    predictionSummary: { Normal: 0, Suspicious: 0, "Anomaly Detected": 0 },
    anomalyBreakdown: { DoS: 0, Probe: 0, R2L: 0, U2R: 0 },
    trafficDistribution: { Normal: 0, Suspicious: 0, Anomaly: 0 },
    anomalyTypes: { DoS: 0, Probe: 0, R2L: 0, U2R: 0 },
  });

  const handleFileUpload = async () => {
    if (!selectedFile) return;
    setIsLoading(true);
    setError(null);
    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const response = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        body: formData,
      });
      if (!response.ok) {
        const errData = await response.json();
        throw new Error(
          errData.error || `HTTP error! status: ${response.status}`
        );
      }
      const result = await response.json();
      if (result.dashboard_data) {
        setDashboardData(result.dashboard_data);
        setActivePage("dashboard"); // Switch to dashboard on success
      } else {
        throw new Error("Invalid data received from server.");
      }
    } catch (err) {
      setError(err.message || "An unexpected error occurred.");
    } finally {
      setIsLoading(false);
    }
  };

  const threatStatus = useMemo(() => {
    const analyzed = dashboardData.summaryCards.totalAnalyzed;
    return {
      alerts: 12,
      analyzed:
        analyzed > 1000000
          ? `${(analyzed / 1000000).toFixed(1)}M`
          : analyzed > 1000
          ? `${(analyzed / 1000).toFixed(1)}K`
          : analyzed.toLocaleString(),
    };
  }, [dashboardData.summaryCards.totalAnalyzed]);

  return (
    <>
      <style>{`
                /* --- Global Styles & Variables --- */
                :root {
                    --dark-bg: #111827;
                    --content-bg: #1a202c;
                    --card-bg: #2d3748;
                    --border-color: #4a5568;
                    --text-primary: #edf2f7;
                    --text-secondary: #a0aec0;
                    --accent-green: #38a169;
                    --accent-red: #e53e3e;
                    --accent-orange: #dd6b20;
                    --accent-blue: #3182ce;
                    --font-family: 'Inter', sans-serif;
                }

                body {
                    margin: 0;
                    font-family: var(--font-family);
                    background-color: var(--dark-bg);
                    color: var(--text-primary);
                    -webkit-font-smoothing: antialiased;
                    -moz-osx-font-smoothing: grayscale;
                }

                .app-container {
                    display: flex;
                    height: 100vh;
                    overflow: hidden;
                }

                .main-content {
                    flex-grow: 1;
                    background-color: var(--content-bg);
                    overflow-y: auto;
                    padding: 2rem;
                }

                /* --- Icons --- */
                .icon {
                    width: 24px;
                    height: 24px;
                    stroke-width: 2;
                }
                .large-icon {
                    width: 40px;
                    height: 40px;
                }
                .icon-blue { color: var(--accent-blue); }
                .icon-green { color: var(--accent-green); }
                .icon-orange { color: var(--accent-orange); }
                .icon-red { color: var(--accent-red); }

                /* --- Sidebar --- */
                .sidebar {
                    width: 280px;
                    background-color: var(--dark-bg);
                    padding: 1.5rem;
                    display: flex;
                    flex-direction: column;
                    border-right: 1px solid var(--border-color);
                }
                .sidebar-header {
                    display: flex;
                    align-items: center;
                    margin-bottom: 2.5rem;
                }
                .sidebar-header .logo {
                    color: var(--accent-green);
                    width: 32px;
                    height: 32px;
                }
                .sidebar-header h1 {
                    font-size: 1.25rem;
                    font-weight: bold;
                    margin: 0 0 0 0.75rem;
                }
                .sidebar-nav {
                    flex-grow: 1;
                }
                .sidebar-nav a {
                    display: flex;
                    align-items: center;
                    padding: 0.75rem 1rem;
                    border-radius: 8px;
                    text-decoration: none;
                    color: var(--text-secondary);
                    margin-bottom: 0.5rem;
                    transition: background-color 0.2s, color 0.2s;
                }
                .sidebar-nav a:hover {
                    background-color: var(--card-bg);
                    color: var(--text-primary);
                }
                .sidebar-nav a.active {
                    background-color: rgba(56, 161, 105, 0.2);
                    color: var(--accent-green);
                    font-weight: 600;
                }
                .sidebar-nav a .icon {
                    margin-right: 0.75rem;
                }

                .sidebar-status {
                    margin-bottom: 2rem;
                }
                .sidebar-status h2 {
                    font-size: 0.75rem;
                    color: var(--text-secondary);
                    text-transform: uppercase;
                    letter-spacing: 0.05em;
                    margin-bottom: 0.75rem;
                }
                .sidebar-status p {
                    margin: 0.5rem 0;
                    display: flex;
                    align-items: center;
                }
                .status-dot {
                    width: 8px;
                    height: 8px;
                    border-radius: 50%;
                    margin-right: 0.75rem;
                }
                .status-dot.active { background-color: var(--accent-green); }
                .status-dot.warning { background-color: var(--accent-orange); }

                .analyzed-stats {
                    margin-top: 1rem;
                }
                .analyzed-stats span {
                    font-size: 0.875rem;
                    color: var(--text-secondary);
                }
                .analyzed-stats p {
                    font-size: 1.75rem;
                    font-weight: 600;
                    color: var(--text-primary);
                    margin: 0;
                }

                .sidebar-footer {
                    border-top: 1px solid var(--border-color);
                    padding-top: 1.5rem;
                }
                .user-profile {
                    display: flex;
                    align-items: center;
                }
                .avatar {
                    width: 40px;
                    height: 40px;
                    border-radius: 50%;
                    background-color: var(--accent-blue);
                    color: white;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-weight: bold;
                    margin-right: 0.75rem;
                }
                .user-profile p { margin: 0; font-weight: 600; }
                .user-profile span { font-size: 0.75rem; color: var(--text-secondary); }

                /* --- Page Content --- */
                .page-content {
                    animation: fadeIn 0.5s ease-in-out;
                }
                @keyframes fadeIn {
                    from { opacity: 0; transform: translateY(10px); }
                    to { opacity: 1; transform: translateY(0); }
                }

                .page-header {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    margin-bottom: 2rem;
                }
                .page-header h1 {
                    font-size: 2rem;
                    font-weight: bold;
                    margin: 0;
                }
                .page-header p {
                    color: var(--text-secondary);
                    margin-top: 0.25rem;
                }
                .header-actions {
                    display: flex;
                    align-items: center;
                    gap: 1rem;
                }
                .status-indicator {
                    display: flex;
                    align-items: center;
                    background-color: rgba(56, 161, 105, 0.1);
                    color: var(--accent-green);
                    padding: 0.5rem 1rem;
                    border-radius: 9999px;
                    font-size: 0.875rem;
                    font-weight: 500;
                }

                /* --- Buttons --- */
                .button {
                    padding: 0.6rem 1.2rem;
                    border: none;
                    border-radius: 8px;
                    font-weight: bold;
                    cursor: pointer;
                    transition: background-color 0.2s;
                }
                .button.refresh-button {
                    background-color: var(--accent-red);
                    color: white;
                }
                .button.refresh-button:hover {
                    background-color: #c53030;
                }
                .button.analyze-button {
                    background-color: var(--accent-green);
                    color: white;
                }
                .button:disabled {
                    background-color: #4a5568;
                    cursor: not-allowed;
                }

                /* --- Cards --- */
                .card-grid {
                    display: grid;
                    gap: 1.5rem;
                    margin-bottom: 2rem;
                }
                .four-cols { grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
                .three-cols { grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); }
                .two-cols { grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); }

                .card {
                    background-color: var(--card-bg);
                    padding: 1.5rem;
                    border-radius: 12px;
                    border: 1px solid var(--border-color);
                }
                .stat-card, .prediction-card, .anomaly-card {
                    background-color: var(--card-bg);
                    padding: 1.5rem;
                    border-radius: 12px;
                    border: 1px solid var(--border-color);
                }
                .stat-card-header {
                    display: flex;
                    justify-content: space-between;
                    align-items: flex-start;
                }
                .stat-card-header h3 {
                    margin: 0;
                    color: var(--text-secondary);
                }
                .stat-card-value {
                    font-size: 2.5rem;
                    font-weight: bold;
                    margin: 0.5rem 0;
                }
                .stat-card-description {
                    font-size: 0.875rem;
                    color: var(--text-secondary);
                    margin: 0;
                }
                .prediction-card {
                    display: flex;
                    align-items: center;
                }
                .prediction-card .icon {
                    margin-right: 1rem;
                }
                .prediction-card h3 {
                    margin: 0;
                    color: var(--text-secondary);
                }
                .prediction-card p {
                    font-size: 2rem;
                    font-weight: bold;
                    margin: 0.25rem 0 0 0;
                }
                .anomaly-card {
                    text-align: center;
                }
                .anomaly-card-value {
                    font-size: 2rem;
                    font-weight: bold;
                    color: var(--accent-red);
                    margin: 0;
                }
                .anomaly-card-type {
                    margin-top: 0.5rem;
                    color: var(--text-secondary);
                }
                .section-title {
                    font-size: 1.25rem;
                    font-weight: 600;
                    margin-top: 2rem;
                    margin-bottom: 1rem;
                }

                /* --- Analysis Page --- */
                .analysis-grid {
                    display: grid;
                    grid-template-columns: 2fr 1fr;
                    gap: 2rem;
                }
                .uploader-and-charts {
                    display: flex;
                    flex-direction: column;
                    gap: 2rem;
                }
                .dropzone {
                    border: 2px dashed var(--border-color);
                    border-radius: 8px;
                    padding: 2.5rem;
                    text-align: center;
                    cursor: pointer;
                    transition: border-color 0.2s, background-color 0.2s;
                    background-color: rgba(0,0,0,0.2);
                }
                .dropzone.active, .dropzone:hover {
                    border-color: var(--accent-blue);
                    background-color: rgba(49, 130, 206, 0.1);
                }
                .dropzone p {
                    margin: 0.5rem 0 0 0;
                    color: var(--text-secondary);
                }
                .selected-file {
                    margin-top: 1rem;
                    color: var(--accent-green);
                    font-weight: 500;
                }
                .upload-actions {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    margin-top: 1rem;
                }
                .upload-info {
                    font-size: 0.75rem;
                    color: var(--text-secondary);
                }
                .error-message {
                    margin-top: 1rem;
                    color: var(--accent-red);
                    text-align: center;
                    font-weight: 500;
                }

                .system-info {
                    display: flex;
                    flex-direction: column;
                    gap: 2rem;
                }

                .status-list {
                    list-style: none;
                    padding: 0;
                    margin: 0;
                    display: flex;
                    flex-direction: column;
                    gap: 1rem;
                }
                .status-list li {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }
                .status-list .icon {
                    margin-right: 0.75rem;
                }
                .status-badge {
                    font-size: 0.75rem;
                    font-weight: 600;
                    padding: 0.25rem 0.5rem;
                    border-radius: 9999px;
                }
                .status-badge.green {
                    background-color: rgba(56, 161, 105, 0.2);
                    color: var(--accent-green);
                }
                .status-badge.orange {
                    background-color: rgba(221, 107, 32, 0.2);
                    color: var(--accent-orange);
                }

                .chart-container {
                    height: 300px;
                    width: 100%;
                }

                .chart-placeholder {
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    height: 100%;
                    color: var(--text-secondary);
                    font-style: italic;
                }


                /* --- Responsive Design --- */
                @media (max-width: 1200px) {
                    .analysis-grid {
                        grid-template-columns: 1fr;
                    }
                }

                @media (max-width: 768px) {
                    .main-content {
                        padding: 1rem;
                    }
                    .page-header {
                        flex-direction: column;
                        align-items: flex-start;
                        gap: 1rem;
                    }
                    .sidebar {
                        display: none; /* Simple hiding for mobile, more complex logic would need JS state */
                    }
                    .card-grid {
                        grid-template-columns: 1fr;
                    }
                }
            `}</style>
      <div className="app-container">
        <Sidebar
          activePage={activePage}
          setActivePage={setActivePage}
          threatStatus={threatStatus}
        />
        <div className="main-content">
          {activePage === "dashboard" && <Dashboard data={dashboardData} />}
          {activePage === "analysis" && (
            <AnalysisPage
              data={dashboardData}
              handleFileUpload={handleFileUpload}
              isLoading={isLoading}
              error={error}
              selectedFile={selectedFile}
              setSelectedFile={setSelectedFile}
            />
          )}
        </div>
      </div>
    </>
  );
}
