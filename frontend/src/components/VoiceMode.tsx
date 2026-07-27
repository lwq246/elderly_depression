import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../api/client";
import { recordUntilSilence } from "../utils/audioRecorder";
import {
  containsStopPhrase,
  speak,
  stopSpeaking,
} from "../utils/speech";
import { useWakeWordListener } from "../hooks/useWakeWordListener";

type VoiceState =
  | "waiting_wake"
  | "starting"
  | "speaking"
  | "listening"
  | "processing"
  | "error";

interface VoiceModeProps {
  locale: string;
  onAnalysisReady?: (sessionId: string) => void;
}

const STATE_LABELS: Record<VoiceState, string> = {
  waiting_wake: 'Say "Hi Whisper" or "Hello Whisper" to begin',
  starting: "Starting conversation…",
  speaking: "Speaking…",
  listening: "Listening…",
  processing: "Thinking…",
  error: "Something went wrong",
};

export default function VoiceMode({ locale, onAnalysisReady }: VoiceModeProps) {
  const [state, setState] = useState<VoiceState>("waiting_wake");
  const [caption, setCaption] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [readyForAnalysis, setReadyForAnalysis] = useState(false);
  const sessionIdRef = useRef<string | null>(null);
  const activeRef = useRef(false);

  const returnToWake = useCallback(() => {
    activeRef.current = false;
    stopSpeaking();
    sessionIdRef.current = null;
    setReadyForAnalysis(false);
    setCaption("");
    setError(null);
    setState("waiting_wake");
  }, []);

  const listenForUser = useCallback(async () => {
    if (!activeRef.current || !sessionIdRef.current) return;

    setState("listening");
    setCaption("");

    try {
      const blob = await recordUntilSilence();
      if (!activeRef.current) return;

      setState("processing");
      const result = await api.transcribeAudio(blob);
      const transcript = (result.transcript || result.text || "").trim();

      if (!transcript) {
        setCaption("I didn't catch that. Please try again.");
        await speak("I didn't catch that. Please try again.");
        if (activeRef.current) await listenForUser();
        return;
      }

      if (containsStopPhrase(transcript)) {
        setCaption("You: goodbye");
        await speak("Goodbye. Take care. Say Hi Whisper when you would like to chat again.");
        returnToWake();
        return;
      }

      setCaption(`You: ${transcript}`);
      const turn = await api.sendMessage(sessionIdRef.current, transcript);
      if (!activeRef.current) return;

      setReadyForAnalysis(turn.ready_for_analysis);
      setCaption(turn.reply);

      setState("speaking");
      await speak(turn.reply);
      if (!activeRef.current) return;

      await listenForUser();
    } catch {
      setError("Something went wrong. Say Hi Whisper to try again.");
      setState("error");
      activeRef.current = false;
    }
  }, [returnToWake]);

  const startSession = useCallback(async () => {
    setError(null);
    setState("starting");
    activeRef.current = true;

    try {
      const data = await api.startConversation(locale);
      sessionIdRef.current = data.session_id;
      sessionStorage.setItem("wellbeing_session_id", data.session_id);

      setCaption(data.greeting);
      setState("speaking");
      await speak(data.greeting);
      if (!activeRef.current) return;

      await listenForUser();
    } catch {
      setError("Could not start. Is the backend running?");
      setState("error");
      activeRef.current = false;
    }
  }, [listenForUser, locale]);

  const handleWake = useCallback(() => {
    if (state !== "waiting_wake" && state !== "error") return;
    void startSession();
  }, [startSession, state]);

  useWakeWordListener({
    enabled: state === "waiting_wake" || state === "error",
    onWake: handleWake,
    onError: setError,
  });

  const handleManualStart = () => {
    void startSession();
  };

  const handleFinish = async () => {
    stopSpeaking();
    activeRef.current = false;

    if (readyForAnalysis && sessionIdRef.current && onAnalysisReady) {
      onAnalysisReady(sessionIdRef.current);
      return;
    }

    await speak("Goodbye. Take care. Say Hi Whisper when you would like to chat again.");
    returnToWake();
  };

  useEffect(() => {
    return () => {
      activeRef.current = false;
      stopSpeaking();
    };
  }, []);

  const isActive = ["starting", "speaking", "listening", "processing"].includes(state);

  return (
    <div className="voice-mode">
      <div className="disclaimer-banner" role="note">
        Voice assistant — say <strong>Hi Whisper</strong> or <strong>Hello Whisper</strong> to
        start. Say <strong>goodbye</strong> to end and wait for the next wake phrase. Screening
        only, not a medical diagnosis.
      </div>

      {error && <div className="error-msg">{error}</div>}

      <div className="voice-mode-card card">
        <div
          className={`voice-orb ${isActive ? "active" : ""} ${state === "listening" ? "listening" : ""} ${state === "waiting_wake" ? "waiting" : ""}`}
          aria-hidden="true"
        >
          <span className="voice-orb-icon">🎙</span>
        </div>

        <p className="voice-state-label">{STATE_LABELS[state]}</p>

        {caption && (
          <div className="voice-caption" aria-live="polite">
            {caption}
          </div>
        )}

        <div className="voice-actions">
          {(state === "waiting_wake" || state === "error") && (
            <button className="btn-primary" onClick={handleManualStart}>
              Start without wake phrase
            </button>
          )}

          {isActive && (
            <button className="btn-secondary" onClick={handleFinish}>
              {readyForAnalysis ? "End & view screening report" : "End conversation"}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
