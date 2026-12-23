import React, { useEffect, useRef, useState } from 'react';
import { Scale, Copy, Check, Sparkles, BookOpen, AlertCircle, Volume2, VolumeX, ShieldAlert, FileText, ExternalLink, Calendar, MapPin } from 'lucide-react';
import SourceCard from './SourceCard';
import MarkdownContent from './MarkdownContent';
import { synthesizeSpeech, isNativeMobileApp, getApiBaseUrl } from '../services/api';
import { isNativeAndroidSpeechAvailable, speakWithNativeAndroid, stopNativeAndroidSpeech } from '../services/nativeSpeech';
import { TRANSLATIONS } from '../services/i18n';

export default function ChatMessage({ message, onSelectFollowUp, currentLang }) {
  const isUser = message.role === 'user';
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
  const [copied, setCopied] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [speechPlaybackError, setSpeechPlaybackError] = useState('');
  const [speechVoices, setSpeechVoices] = useState([]);
  const [isPreparingSpeech, setIsPreparingSpeech] = useState(false);
  const activeAudioRef = useRef(null);
  const activeAudioUrlRef = useRef(null);
  const speechRequestRef = useRef(0);
  const speechStartTimerRef = useRef(null);
  const modelLabel = /knowledge base fallback|grounded-kb-synthesizer/i.test(message.modelUsed || '')
    ? t.statusFallback
    : message.modelUsed;

  useEffect(() => {
    if (typeof window === 'undefined' || !window.speechSynthesis) return undefined;
    const speech = window.speechSynthesis;
    const updateVoices = () => setSpeechVoices(speech.getVoices());
    updateVoices();
    speech.addEventListener?.('voiceschanged', updateVoices);
    return () => {
      speech.removeEventListener?.('voiceschanged', updateVoices);
      speech.cancel();
      activeAudioRef.current?.pause();
      if (activeAudioUrlRef.current) URL.revokeObjectURL(activeAudioUrlRef.current);
    };
  }, []);

  const clearAudio = () => {
    const audio = activeAudioRef.current;
    if (audio) {
      audio.onended = null;
      audio.onerror = null;
      audio.pause();
      audio.removeAttribute('src');
      audio.load();
      activeAudioRef.current = null;
    }
    if (activeAudioUrlRef.current) {
      URL.revokeObjectURL(activeAudioUrlRef.current);
      activeAudioUrlRef.current = null;
    }
  };

  const playGeminiSpeech = async (plainText, languageCode, requestId, fallbackToDeviceSpeech = null) => {
    if (speechRequestRef.current !== requestId) return;
    setIsPreparingSpeech(true);
    setSpeechPlaybackError('');
    try {
      const audioBlob = await synthesizeSpeech(plainText, languageCode);
      if (speechRequestRef.current !== requestId) return;

      const audioUrl = URL.createObjectURL(audioBlob);
      const audio = new Audio(audioUrl);
      activeAudioUrlRef.current = audioUrl;
      activeAudioRef.current = audio;
      audio.onended = () => {
        if (speechRequestRef.current !== requestId) return;
        clearAudio();
        setIsSpeaking(false);
        setIsPreparingSpeech(false);
      };
      audio.onerror = () => {
        if (speechRequestRef.current !== requestId) return;
        clearAudio();
        setIsSpeaking(false);
        setIsPreparingSpeech(false);
        if (fallbackToDeviceSpeech) {
          fallbackToDeviceSpeech();
        } else {
          setSpeechPlaybackError(t.playbackError);
        }
      };
      await audio.play();
      if (speechRequestRef.current === requestId) {
        setIsSpeaking(true);
        setIsPreparingSpeech(false);
      }
    } catch (error) {
      if (speechRequestRef.current !== requestId) return;
      clearAudio();
      setIsSpeaking(false);
      setIsPreparingSpeech(false);
      if (fallbackToDeviceSpeech) {
        fallbackToDeviceSpeech();
      } else {
        setSpeechPlaybackError(error.message || t.playbackError);
      }
    }
  };

  const handleCopy = () => {
    if (message.content) {
      navigator.clipboard.writeText(message.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleSpeak = () => {
    if (!message.content) return;
    const speech = typeof window !== 'undefined' ? window.speechSynthesis : null;
    setSpeechPlaybackError('');
    if (isSpeaking || isPreparingSpeech) {
      speechRequestRef.current += 1;
      speech?.cancel();
      void stopNativeAndroidSpeech();
      clearAudio();
      setIsSpeaking(false);
      setIsPreparingSpeech(false);
      return;
    }

    speech?.cancel();
    void stopNativeAndroidSpeech();
    clearAudio();
    const originalText = String(message.content);
    const plainText = originalText
      .replace(/```[\s\S]*?```/g, ' ')
      .replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1')
      .replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, '$1')
      .replace(/https?:\/\/\S+/g, ' ')
      .replace(/[*_~`>#]/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();
    if (!plainText) return;

    const SUPPORTED_VOICE_LANGS = ['en', 'hi', 'kn', 'ta', 'te', 'bn', 'mr', 'gu', 'ml', 'pa', 'or'];
    const LANG_LOCALES = {
      en: 'en-IN', hi: 'hi-IN', kn: 'kn-IN', ta: 'ta-IN', te: 'te-IN',
      bn: 'bn-IN', mr: 'mr-IN', gu: 'gu-IN', ml: 'ml-IN', pa: 'pa-IN', or: 'or-IN'
    };
    const requestedLanguage = (message.language || '').toLowerCase().split('-')[0];
    const detectScriptLang = (text) => {
      if (/[\u0C80-\u0CFF]/.test(text)) return 'kn';
      if (/[\u0B80-\u0BFF]/.test(text)) return 'ta';
      if (/[\u0C00-\u0C7F]/.test(text)) return 'te';
      if (/[\u0980-\u09FF]/.test(text)) return 'bn';
      if (/[\u0A80-\u0AFF]/.test(text)) return 'gu';
      if (/[\u0D00-\u0D7F]/.test(text)) return 'ml';
      if (/[\u0A00-\u0A7F]/.test(text)) return 'pa';
      if (/[\u0B00-\u0B7F]/.test(text)) return 'or';
      if (/[\u0900-\u097F]/.test(text)) return 'hi';
      return 'en';
    };
    const languageCode = SUPPORTED_VOICE_LANGS.includes(requestedLanguage)
      ? requestedLanguage
      : detectScriptLang(originalText);
    const requestId = ++speechRequestRef.current;
    if (speechStartTimerRef.current) {
      window.clearTimeout(speechStartTimerRef.current);
      speechStartTimerRef.current = null;
    }
    const availableVoices = speechVoices.length ? speechVoices : speech?.getVoices?.() || [];
    const matchingVoice = availableVoices.find(
      (voice) => voice.lang.toLowerCase().split('-')[0] === languageCode
    );
    const remoteEndpointReady = Boolean(getApiBaseUrl());

    const speakWithDeviceTts = (allowCloudFallback = true) => {
      if (!speech || speechRequestRef.current !== requestId) return;
      const utterance = new SpeechSynthesisUtterance(plainText);
      utterance.lang = LANG_LOCALES[languageCode] || 'en-IN';
      if (matchingVoice) utterance.voice = matchingVoice;
      let started = false;
      speechStartTimerRef.current = window.setTimeout(() => {
        speechStartTimerRef.current = null;
        if (!started && speechRequestRef.current === requestId) {
          speech.cancel();
          if (allowCloudFallback && remoteEndpointReady) {
            void playGeminiSpeech(plainText, languageCode, requestId);
          } else {
            setIsSpeaking(false);
            setSpeechPlaybackError(t.playbackError);
          }
        }
      }, 2500);
      utterance.onstart = () => {
        started = true;
        if (speechStartTimerRef.current) {
          window.clearTimeout(speechStartTimerRef.current);
          speechStartTimerRef.current = null;
        }
        if (speechRequestRef.current === requestId) setIsSpeaking(true);
      };
      utterance.onend = () => {
        if (speechStartTimerRef.current) {
          window.clearTimeout(speechStartTimerRef.current);
          speechStartTimerRef.current = null;
        }
        if (speechRequestRef.current === requestId) setIsSpeaking(false);
      };
      utterance.onerror = (event) => {
        if (speechStartTimerRef.current) {
          window.clearTimeout(speechStartTimerRef.current);
          speechStartTimerRef.current = null;
        }
        if (speechRequestRef.current !== requestId) return;
        setIsSpeaking(false);
        if (event.error !== 'canceled' && event.error !== 'interrupted') {
          if (allowCloudFallback && remoteEndpointReady) {
            void playGeminiSpeech(plainText, languageCode, requestId);
          } else {
            setSpeechPlaybackError(t.playbackError);
          }
        }
      };
      speech.speak(utterance);
    };

    const speakOnNativeAndroid = async () => {
      if (speechRequestRef.current !== requestId) return;
      setIsPreparingSpeech(true);
      setSpeechPlaybackError('');
      try {
        await speakWithNativeAndroid(plainText, languageCode, {
          onStart: () => {
            if (speechRequestRef.current !== requestId) return;
            setIsPreparingSpeech(false);
            setIsSpeaking(true);
          },
          onDone: () => {
            if (speechRequestRef.current !== requestId) return;
            setIsPreparingSpeech(false);
            setIsSpeaking(false);
          },
          onError: () => {
            if (speechRequestRef.current !== requestId) return;
            setIsPreparingSpeech(false);
            setIsSpeaking(false);
            if (speech) {
              speakWithDeviceTts(false);
            } else {
              setSpeechPlaybackError(t.playbackError);
            }
          }
        });
      } catch {
        if (speechRequestRef.current !== requestId) return;
        setIsPreparingSpeech(false);
        if (speech) {
          speakWithDeviceTts(false);
        } else {
          setSpeechPlaybackError(t.playbackError);
        }
      }
    };

    if (isNativeAndroidSpeechAvailable()) {
      if (remoteEndpointReady) {
        void playGeminiSpeech(plainText, languageCode, requestId, () => {
          void speakOnNativeAndroid();
        });
      } else {
        void speakOnNativeAndroid();
      }
      return;
    }

    if ((isNativeMobileApp() && remoteEndpointReady) || !speech || (!matchingVoice && !isNativeMobileApp() && remoteEndpointReady)) {
      void playGeminiSpeech(
        plainText,
        languageCode,
        requestId,
        speech ? () => speakWithDeviceTts(false) : null
      );
      return;
    }

    if (!speech) {
      void playGeminiSpeech(plainText, languageCode, requestId);
      return;
    }

    speakWithDeviceTts(true);
  };

  if (isUser) {
    return (
      <div className="flex justify-end mb-4 animate-fade-in">
        <div className="max-w-[88%] sm:max-w-2xl break-words bg-slate-900 text-white rounded-2xl rounded-tr-sm px-3.5 sm:px-4 py-3 shadow-md">
          <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
          {message.originalRomanized && (
            <p className="text-xs text-amber-200/80 italic mt-1 font-editorial border-t border-slate-800 pt-1">
              Spoken (Phonetic): &ldquo;{message.originalRomanized}&rdquo;
            </p>
          )}
          <div className="flex items-center justify-between mt-2 pt-1 border-t border-slate-800 text-[10px] text-slate-400">
            <div className="flex gap-2">
              {message.jurisdictionState && message.jurisdictionState !== 'National' && (
                <span className="flex items-center gap-1 bg-slate-800 px-1.5 py-0.5 rounded text-teal-300">
                  <MapPin className="w-2.5 h-2.5" />
                  {message.jurisdictionState}
                </span>
              )}
              {message.incidentDate && (
                <span className="flex items-center gap-1 bg-slate-800 px-1.5 py-0.5 rounded text-amber-300">
                  <Calendar className="w-2.5 h-2.5" />
                  {message.incidentDate}
                </span>
              )}
            </div>
            <span>{message.timestamp || t.justNow}</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex items-start gap-2.5 sm:gap-3 mb-5 sm:mb-6 animate-fade-in">
      <div className="w-8 h-8 sm:w-9 sm:h-9 rounded-xl bg-gradient-to-br from-amber-300 via-amber-400 to-amber-600 flex-shrink-0 flex items-center justify-center text-slate-950 shadow-md shadow-amber-500/20 mt-0.5 border border-amber-300/40">
        <Scale className="w-4 h-4 sm:w-5 sm:h-5" />
      </div>

      <div className="flex-1 min-w-0 max-w-3xl editorial-card bg-white dark:bg-slate-900 border border-stone-200/90 dark:border-stone-800 rounded-2xl rounded-tl-xs p-3.5 sm:p-6 shadow-sm space-y-3 sm:space-y-4">
        {/* Header / Meta */}
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-stone-200/80 dark:border-stone-800 pb-2.5">
          <div className="flex items-center space-x-2 flex-wrap gap-1">
            <span className="font-cinzel text-xs font-bold text-stone-900 dark:text-stone-100 tracking-wider uppercase">
              {t.appName}
            </span>
            {message.cached ? (
              <span className="text-[10px] bg-amber-50 dark:bg-amber-950/80 text-amber-800 dark:text-amber-300 font-mono font-bold px-2 py-0.5 rounded border border-amber-300 dark:border-amber-700/60 flex items-center gap-1 shadow-2xs">
                <span>⚡ {message.cacheHitType === 'semantic' ? 'SEMANTIC CACHE' : 'CACHE HIT'} (~1ms)</span>
              </span>
            ) : null}
            {message.aiProvider?.includes('gemini') ? (
              <span className="text-[10px] bg-sky-50 dark:bg-sky-950/80 text-sky-700 dark:text-sky-300 font-semibold px-2 py-0.5 rounded border border-sky-300 dark:border-sky-800 flex items-center gap-1">
                <span>⚡ Gemini Flash</span>
                {message.latencySeconds && <span className="font-mono text-[9px] opacity-80">({message.latencySeconds}s)</span>}
              </span>
            ) : message.aiProvider?.includes('ollama') ? (
              <span className="text-[10px] bg-purple-50 dark:bg-purple-950/80 text-purple-700 dark:text-purple-300 font-semibold px-2 py-0.5 rounded border border-purple-300 dark:border-purple-800 flex items-center gap-1">
                <span>🦙 Ollama Local</span>
                {message.latencySeconds && <span className="font-mono text-[9px] opacity-80">({message.latencySeconds}s)</span>}
              </span>
            ) : modelLabel ? (
              <span className="text-[10px] bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-400 px-2 py-0.5 rounded border border-stone-200 dark:border-stone-700 font-mono">
                {modelLabel}
              </span>
            ) : null}
            {message.language && (
              <span className="text-[10px] bg-stone-100 dark:bg-stone-800 text-stone-700 dark:text-stone-300 px-2 py-0.5 rounded uppercase font-mono font-bold">
                {message.language}
              </span>
            )}
            {message.retrievalModeUsed && (
              <span className="text-[10px] bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-400 px-2 py-0.5 rounded font-mono border border-amber-200/60 dark:border-amber-900/40">
                {message.retrievalModeUsed}
              </span>
            )}
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleSpeak}
              className="text-slate-400 hover:text-teal-600 dark:hover:text-teal-400 p-1 rounded-md transition flex items-center space-x-1 text-xs"
              title={isSpeaking || isPreparingSpeech ? t.stop : t.listen}
              aria-label={isSpeaking || isPreparingSpeech ? t.stop : t.listen}
            >
              {isSpeaking || isPreparingSpeech ? <VolumeX className="w-3.5 h-3.5" /> : <Volume2 className="w-3.5 h-3.5" />}
              <span>{isPreparingSpeech ? t.playbackLoading : isSpeaking ? t.stop : t.listen}</span>
            </button>
            <button
              onClick={handleCopy}
              className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 p-1 rounded-md transition flex items-center space-x-1 text-xs"
              title={t.copyAnswer}
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-500" /> : <Copy className="w-3.5 h-3.5" />}
              <span>{copied ? t.copied : t.copyAnswer}</span>
            </button>
          </div>
        </div>

        {/* Emergency Alert Box if present */}
        {message.emergencyContact?.is_emergency && (
          <div className="bg-red-50 dark:bg-red-950/50 border border-red-300 dark:border-red-900 rounded-xl p-3 text-xs text-red-800 dark:text-red-200 flex items-start space-x-2">
            <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0 mt-0.5" />
            <div>
              <strong className="font-bold">{t.emergencyAlert}: </strong>
              <span>112 · 1091 · 1930</span>
            </div>
          </div>
        )}

        {/* Temporal Validity Warning Box */}
        {message.temporalWarning && (
          <div className="bg-amber-50 dark:bg-amber-950/40 border border-amber-300 dark:border-amber-800 rounded-xl p-3 text-xs text-amber-900 dark:text-amber-200 flex items-start space-x-2">
            <Calendar className="w-4 h-4 text-amber-600 flex-shrink-0 mt-0.5" />
            <div className="leading-relaxed">
              {message.temporalWarning}
            </div>
          </div>
        )}

        {/* Knowledge Base Coverage Status Notice */}
        {message.knowledgeCovered === false && (
          <div className="bg-blue-50 dark:bg-blue-950/40 border border-blue-300 dark:border-blue-800 rounded-xl p-3 text-xs text-blue-900 dark:text-blue-200 flex items-start space-x-2">
            <ShieldAlert className="w-4 h-4 text-blue-600 flex-shrink-0 mt-0.5" />
            <div>
              <strong className="font-bold">Knowledge Base Coverage Notice: </strong>
              <span>This topic is not covered in our verified Indian statutory database. Speculative answers have been withheld to guarantee citation correctness.</span>
            </div>
          </div>
        )}

        {/* Formatted Answer Body */}
        {speechPlaybackError && (
          <p role="status" className="text-xs text-amber-700 dark:text-amber-300">
            {speechPlaybackError}
          </p>
        )}
        <div className="text-sm text-slate-800 dark:text-slate-200 leading-relaxed break-words [overflow-wrap:anywhere]">
          <MarkdownContent content={message.content} />
        </div>

        {/* Key Claim Citations Table / List */}
        {message.claimCitations && message.claimCitations.length > 0 && (
          <div className="pt-2 border-t border-slate-100 dark:border-slate-800">
            <div className="flex items-center space-x-1.5 mb-2">
              <FileText className="w-4 h-4 text-teal-600 dark:text-teal-400" />
              <h4 className="text-xs font-semibold text-slate-700 dark:text-slate-300 uppercase tracking-wider">
                Key Claim Citations & Statutory Applicability
              </h4>
            </div>
            <div className="space-y-2">
              {message.claimCitations.map((claim, idx) => (
                <div key={idx} className="bg-slate-50 dark:bg-slate-800/60 p-2.5 rounded-lg border border-slate-200 dark:border-slate-700 text-xs">
                  <div className="flex items-center justify-between flex-wrap gap-1 font-semibold text-slate-800 dark:text-slate-200">
                    <span>{claim.claim_text}</span>
                    <span className="text-teal-600 dark:text-teal-400 font-mono text-[11px]">
                      {claim.act_name} — {claim.section_number}
                    </span>
                  </div>
                  <div className="mt-1 text-[11px] text-slate-600 dark:text-slate-400 flex flex-wrap gap-2 items-center">
                    <span>In force since: <strong>{claim.effective_date}</strong></span>
                    <span>•</span>
                    <span>Applies to: {claim.applicability}</span>
                    {claim.official_source_url && (
                      <a
                        href={claim.official_source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center text-teal-600 dark:text-teal-400 hover:underline ml-auto"
                      >
                        Official Source <ExternalLink className="w-2.5 h-2.5 ml-0.5" />
                      </a>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Verified Sources Accordion */}
        {message.sources && message.sources.length > 0 && (
          <div className="pt-2 border-t border-slate-100 dark:border-slate-800">
            <div className="flex items-center space-x-1.5 mb-2.5">
              <BookOpen className="w-4 h-4 text-teal-600 dark:text-teal-400" />
              <h4 className="text-xs font-semibold text-slate-700 dark:text-slate-300 uppercase tracking-wider">
                {t.sourcesTitle} ({message.sources.length})
              </h4>
            </div>
            <div className="grid grid-cols-1 gap-2.5">
              {message.sources.map((src, idx) => (
                <SourceCard key={src.document_id || idx} citation={src} currentLang={currentLang} />
              ))}
            </div>
          </div>
        )}

        {/* Follow-up Questions Chips */}
        {message.followUpQuestions && message.followUpQuestions.length > 0 && (
          <div className="pt-2 border-t border-slate-100 dark:border-slate-800">
            <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider mb-2 flex items-center">
              <Sparkles className="w-3.5 h-3.5 text-amber-500 mr-1" />
              {t.followUpTitle}:
            </p>
            <div className="flex flex-wrap gap-1.5">
              {message.followUpQuestions.map((q, idx) => (
                <button
                  key={idx}
                  onClick={() => onSelectFollowUp && onSelectFollowUp(q)}
                  className="text-left text-xs bg-slate-100 dark:bg-slate-800 hover:bg-teal-50 dark:hover:bg-teal-950/60 text-slate-700 dark:text-slate-300 hover:text-teal-700 dark:hover:text-teal-300 border border-slate-200 dark:border-slate-700 rounded-lg px-2.5 py-1.5 transition"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
