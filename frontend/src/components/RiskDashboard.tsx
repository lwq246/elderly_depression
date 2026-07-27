import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import type { RiskAnalysis, RiskLevel, SessionSummary } from "../types";

interface RiskDashboardProps {
  activeSessionId: string | null;
}

const RISK_LABELS: Record<RiskLevel, string> = {
  low: "Low",
  moderate: "Medium",
  elevated: "High",
};

const PHQ_BAND_LABELS: Record<string, string> = {
  minimal: "Minimal",
  mild: "Mild",
  moderate: "Moderate",
  moderately_severe: "Moderately severe",
  severe: "Severe",
};

const DOMAIN_LABELS: Record<string, string> = {
  emotional: "Emotional",
  behavioural: "Behavioural",
  physical: "Physical",
  elderly_specific: "Elderly-specific",
};

export default function RiskDashboard({ activeSessionId }: RiskDashboardProps) {
  const [sessions, setSessions] = useState<SessionSummary[]>([]);
  const [analysis, setAnalysis] = useState<RiskAnalysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadSessions = useCallback(() => {
    return api
      .listSessions()
      .then(setSessions)
      .catch(() => setError("Could not load sessions. Is the backend running?"));
  }, []);

  useEffect(() => {
    loadSessions();
  }, [loadSessions]);

  const runAnalysis = useCallback(async (sessionId: string) => {
    setLoading(true);
    setError(null);
    try {
      const result = await api.analyseRisk(sessionId);
      setAnalysis(result);
      await loadSessions();
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Risk analysis failed.";
      setError(
        message.includes("LLM") || message.includes("analysis")
          ? `Analysis unavailable: ${message}. Please retry or review the conversation manually.`
          : message,
      );
      setAnalysis(null);
    } finally {
      setLoading(false);
    }
  }, [loadSessions]);

  useEffect(() => {
    if (!activeSessionId) return;
    runAnalysis(activeSessionId);
  }, [activeSessionId, runAnalysis]);

  const viewSession = async (sessionId: string) => {
    setLoading(true);
    setError(null);
    try {
      const result = await api.getRiskAnalysis(sessionId);
      setAnalysis(result);
    } catch {
      await runAnalysis(sessionId);
    } finally {
      setLoading(false);
    }
  };

  const groupedIndicators = analysis
    ? analysis.indicators.reduce<Record<string, typeof analysis.indicators>>((acc, ind) => {
        const key = ind.domain;
        if (!acc[key]) acc[key] = [];
        acc[key].push(ind);
        return acc;
      }, {})
    : {};

  const hasChatSessions = sessions.some((s) => s.turn_count > 0);

  return (
    <div>
      <div className="disclaimer-banner" role="note">
        Caregiver dashboard — depression risk screening only. Not a medical diagnosis.
        Always involve a qualified healthcare professional in care decisions.
      </div>

      {error && <div className="error-msg">{error}</div>}

      <div className="card">
        <h2>Recent sessions</h2>
        {sessions.length === 0 ? (
          <p style={{ color: "var(--color-text-muted)" }}>
            No sessions recorded yet. Start a conversation first, then return here to view the screening report.
          </p>
        ) : (
          <table className="session-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Turns</th>
                <th>Status</th>
                <th>Risk</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {sessions.map((s) => (
                <tr key={s.session_id}>
                  <td>{new Date(s.created_at).toLocaleString()}</td>
                  <td>{s.turn_count}</td>
                  <td>{s.has_analysis ? "Analysed" : "Pending"}</td>
                  <td>
                    {s.risk_level ? (
                      <span className={`risk-badge ${s.risk_level}`}>
                        {RISK_LABELS[s.risk_level]}
                      </span>
                    ) : (
                      "—"
                    )}
                  </td>
                  <td>
                    {s.has_analysis ? (
                      <button className="session-link" onClick={() => viewSession(s.session_id)}>
                        View report
                      </button>
                    ) : s.turn_count > 0 ? (
                      <button className="session-link" onClick={() => runAnalysis(s.session_id)}>
                        Run analysis
                      </button>
                    ) : null}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {!loading && !analysis && hasChatSessions && (
        <p style={{ color: "var(--color-text-muted)", textAlign: "center" }}>
          Select <strong>Run analysis</strong> on a session above, or use{" "}
          <strong>Generate screening report</strong> from the Conversation tab.
        </p>
      )}

      {loading && <div className="loading">Analysing conversation…</div>}

      {analysis && !loading && (
        <div className="card">
          <div style={{ display: "flex", alignItems: "center", gap: "1rem", marginBottom: "1rem", flexWrap: "wrap" }}>
            <h2 style={{ margin: 0 }}>Screening report</h2>
            <span className={`risk-badge ${analysis.risk_level}`}>
              {RISK_LABELS[analysis.risk_level]}
            </span>
          </div>

          <div className="instrument-summary">
            <div className="instrument-row">
              <span className={analysis.screening.gds15_screen_positive ? "instrument-flag" : ""}>
                GDS estimate: {analysis.screening.gds15_total}/15
                {analysis.screening.gds15_screen_positive ? " (screen-positive)" : ""}
              </span>
              <span className={analysis.screening.phq9_screen_positive ? "instrument-flag" : ""}>
                PHQ estimate: {analysis.screening.phq9_total}/27 —{" "}
                {PHQ_BAND_LABELS[analysis.screening.phq9_severity_band]}
                {analysis.screening.phq9_screen_positive ? " (screen-positive)" : ""}
              </span>
            </div>
            {analysis.screening.suicide_risk_flag && (
              <span className="risk-badge elevated">Suicide item positive — urgent review</span>
            )}
            <p className="instrument-note">
              Conversation-based estimate ({analysis.screening.items_with_evidence} items with
              evidence, {analysis.screening.estimate_confidence} confidence) — not a formally
              administered GDS/PHQ test.
            </p>
          </div>

          <p style={{ fontSize: "1.15rem" }}>{analysis.explanation}</p>

          <h3>Primary recommendation</h3>
          <p>{analysis.recommendation}</p>

          {Object.entries(groupedIndicators).map(([domain, indicators]) => (
            <div key={domain}>
              <h3>{DOMAIN_LABELS[domain] ?? domain} indicators</h3>
              <ul className="indicator-list">
                {indicators.map((ind, i) => (
                  <li
                    key={i}
                    className={`indicator-item severity-${ind.present ? ind.severity : "none"}`}
                  >
                    <div className="indicator-category">
                      {ind.indicator}
                      {!ind.present && (
                        <span style={{ fontWeight: 400, color: "var(--color-text-muted)" }}>
                          {" "}
                          — not observed
                        </span>
                      )}
                    </div>
                    <div>{ind.observation}</div>
                    {ind.present && (
                      <div style={{ fontSize: "0.9rem", color: "var(--color-text-muted)", marginTop: "0.25rem" }}>
                        Severity: {ind.severity}
                      </div>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          ))}

          <h3>Recommended actions</h3>
          <ul className="actions-list">
            {analysis.recommended_actions.map((action, i) => (
              <li key={i}>{action}</li>
            ))}
          </ul>

          <p style={{ marginTop: "1.5rem", fontSize: "0.95rem", color: "var(--color-text-muted)" }}>
            {analysis.disclaimer}
          </p>
        </div>
      )}
    </div>
  );
}
