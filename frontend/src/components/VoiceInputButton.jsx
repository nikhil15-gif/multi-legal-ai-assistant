import React from 'react';
import { Mic, MicOff, Loader2, Zap } from 'lucide-react';

export default function VoiceInputButton({
  isStarting,
  isListening,
  isTranscribing,
  isSupported,
  onToggle,
  language,
  t,
  provider = 'fast-browser'
}) {
  if (!isSupported) {
    return (
      <button
        type="button"
        disabled
        aria-label={t.voiceUnavailable}
        title={t.voiceUnavailable}
        className="p-2.5 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-400 cursor-not-allowed opacity-60"
      >
        <MicOff className="w-5 h-5" />
      </button>
    );
  }

  const isFast = provider === 'fast-browser';
  const providerLabel = isFast
    ? 'Fast Live Speech (Browser)'
    : provider === 'groq'
    ? 'Groq Fast Whisper'
    : provider === 'gemini'
    ? 'Gemini Cloud Speech'
    : 'Local Whisper';

  return (
    <button
      type="button"
      onClick={onToggle}
      disabled={isStarting || isTranscribing}
      aria-label={`${isStarting ? t.voiceWait : isTranscribing ? t.voiceTranscribing : isListening ? t.voiceStop : t.voiceStart} (${providerLabel})`}
      title={`${isStarting ? t.voiceWait : isTranscribing ? t.voiceTranscribing : isListening ? t.voiceStop : t.voiceStart} — ${providerLabel}`}
      className={`relative p-2.5 rounded-xl transition-all flex items-center justify-center focus:outline-none ${
        isListening
          ? 'bg-red-500 text-white shadow-lg shadow-red-500/30 ring-4 ring-red-200 dark:ring-red-950 animate-pulse'
          : isFast
          ? 'bg-teal-50 dark:bg-teal-950/40 text-teal-700 dark:text-teal-300 hover:bg-teal-100 dark:hover:bg-teal-900/60 border border-teal-200 dark:border-teal-800'
          : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700'
      }`}
    >
      {isStarting || isTranscribing ? (
        <Loader2 className="w-5 h-5 animate-spin" />
      ) : (
        <div className="relative">
          <Mic className={`w-5 h-5 ${isListening ? 'animate-bounce' : ''}`} />
          {isFast && !isListening && (
            <Zap className="absolute -top-1.5 -right-2 w-3 h-3 text-amber-500 fill-amber-500" />
          )}
        </div>
      )}

      {isListening && (
        <span className="absolute -top-1 -right-1 flex h-3 w-3">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
          <span className="relative inline-flex rounded-full h-3 w-3 bg-red-600"></span>
        </span>
      )}
    </button>
  );
}
