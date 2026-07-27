const WAKE_PATTERNS = [
  "hi whisper",
  "hey whisper",
  "hello whisper",
  "high whisper",
  "hi, whisper",
  "hey, whisper",
  "hello, whisper",
];

const STOP_PATTERNS = [
  "goodbye",
  "good bye",
  "bye bye",
  "stop listening",
  "end conversation",
  "that's all",
  "thats all",
];

export function containsWakePhrase(text: string): boolean {
  const normalised = text.toLowerCase().replace(/[^\w\s,]/g, "");
  return WAKE_PATTERNS.some((phrase) => normalised.includes(phrase));
}

export function containsStopPhrase(text: string): boolean {
  const normalised = text.toLowerCase().trim();
  return STOP_PATTERNS.some(
    (phrase) => normalised === phrase || normalised.endsWith(phrase)
  );
}

export function speak(text: string, rate = 0.92): Promise<void> {
  return new Promise((resolve) => {
    if (!window.speechSynthesis) {
      resolve();
      return;
    }

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = rate;
    utterance.pitch = 1;
    utterance.lang = "en-GB";
    utterance.onend = () => resolve();
    utterance.onerror = () => resolve();
    window.speechSynthesis.speak(utterance);
  });
}

export function stopSpeaking(): void {
  window.speechSynthesis?.cancel();
}

export function getSpeechRecognition(): SpeechRecognition | null {
  const ctor =
    window.SpeechRecognition ??
    (window as unknown as { webkitSpeechRecognition?: typeof SpeechRecognition })
      .webkitSpeechRecognition;
  return ctor ? new ctor() : null;
}
