import { useState } from "react";
import ConversationView from "./components/ConversationView";
import LocaleSelector, { getStoredLocale } from "./components/LocaleSelector";
import RiskDashboard from "./components/RiskDashboard";
import VoiceMode from "./components/VoiceMode";

type View = "conversation" | "voice" | "dashboard";

export default function App() {
  const [view, setView] = useState<View>("conversation");
  const [locale, setLocale] = useState(getStoredLocale);
  const [analysisSessionId, setAnalysisSessionId] = useState<string | null>(
    () => sessionStorage.getItem("wellbeing_session_id")
  );

  const handleAnalysisReady = (sessionId: string) => {
    setAnalysisSessionId(sessionId);
    sessionStorage.setItem("wellbeing_session_id", sessionId);
    setView("dashboard");
  };

  const openDashboard = () => {
    const stored = sessionStorage.getItem("wellbeing_session_id");
    if (stored) setAnalysisSessionId(stored);
    setView("dashboard");
  };

  return (
    <>
      <header className="app-header">
        <h1>Wellbeing Conversation</h1>
        <div className="app-header-actions">
          <LocaleSelector value={locale} onChange={setLocale} />
          <nav className="app-nav" aria-label="Main navigation">
            <button
              className={`nav-btn ${view === "conversation" ? "active" : ""}`}
              onClick={() => setView("conversation")}
            >
              Conversation
            </button>
            <button
              className={`nav-btn ${view === "voice" ? "active" : ""}`}
              onClick={() => setView("voice")}
            >
              Voice assistant
            </button>
            <button
              className={`nav-btn ${view === "dashboard" ? "active" : ""}`}
              onClick={openDashboard}
            >
              Caregiver dashboard
            </button>
          </nav>
        </div>
      </header>

      <main className="app-main">
        {view === "conversation" && (
          <ConversationView key={locale} locale={locale} onAnalysisReady={handleAnalysisReady} />
        )}
        {view === "voice" && (
          <VoiceMode key={locale} locale={locale} onAnalysisReady={handleAnalysisReady} />
        )}
        {view === "dashboard" && (
          <RiskDashboard activeSessionId={analysisSessionId} />
        )}
      </main>
    </>
  );
}
