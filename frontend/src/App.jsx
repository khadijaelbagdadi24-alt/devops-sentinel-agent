import { useState, useEffect } from "react";
import axios from "axios";

const BACKEND_URL = "http://localhost:8000";
const TARGET_APP_URL = "http://localhost:8005";

export default function App() {
  const [logs, setLogs] = useState("Loading logs...");
  const [loading, setLoading] = useState(false);
  const [agentResult, setAgentResult] = useState(null);

  // 1. Kat-jib l-logs mn Backend kol 3 tawani
  const fetchLogs = async () => {
    try {
      const res = await axios.get(`${BACKEND_URL}/logs`);
      setLogs(res.data.logs || "No logs yet.");
    } catch (err) {
      setLogs("Backend offline. Make sure FastAPI is running on port 8000.");
    }
  };

  useEffect(() => {
    fetchLogs();
    const interval = setInterval(fetchLogs, 3000);
    return () => clearInterval(interval);
  }, []);

  // 2. Kat-tiyyeh target-app b l-3ani (ZeroDivisionError)
  const triggerCrash = async () => {
    try {
      await axios.get(`${TARGET_APP_URL}/process-order?items=0`);
      fetchLogs();
    } catch (err) {
      alert("Target App ma-khdamach 3la port 8001!");
    }
  };

  // 3. Kat-lanci l-AI Agent + MCP Server
  const runAIAgent = async () => {
    setLoading(true);
    setAgentResult(null);
    try {
      const res = await axios.post(`${BACKEND_URL}/run-agent`);
      setAgentResult(res.data);
    } catch (err) {
      alert("Error running AI Agent. Check Backend terminal!");
    }
    setLoading(false);
  };

  return (
    <div style={{ backgroundColor: "#0f172a", color: "#f8fafc", minHeight: "100vh", padding: "30px", fontFamily: "sans-serif" }}>
      <div style={{ maxWidth: "900px", margin: "0 auto" }}>
        
        <h1 style={{ fontSize: "28px", marginBottom: "5px" }}>🛡️ DevOps Sentinel — AI Incident Responder</h1>
        <p style={{ color: "#94a3b8", marginBottom: "25px" }}>
          Autonomous AI Agent powered by Custom MCP Server, Gemini AI & FastAPI
        </p>

        {/* Action Buttons */}
        <div style={{ display: "flex", gap: "15px", marginBottom: "25px" }}>
          <button
            onClick={triggerCrash}
            style={{ backgroundColor: "#ef4444", color: "white", padding: "12px 20px", border: "none", borderRadius: "8px", cursor: "pointer", fontWeight: "bold" }}
          >
            💥 1. Simulate App Crash
          </button>

          <button
            onClick={runAIAgent}
            disabled={loading}
            style={{ backgroundColor: loading ? "#475569" : "#10b981", color: "white", padding: "12px 20px", border: "none", borderRadius: "8px", cursor: "pointer", fontWeight: "bold" }}
          >
            {loading ? "🤖 AI Agent Analyzing & Fixing..." : "🤖 2. Run AI Incident Agent"}
          </button>
        </div>

        {/* Live Logs Terminal */}
        <div style={{ marginBottom: "25px" }}>
          <h3 style={{ marginBottom: "10px" }}>📜 Live Service Logs (target-app/app.log)</h3>
          <pre style={{ backgroundColor: "#020617", color: "#38bdf8", padding: "15px", borderRadius: "8px", height: "200px", overflowY: "auto", fontSize: "13px", border: "1px solid #1e293b" }}>
            {logs}
          </pre>
        </div>

        {/* AI Agent Output */}
        {agentResult && (
          <div style={{ backgroundColor: "#1e293b", padding: "20px", borderRadius: "8px", border: "1px solid #10b981" }}>
            <h2 style={{ color: "#10b981", marginTop: 0 }}>✅ Incident Resolved by AI Agent</h2>
            
            {agentResult.status === "healthy" ? (
              <p>{agentResult.message}</p>
            ) : (
              <>
                <p><strong>🔍 Root Cause:</strong> {agentResult.root_cause}</p>
                <p><strong>📌 PR Title:</strong> {agentResult.pr_title}</p>
                <p>
                  <strong>🔗 GitHub Pull Request:</strong>{" "}
                  <a href={agentResult.pr_url.replace("PR Created: ", "")} target="_blank" rel="noreferrer" style={{ color: "#38bdf8" }}>
                    {agentResult.pr_url}
                  </a>
                </p>
                <h4>🛠️ Proposed Code Fix:</h4>
                <pre style={{ backgroundColor: "#020617", color: "#a7f3d0", padding: "15px", borderRadius: "8px", overflowX: "auto", fontSize: "13px" }}>
                  {agentResult.fixed_code}
                </pre>
              </>
            )}
          </div>
        )}

      </div>
    </div>
  );
}