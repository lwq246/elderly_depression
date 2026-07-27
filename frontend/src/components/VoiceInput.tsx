import { useCallback, useRef, useState } from "react";
import { api } from "../api/client";

interface VoiceInputProps {
  onTranscription: (text: string) => void;
  disabled?: boolean;
}

export default function VoiceInput({ onTranscription, disabled }: VoiceInputProps) {
  const [recording, setRecording] = useState(false);
  const [processing, setProcessing] = useState(false);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };

      recorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        setProcessing(true);
        try {
          const result = await api.transcribeAudio(blob);
          onTranscription(result.transcript || result.text);
        } catch {
          onTranscription("");
        } finally {
          setProcessing(false);
        }
      };

      mediaRecorderRef.current = recorder;
      recorder.start();
      setRecording(true);
    } catch {
      alert("Microphone access is required for voice input. Please allow access and try again.");
    }
  }, [onTranscription]);

  const stopRecording = useCallback(() => {
    mediaRecorderRef.current?.stop();
    setRecording(false);
  }, []);

  return (
    <button
      type="button"
      className={`btn-record ${recording ? "recording" : ""}`}
      onClick={recording ? stopRecording : startRecording}
      disabled={disabled || processing}
      aria-label={recording ? "Stop recording" : "Start voice recording"}
    >
      {processing ? "Processing…" : recording ? "Stop speaking" : "Speak your answer"}
    </button>
  );
}
