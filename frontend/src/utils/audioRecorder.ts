export interface RecordOptions {
  maxDurationMs?: number;
  silenceDurationMs?: number;
  silenceThreshold?: number;
}

export async function recordUntilSilence(
  options: RecordOptions = {}
): Promise<Blob> {
  const {
    maxDurationMs = 30_000,
    silenceDurationMs = 2_000,
    silenceThreshold = 0.012,
  } = options;

  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  const mediaRecorder = new MediaRecorder(stream);
  const chunks: Blob[] = [];

  const audioContext = new AudioContext();
  const source = audioContext.createMediaStreamSource(stream);
  const analyser = audioContext.createAnalyser();
  analyser.fftSize = 2048;
  source.connect(analyser);

  const dataArray = new Float32Array(analyser.fftSize);
  let silenceStart: number | null = null;
  let started = false;

  return new Promise((resolve, reject) => {
    const cleanup = () => {
      stream.getTracks().forEach((track) => track.stop());
      void audioContext.close();
    };

    const maxTimer = window.setTimeout(() => {
      if (mediaRecorder.state === "recording") {
        mediaRecorder.stop();
      }
    }, maxDurationMs);

    mediaRecorder.ondataavailable = (event) => {
      if (event.data.size > 0) chunks.push(event.data);
    };

    mediaRecorder.onstop = () => {
      window.clearTimeout(maxTimer);
      window.clearInterval(pollId);
      cleanup();
      resolve(new Blob(chunks, { type: "audio/webm" }));
    };

    mediaRecorder.onerror = () => {
      window.clearTimeout(maxTimer);
      window.clearInterval(pollId);
      cleanup();
      reject(new Error("Recording failed"));
    };

    mediaRecorder.start(250);
    const startTime = Date.now();

    const pollId = window.setInterval(() => {
      analyser.getFloatTimeDomainData(dataArray);
      let sum = 0;
      for (const sample of dataArray) {
        sum += sample * sample;
      }
      const rms = Math.sqrt(sum / dataArray.length);
      const elapsed = Date.now() - startTime;

      if (rms > silenceThreshold) {
        started = true;
        silenceStart = null;
        return;
      }

      if (!started && elapsed < 800) {
        return;
      }

      if (silenceStart === null) {
        silenceStart = Date.now();
      } else if (Date.now() - silenceStart >= silenceDurationMs && started) {
        if (mediaRecorder.state === "recording") {
          mediaRecorder.stop();
        }
      }
    }, 100);
  });
}
