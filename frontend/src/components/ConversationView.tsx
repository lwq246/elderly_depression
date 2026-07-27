import { useEffect, useRef, useState } from "react";
import { api } from "../api/client";
import type { ChatMessage } from "../types";
import VoiceInput from "./VoiceInput";

interface ConversationViewProps {
  locale: string;
  onAnalysisReady: (sessionId: string) => void;
}

export default function ConversationView({ locale, onAnalysisReady }: ConversationViewProps) {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [disclaimer, setDisclaimer] = useState("");
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [readyForAnalysis, setReadyForAnalysis] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    api
      .startConversation(locale)
      .then((data) => {
        setSessionId(data.session_id);
        sessionStorage.setItem("wellbeing_session_id", data.session_id);
        setDisclaimer(data.disclaimer);
        setMessages([{ role: "assistant", content: data.greeting }]);
      })
      .catch(() => setError("Could not start conversation. Is the backend running?"))
      .finally(() => setLoading(false));
  }, [locale]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async (text: string) => {
    if (!sessionId || !text.trim() || sending) return;

    const userText = text.trim();
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: userText }]);
    setSending(true);
    setError(null);

    try {
      const turn = await api.sendMessage(sessionId, userText);
      setMessages((prev) => [...prev, { role: "assistant", content: turn.reply }]);
      setReadyForAnalysis(turn.ready_for_analysis);
    } catch {
      setError("Failed to send message. Please try again.");
    } finally {
      setSending(false);
    }
  };

  const handleAnalyse = () => {
    if (sessionId) onAnalysisReady(sessionId);
  };

  if (loading) return <div className="loading">Starting conversation…</div>;

  return (
    <div>
      <div className="disclaimer-banner" role="note">
        {disclaimer}
      </div>

      {error && <div className="error-msg">{error}</div>}

      <div className="card">
        <div className="chat-messages" aria-live="polite">
          {messages.map((msg, i) => (
            <div key={i} className={`chat-bubble ${msg.role}`}>
              {msg.content}
            </div>
          ))}
          <div ref={chatEndRef} />
        </div>

        <div className="chat-input-area">
          <div className="chat-input-row">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your response here…"
              rows={2}
              disabled={sending}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  sendMessage(input);
                }
              }}
              aria-label="Your message"
            />
            <button
              className="btn-primary"
              onClick={() => sendMessage(input)}
              disabled={sending || !input.trim()}
            >
              Send
            </button>
          </div>

          <VoiceInput
            onTranscription={(text) => {
              if (text) {
                setInput(text);
                sendMessage(text);
              }
            }}
            disabled={sending}
          />
        </div>

        {readyForAnalysis && (
          <div style={{ marginTop: "1.5rem", textAlign: "center" }}>
            <p style={{ marginBottom: "1rem", color: "var(--color-text-muted)" }}>
              Thank you for sharing. When you're ready, a caregiver can review your wellbeing screening.
            </p>
            <button className="btn-secondary" onClick={handleAnalyse}>
              Generate screening report for caregiver
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
