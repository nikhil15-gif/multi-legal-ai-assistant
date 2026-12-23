import { useState, useEffect, useCallback, useRef } from 'react';
import { transcribeAudioRecording, normalizeScript, isNativeMobileApp, shouldUseRemoteVoiceEndpoint } from '../services/api';
import { isNativeAndroidSpeechAvailable, listenWithNativeAndroid } from '../services/nativeSpeech';

const LANGUAGE_CODE_MAP = {
  en: 'en-IN',
  hi: 'hi-IN',
  kn: 'kn-IN',
  ta: 'ta-IN',
  te: 'te-IN',
  bn: 'bn-IN',
  mr: 'mr-IN',
  gu: 'gu-IN',
  ml: 'ml-IN',
  pa: 'pa-IN',
  or: 'or-IN',
  auto: 'en-IN'
};

/**
 * Dual-engine speech recognition hook:
 * 1. Google Web Speech Recognition (webkitSpeechRecognition) for real-time streaming where supported.
 * 2. MediaRecorder + backend Gemini/Whisper transcription (/api/speech/transcribe) as automatic
 *    seamless fallback whenever Web Speech errors, fails to start, or cannot capture speech cleanly.
 */
export function useSpeechRecognition(language = 'auto') {
  const [isStarting, setIsStarting] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [microphonePermission, setMicrophonePermission] = useState('unknown');
  const [transcript, setTranscript] = useState('');
  const [transcriptLanguage, setTranscriptLanguage] = useState(null);
  const [error, setError] = useState(null);

  const recognitionRef = useRef(null);
  const recorderRef = useRef(null);
  const streamRef = useRef(null);
  const chunksRef = useRef([]);
  const recordingStartedAtRef = useRef(0);
  const timeoutRef = useRef(null);
  const startWatchdogRef = useRef(null);
  const usingWebSpeechRef = useRef(false);
  const preferBackendRecorderRef = useRef(false);
  const backendVoiceRetryAfterRef = useRef(0);
  const manualStopRef = useRef(false);
  const latestTranscriptRef = useRef('');

  const hasWebSpeech = typeof window !== 'undefined' && Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
  const hasMediaRecorder = typeof window !== 'undefined'
    && typeof MediaRecorder !== 'undefined'
    && Boolean(navigator.mediaDevices?.getUserMedia);

  const hasNativeAndroidSpeech = isNativeAndroidSpeechAvailable();
  const isSupported = hasNativeAndroidSpeech || hasWebSpeech || hasMediaRecorder;

  const detachRecognition = useCallback(() => {
    if (startWatchdogRef.current) {
      window.clearTimeout(startWatchdogRef.current);
      startWatchdogRef.current = null;
    }
    const recognition = recognitionRef.current;
    if (recognition) {
      try {
        recognition.onstart = null;
        recognition.onresult = null;
        recognition.onerror = null;
        recognition.onend = null;
        recognition.abort();
      } catch {
        // ignore
      }
      recognitionRef.current = null;
    }
  }, []);

  const clearRecordingResources = useCallback(() => {
    if (timeoutRef.current) {
      window.clearTimeout(timeoutRef.current);
      timeoutRef.current = null;
    }
    detachRecognition();

    const recorder = recorderRef.current;
    if (recorder && recorder.state !== 'inactive') {
      recorder.ondataavailable = null;
      recorder.onstop = null;
      recorder.onerror = null;
      try {
        recorder.stop();
      } catch {
        // ignore
      }
    }
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    recorderRef.current = null;
  }, [detachRecognition]);

  useEffect(() => () => {
    clearRecordingResources();
  }, [clearRecordingResources]);

  useEffect(() => {
    if (!navigator.permissions?.query) return undefined;
    let mounted = true;
    let permissionStatus;
    navigator.permissions.query({ name: 'microphone' })
      .then((status) => {
        if (!mounted) return;
        permissionStatus = status;
        setMicrophonePermission(status.state);
        status.onchange = () => setMicrophonePermission(status.state);
      })
      .catch(() => {
        // Some browsers do not expose microphone permission state
      });
    return () => {
      mounted = false;
      if (permissionStatus) permissionStatus.onchange = null;
    };
  }, []);

  const startMediaRecorderFallback = useCallback(async (targetLang) => {
    if (!hasMediaRecorder) {
      setIsStarting(false);
      setIsListening(false);
      const originHint = typeof window !== 'undefined' && !window.isSecureContext
        ? ' Open the app on http://localhost:5173/ (browsers block microphone access on insecure LAN IPs).'
        : ' Please check browser microphone permissions.';
      setError(`Microphone recording is unavailable.${originHint}`);
      return;
    }

    try {
      setError(null);
      setIsStarting(true);
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true
        }
      });
      setIsStarting(false);
      setMicrophonePermission('granted');
      streamRef.current = stream;

      const mimeType = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4']
        .find((type) => MediaRecorder.isTypeSupported(type));
      const recorder = new MediaRecorder(stream, mimeType ? { mimeType } : undefined);
      recorderRef.current = recorder;
      chunksRef.current = [];
      usingWebSpeechRef.current = false;

      recorder.ondataavailable = (event) => {
        if (event.data?.size) chunksRef.current.push(event.data);
      };
      recorder.onerror = () => {
        setError('The microphone recording failed. Check microphone access and try again.');
        setIsListening(false);
        setIsTranscribing(false);
        clearRecordingResources();
      };
      recorder.onstop = async () => {
        const audioBlob = new Blob(chunksRef.current, { type: recorder.mimeType || 'audio/webm' });
        chunksRef.current = [];
        const recordingDuration = Date.now() - recordingStartedAtRef.current;
        setIsListening(false);
        clearRecordingResources();

        if (!audioBlob.size || recordingDuration < 250) {
          setError('No audio was captured. Hold or wait a moment while speaking, then tap Stop.');
          return;
        }

        setIsTranscribing(true);
        try {
          const result = await transcribeAudioRecording(audioBlob, targetLang);
          if (!result.text?.trim()) throw new Error('No speech was detected. Please try again.');
          const norm = await normalizeScript(result.text.trim(), targetLang);
          const finalText = (norm && norm.converted && norm.text) ? norm.text : result.text.trim();
          latestTranscriptRef.current = finalText;
          setTranscript(finalText);
          setTranscriptLanguage(norm?.language || result.language || targetLang);
        } catch (err) {
          const msg = err?.message || '';
          if (/failed to fetch|networkerror|load failed|timed out|unreachable|no backend server/i.test(msg)) {
            preferBackendRecorderRef.current = false;
            backendVoiceRetryAfterRef.current = Date.now() + 20000;
            if (isNativeAndroidSpeechAvailable()) {
              setIsTranscribing(false);
              try {
                setIsListening(true);
                const nativeRes = await listenWithNativeAndroid(targetLang);
                if (nativeRes?.text?.trim()) {
                  const textVal = nativeRes.text.trim();
                  latestTranscriptRef.current = textVal;
                  setTranscript(textVal);
                  setTranscriptLanguage(nativeRes.language || targetLang);
                  return;
                }
              } catch (nativeErr) {
                const code = String(nativeErr?.code || nativeErr?.message || '');
                if (/CANCELED/i.test(code)) return;
              } finally {
                setIsListening(false);
              }
            }
            const hasNativeFallback = typeof window !== 'undefined'
              && Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
            setError(
              hasNativeFallback
                ? 'Voice server unreachable — tap the microphone again to try Android voice input, open Settings for server URL, or type below.'
                : 'Could not reach the voice transcription server. Open Settings to configure your backend URL, or type your question below.'
            );
          } else {
            setError(msg || 'Voice transcription failed. Please try again or type your question.');
          }
        } finally {
          setIsTranscribing(false);
        }
      };

      recorder.start(250);
      recordingStartedAtRef.current = Date.now();
      setIsListening(true);

      timeoutRef.current = window.setTimeout(() => {
        if (recorder.state === 'recording') recorder.stop();
      }, 45000);
    } catch (err) {
      setIsStarting(false);
      clearRecordingResources();
      setIsListening(false);
      if (err.name === 'NotAllowedError' || err.name === 'SecurityError') {
        setMicrophonePermission('denied');
        setError('Allow microphone access for this site in your browser settings, then try again.');
      } else if (err.name === 'NotFoundError') {
        setError('No microphone found. Please connect a microphone or type your question.');
      } else {
        setError('Could not access the microphone. Check device permissions and try again.');
      }
    }
  }, [clearRecordingResources, hasMediaRecorder]);

  const startListening = useCallback(async () => {
    setError(null);
    setTranscript('');
    setTranscriptLanguage(null);
    latestTranscriptRef.current = '';
    manualStopRef.current = false;

    if (!isSupported) {
      setError('Microphone recording is unavailable in this browser. Please open http://localhost:5173/ in Chrome or Edge.');
      return;
    }

    const SpeechRecognition = typeof window !== 'undefined'
      ? (window.SpeechRecognition || window.webkitSpeechRecognition)
      : null;

    const remoteVoiceAvailable = shouldUseRemoteVoiceEndpoint();
    const backendVoiceCoolDown = Date.now() < backendVoiceRetryAfterRef.current;

    if (isNativeAndroidSpeechAvailable() && (!remoteVoiceAvailable || backendVoiceCoolDown)) {
      try {
        clearRecordingResources();
        setIsStarting(true);
        setIsListening(true);
        const nativeRes = await listenWithNativeAndroid(language);
        setIsStarting(false);
        setIsListening(false);
        if (nativeRes?.text?.trim()) {
          const norm = await normalizeScript(nativeRes.text.trim(), language);
          const finalText = (norm && norm.converted && norm.text) ? norm.text : nativeRes.text.trim();
          latestTranscriptRef.current = finalText;
          setTranscript(finalText);
          setTranscriptLanguage(norm?.language || nativeRes.language || language);
          return;
        }
        setError('No speech was recognized. Tap the microphone and speak clearly.');
        return;
      } catch (nativeErr) {
        setIsStarting(false);
        setIsListening(false);
        const errTag = String(nativeErr?.code || nativeErr?.message || '');
        if (/CANCELED/i.test(errTag)) {
          return;
        }
        if (/NO_SPEECH/i.test(errTag)) {
          setError('No speech was detected. Tap the mic and speak clearly.');
          return;
        }
        // If Google/Android native recognizer is unavailable on this ROM, fall through to WebSpeech/MediaRecorder
      }
    }

    const shouldUseBackendRecorder =
      ((remoteVoiceAvailable && !backendVoiceCoolDown) && hasMediaRecorder && (isNativeMobileApp() || preferBackendRecorderRef.current || language === 'auto'))
      || (!SpeechRecognition && hasMediaRecorder);

    if (!shouldUseBackendRecorder && SpeechRecognition) {
      try {
        clearRecordingResources();
        setIsStarting(true);

        // Inside Capacitor Android WebView, request getUserMedia once first so Android shows
        // its native RECORD_AUDIO permission dialog cleanly before SpeechRecognition starts.
        if (isNativeMobileApp() && navigator.mediaDevices?.getUserMedia && microphonePermission !== 'granted') {
          try {
            const permStream = await navigator.mediaDevices.getUserMedia({ audio: true });
            permStream.getTracks().forEach((tr) => tr.stop());
            setMicrophonePermission('granted');
          } catch (permErr) {
            setIsStarting(false);
            if (permErr?.name === 'NotAllowedError' || permErr?.name === 'SecurityError') {
              setMicrophonePermission('denied');
              setError('Microphone permission was denied. Enable Microphone for LegalSaathi AI in Android Settings.');
              return;
            }
          }
        }

        const recognition = new SpeechRecognition();
        recognitionRef.current = recognition;

        const langCode = LANGUAGE_CODE_MAP[language] || 'en-IN';
        recognition.lang = langCode;
        recognition.continuous = false;
        recognition.interimResults = true;
        recognition.maxAlternatives = 1;

        let accumulated = '';
        let startedAt = 0;

        startWatchdogRef.current = window.setTimeout(() => {
          if (!startedAt && hasMediaRecorder) {
            preferBackendRecorderRef.current = true;
            detachRecognition();
            void startMediaRecorderFallback(language);
          }
        }, 2000);

        recognition.onstart = () => {
          if (startWatchdogRef.current) {
            window.clearTimeout(startWatchdogRef.current);
            startWatchdogRef.current = null;
          }
          startedAt = Date.now();
          setIsStarting(false);
          setIsListening(true);
          usingWebSpeechRef.current = true;
          setMicrophonePermission('granted');
        };

        recognition.onresult = (event) => {
          let interim = '';
          for (let i = event.resultIndex; i < event.results.length; ++i) {
            const transcriptChunk = event.results[i][0].transcript;
            if (event.results[i].isFinal) {
              accumulated += `${transcriptChunk} `;
            } else {
              interim += transcriptChunk;
            }
          }
          const text = (accumulated + interim).trim();
          if (text) {
            latestTranscriptRef.current = text;
            setTranscript(text);
            setTranscriptLanguage(language);
          }
        };

        recognition.onerror = (event) => {
          if (startWatchdogRef.current) {
            window.clearTimeout(startWatchdogRef.current);
            startWatchdogRef.current = null;
          }
          setIsStarting(false);
          setIsListening(false);

          if (event.error === 'not-allowed') {
            detachRecognition();
            setMicrophonePermission('denied');
            setError('Microphone access was denied. Please allow microphone permissions in your browser.');
            return;
          }

          if (hasMediaRecorder) {
            // Avoid sticky broken Web Speech on network/aborted/service-not-allowed/early no-speech
            if (event.error !== 'no-speech' || (startedAt && Date.now() - startedAt < 2500)) {
              preferBackendRecorderRef.current = true;
            }
            detachRecognition();
            void startMediaRecorderFallback(language);
            return;
          }

          detachRecognition();
          if (event.error === 'no-speech') {
            setError('No speech was detected. Tap the mic and speak clearly.');
          } else {
            setError('Voice recognition failed. Please check microphone permissions or try again.');
          }
        };

        recognition.onend = async () => {
          if (startWatchdogRef.current) {
            window.clearTimeout(startWatchdogRef.current);
            startWatchdogRef.current = null;
          }
          setIsStarting(false);
          setIsListening(false);
          recognitionRef.current = null;

          const finalVal = (accumulated.trim() || latestTranscriptRef.current.trim());
          if (finalVal) {
            setTranscript(finalVal);
            setIsTranscribing(true);
            try {
              const norm = await normalizeScript(finalVal, language);
              if (norm && norm.converted && norm.text) {
                latestTranscriptRef.current = norm.text;
                setTranscript(norm.text);
                setTranscriptLanguage(norm.language || language);
              }
            } catch {
              // keep original transcript
            } finally {
              setIsTranscribing(false);
            }
          } else if (hasMediaRecorder && !manualStopRef.current && startedAt && (Date.now() - startedAt < 1800)) {
            preferBackendRecorderRef.current = true;
            await startMediaRecorderFallback(language);
          } else {
            if (hasMediaRecorder) preferBackendRecorderRef.current = true;
            setError('No speech was captured by browser voice mode. Tap the microphone again to record via Gemini Speech.');
          }
        };

        recognition.start();
        return;
      } catch {
        detachRecognition();
        preferBackendRecorderRef.current = true;
        await startMediaRecorderFallback(language);
        return;
      }
    }

    await startMediaRecorderFallback(language);
  }, [clearRecordingResources, detachRecognition, hasMediaRecorder, isSupported, language, startMediaRecorderFallback]);

  const stopListening = useCallback(() => {
    manualStopRef.current = true;
    if (usingWebSpeechRef.current && recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch {
        // ignore
      }
      setIsListening(false);
      return;
    }
    const recorder = recorderRef.current;
    if (recorder?.state === 'recording') {
      recorder.stop();
    }
  }, []);

  const clearError = useCallback(() => setError(null), []);

  return {
    isStarting,
    isListening,
    isTranscribing,
    microphonePermission,
    transcript,
    transcriptLanguage,
    error,
    clearError,
    isSupported,
    startListening,
    stopListening
  };
}
