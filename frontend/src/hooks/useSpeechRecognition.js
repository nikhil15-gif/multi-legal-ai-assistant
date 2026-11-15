import { useState, useEffect, useCallback, useRef } from 'react';
import { transcribeAudioRecording } from '../services/api';

/**
 * Multilingual Voice Input Hook supporting multiple coexisting providers:
 * 1. 'fast-browser': Ultra-fast live speech recognition (SpeechRecognition API, ~50ms latency, zero server delay)
 * 2. 'gemini': Cloud multimodal speech-to-text via Google Gemini API
 * 3. 'local-whisper': Local offline neural transcription via faster-whisper
 * 4. 'groq': Sub-second cloud Whisper Large V3 via Groq LPUs
 */
export function useSpeechRecognition(language = 'auto') {
  const [provider, setProviderState] = useState(() => {
    return localStorage.getItem('legalsaathi_voice_provider') || 'fast-browser';
  });

  const [isStarting, setIsStarting] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [microphonePermission, setMicrophonePermission] = useState('unknown');
  const [transcript, setTranscript] = useState('');
  const [transcriptLanguage, setTranscriptLanguage] = useState(null);
  const [error, setError] = useState(null);

  const recorderRef = useRef(null);
  const streamRef = useRef(null);
  const chunksRef = useRef([]);
  const timeoutRef = useRef(null);
  const recordingStartedAtRef = useRef(0);
  const speechRecognitionRef = useRef(null);

  const hasWebSpeech = typeof window !== 'undefined' && Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
  const hasMediaRecorder = typeof window !== 'undefined'
    && typeof MediaRecorder !== 'undefined'
    && Boolean(navigator.mediaDevices?.getUserMedia);

  const isSupported = hasWebSpeech || hasMediaRecorder;

  const setProvider = useCallback((newProvider) => {
    setProviderState(newProvider);
    try {
      localStorage.setItem('legalsaathi_voice_provider', newProvider);
    } catch {
      // LocalStorage access may fail in restricted sandboxes
    }
  }, []);

  const clearRecordingResources = useCallback(() => {
    if (timeoutRef.current) {
      window.clearTimeout(timeoutRef.current);
      timeoutRef.current = null;
    }
    const recorder = recorderRef.current;
    if (recorder && recorder.state !== 'inactive') {
      recorder.onstop = null;
      recorder.onerror = null;
      recorder.stop();
    }
    if (speechRecognitionRef.current) {
      try {
        speechRecognitionRef.current.abort();
      } catch {
        // Ignore abort error
      }
      speechRecognitionRef.current = null;
    }
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    recorderRef.current = null;
  }, []);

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
      .catch(() => {});
    return () => {
      mounted = false;
      if (permissionStatus) permissionStatus.onchange = null;
    };
  }, []);

  // Web Speech API language code mapping (BCP-47)
  const getBcp47Language = useCallback((lang) => {
    if (lang === 'hi') return 'hi-IN';
    if (lang === 'kn') return 'kn-IN';
    if (lang === 'en') return 'en-IN';
    return 'en-IN';
  }, []);

  const startListening = useCallback(async () => {
    setError(null);
    setTranscript('');
    setTranscriptLanguage(null);

    if (!isSupported) {
      setError('Microphone input is unavailable in this browser. Please use Chrome, Edge, or Firefox.');
      return;
    }

    // 1. FAST BROWSER LIVE DICTATION (Web Speech API)
    if (provider === 'fast-browser' && hasWebSpeech) {
      try {
        setIsStarting(true);
        const SpeechRecConstructor = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecConstructor();
        speechRecognitionRef.current = recognition;

        recognition.lang = getBcp47Language(language);
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.maxAlternatives = 1;

        recognition.onstart = () => {
          setIsStarting(false);
          setIsListening(true);
          setMicrophonePermission('granted');
        };

        recognition.onresult = (event) => {
          let accumulated = '';
          for (let i = 0; i < event.results.length; i++) {
            accumulated += event.results[i][0].transcript;
          }
          if (accumulated.trim()) {
            setTranscript(accumulated.trim());
            setTranscriptLanguage(language === 'auto' ? 'en' : language);
          }
        };

        recognition.onerror = (event) => {
          setIsStarting(false);
          setIsListening(false);
          if (event.error === 'not-allowed') {
            setMicrophonePermission('denied');
            setError('Allow microphone access for this site, then try again.');
          } else if (event.error === 'no-speech') {
            setError('No speech was detected. Please try again.');
          } else {
            setError(`Speech recognition notice: ${event.error}. Switching to backend audio mode.`);
          }
        };

        recognition.onend = () => {
          setIsListening(false);
          setIsStarting(false);
        };

        recognition.start();
        return;
      } catch (err) {
        setIsStarting(false);
        setIsListening(false);
        logger.error('Fast browser speech recognition init failed, falling back to MediaRecorder:', err);
      }
    }

    // 2. BACKEND AUDIO RECORDING FLOW (Gemini, Local-Whisper, Groq)
    try {
      setIsStarting(true);
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
          channelCount: { ideal: 1 },
          sampleRate: { ideal: 48000 },
          sampleSize: { ideal: 16 }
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

      recorder.ondataavailable = (event) => {
        if (event.data?.size) chunksRef.current.push(event.data);
      };

      recorder.onerror = () => {
        setError('Microphone recording encountered an error. Please try again.');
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

        if (!audioBlob.size || recordingDuration < 600) {
          setError('No audio was captured. Please speak clearly into the microphone.');
          return;
        }

        setIsTranscribing(true);
        try {
          // Pass the chosen provider (gemini, local-whisper, or groq) to the backend
          const activeBackendProvider = provider === 'fast-browser' ? 'gemini' : provider;
          const result = await transcribeAudioRecording(audioBlob, language, activeBackendProvider);
          if (!result.text?.trim()) throw new Error('No speech was detected. Please try again.');
          setTranscript(result.text.trim());
          setTranscriptLanguage(result.language || 'en');
        } catch (err) {
          setError(err.message || 'Voice transcription failed. Please try again or type your question.');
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
        setError('Allow microphone access for this site in your browser, then press the mic again.');
      } else if (err.name === 'NotFoundError') {
        setError('No microphone was found. Connect a microphone or type your question.');
      } else {
        setError('Could not start microphone recording. Check permissions and try again.');
      }
    }
  }, [clearRecordingResources, getBcp47Language, hasWebSpeech, isSupported, language, provider]);

  const stopListening = useCallback(() => {
    if (speechRecognitionRef.current) {
      try {
        speechRecognitionRef.current.stop();
      } catch {
        // Ignore stop error
      }
      speechRecognitionRef.current = null;
    }
    const recorder = recorderRef.current;
    if (recorder?.state === 'recording') recorder.stop();
    setIsListening(false);
  }, []);

  const clearError = useCallback(() => setError(null), []);

  return {
    provider,
    setProvider,
    isStarting,
    isListening,
    isTranscribing,
    microphonePermission,
    transcript,
    transcriptLanguage,
    error,
    clearError,
    isSupported,
    hasWebSpeech,
    startListening,
    stopListening
  };
}
