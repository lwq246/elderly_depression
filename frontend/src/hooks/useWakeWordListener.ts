import { useEffect, useRef } from "react";
import { containsWakePhrase, getSpeechRecognition } from "../utils/speech";

interface UseWakeWordListenerOptions {
  enabled: boolean;
  onWake: () => void;
  onError?: (message: string) => void;
}

export function useWakeWordListener({
  enabled,
  onWake,
  onError,
}: UseWakeWordListenerOptions) {
  const onWakeRef = useRef(onWake);
  const firedRef = useRef(false);

  useEffect(() => {
    onWakeRef.current = onWake;
  }, [onWake]);

  useEffect(() => {
    if (!enabled) return;

    firedRef.current = false;
    const recognition = getSpeechRecognition();
    if (!recognition) {
      onError?.("Wake phrase needs Chrome or Edge. Use the button below instead.");
      return;
    }

    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = "en-GB";

    recognition.onresult = (event: SpeechRecognitionEvent) => {
      if (firedRef.current) return;

      let transcript = "";
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        transcript += event.results[i][0].transcript;
      }

      if (containsWakePhrase(transcript)) {
        firedRef.current = true;
        recognition.stop();
        onWakeRef.current();
      }
    };

    recognition.onerror = () => {
      if (!firedRef.current) {
        onError?.("Could not hear you. Check your microphone and try again.");
      }
    };

    recognition.onend = () => {
      if (!firedRef.current && enabled) {
        try {
          recognition.start();
        } catch {
          // ignore restart races
        }
      }
    };

    try {
      recognition.start();
    } catch {
      onError?.("Microphone is not available.");
    }

    return () => {
      firedRef.current = true;
      recognition.onend = null;
      recognition.stop();
    };
  }, [enabled, onError]);
}
