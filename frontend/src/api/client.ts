import type {
  ConversationStart,
  ConversationTurn,
  LocaleOption,
  RiskAnalysis,
  SessionSummary,
  TopicCoverage,
} from "../types";

const API_BASE = "";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, options);
  if (!response.ok) {
    const text = await response.text();
    let message = text || `Request failed: ${response.status}`;
    try {
      const body = JSON.parse(text) as { detail?: unknown };
      if (typeof body.detail === "string") {
        message = body.detail;
      }
    } catch {
      // keep message as raw text
    }
    throw new Error(message);
  }
  return response.json() as Promise<T>;
}

export const api = {
  listLocales: () => request<LocaleOption[]>("/api/v1/locales"),

  startConversation: (locale = "en-AU") =>
    request<ConversationStart>("/api/v1/conversation/start", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ locale }),
    }),

  sendMessage: (sessionId: string, message: string) =>
    request<ConversationTurn>("/api/v1/conversation/turn", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message }),
    }),

  transcribeAudio: async (blob: Blob) => {
    const formData = new FormData();
    formData.append("audio", blob, "recording.webm");
    return request<{
      transcript: string;
      language: string;
      confidence: string;
      text: string;
    }>("/api/v1/speech/transcribe", { method: "POST", body: formData });
  },

  analyseRisk: (sessionId: string) =>
    request<RiskAnalysis>("/api/v1/risk/analyse", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId }),
    }),

  getRiskAnalysis: (sessionId: string) =>
    request<RiskAnalysis>(`/api/v1/risk/${sessionId}`),

  listSessions: () => request<SessionSummary[]>("/api/v1/sessions"),

  getConversationHistory: (sessionId: string) =>
    request<{
      session_id: string;
      messages: { role: string; content: string }[];
      turn_count: number;
      topic_coverage: TopicCoverage[];
      ready_for_analysis: boolean;
    }>(`/api/v1/conversation/${sessionId}`),
};
