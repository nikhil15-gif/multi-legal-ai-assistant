import React, { useState, useEffect } from 'react';
import {
  CheckCircle2,
  Globe2,
  Moon,
  RefreshCw,
  Settings2,
  Sun,
  Volume2,
  Wifi,
  XCircle,
  Zap,
  Mic,
  Cpu,
  Cloud
} from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';
import { fetchSpeechProviders } from '../services/api';

export default function SettingsPage({ currentLang, setCurrentLang, theme, toggleTheme, aiStatus, onRefreshAiStatus }) {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
  const [checking, setChecking] = useState(false);
  const [notice, setNotice] = useState(null);

  const [voiceProvider, setVoiceProviderState] = useState(() => {
    return localStorage.getItem('legalsaathi_voice_provider') || 'fast-browser';
  });

  const [speechProviders, setSpeechProviders] = useState([
    {
      id: 'fast-browser',
      name: 'Fast Browser Live Speech',
      badge: 'Instant (~50ms)',
      type: 'client',
      available: true,
      description: 'Zero-latency real-time voice typing directly in your browser. No server upload required.'
    },
    {
      id: 'gemini',
      name: 'Gemini Multilingual Audio',
      badge: 'Cloud AI (2-4s)',
      type: 'cloud',
      available: Boolean(aiStatus?.speech_ready),
      description: 'Google Gemini multimodal audio processing with native script preservation.'
    },
    {
      id: 'local-whisper',
      name: 'Local Whisper AI',
      badge: 'Offline Neural (5-15s)',
      type: 'local',
      available: true,
      description: 'Offline faster-whisper neural transcription running locally on your hardware.'
    },
    {
      id: 'groq',
      name: 'Groq Fast Whisper',
      badge: 'Sub-Second Cloud (~300ms)',
      type: 'cloud',
      available: Boolean(aiStatus?.optional_providers?.groq),
      description: 'Ultra-fast Whisper Large V3 running on Groq LPUs.'
    }
  ]);

  useEffect(() => {
    fetchSpeechProviders()
      .then((data) => {
        if (data?.providers?.length) {
          setSpeechProviders(data.providers);
        }
      })
      .catch(() => {});
  }, [aiStatus]);

  const selectVoiceProvider = (id) => {
    setVoiceProviderState(id);
    try {
      localStorage.setItem('legalsaathi_voice_provider', id);
    } catch {}
  };

  const refresh = async () => {
    setChecking(true);
    setNotice(null);
    try {
      await onRefreshAiStatus();
      setNotice('success');
    } catch {
      setNotice('error');
    } finally {
      setChecking(false);
    }
  };
  const isReady = Boolean(aiStatus?.is_ready);

  return (
    <div className="page-enter mx-auto max-w-3xl space-y-5 py-7">
      <header>
        <h1 className="flex items-center gap-2 text-2xl font-extrabold text-slate-900 dark:text-white">
          <Settings2 className="h-6 w-6 text-teal-600" />
          {t.settingsTitle}
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{t.settingsSubtitle}</p>
      </header>

      {/* Language Selection */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
          <Globe2 className="h-5 w-5 text-teal-600" />
          {t.settingsLanguage}
        </h2>
        <div className="mt-4 grid grid-cols-3 gap-2">
          {[
            ['en', 'English'],
            ['hi', 'हिन्दी'],
            ['kn', 'ಕನ್ನಡ']
          ].map(([code, label]) => (
            <button
              key={code}
              onClick={() => setCurrentLang(code)}
              className={`rounded-xl border px-3 py-2.5 text-sm font-semibold transition ${
                currentLang === code
                  ? 'border-teal-500 bg-teal-50 text-teal-800 dark:bg-teal-950/50 dark:text-teal-200'
                  : 'border-slate-200 text-slate-600 hover:border-teal-300 dark:border-slate-700 dark:text-slate-300'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </section>

      {/* Theme Selection */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="font-bold text-slate-900 dark:text-white">{t.settingsTheme}</h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{t.settingsThemeText}</p>
          </div>
          <button
            onClick={toggleTheme}
            aria-label={t.themeToggle}
            className="rounded-xl bg-slate-100 p-3 text-slate-700 transition hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-700"
          >
            {theme === 'dark' ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
          </button>
        </div>
      </section>

      {/* Voice & Speech Input Providers (Coexisting Systems) */}
      <section className="rounded-2xl border border-teal-200 bg-white p-5 shadow-sm dark:border-teal-950 dark:bg-slate-900">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
              <Mic className="h-5 w-5 text-teal-600" />
              Voice Input Providers (Multi-Engine)
            </h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              Select your active voice input provider. All four systems coexist and can be switched dynamically.
            </p>
          </div>
          <span className="inline-flex items-center gap-1 rounded-full bg-teal-100 px-2.5 py-0.5 text-xs font-semibold text-teal-800 dark:bg-teal-900/60 dark:text-teal-200">
            <Zap className="h-3 w-3" /> 4 Engines Available
          </span>
        </div>

        <div className="mt-4 space-y-2.5">
          {speechProviders.map((p) => {
            const isSelected = voiceProvider === p.id;
            return (
              <label
                key={p.id}
                onClick={() => selectVoiceProvider(p.id)}
                className={`flex cursor-pointer items-start justify-between rounded-xl border p-3.5 transition ${
                  isSelected
                    ? 'border-teal-500 bg-teal-50/70 ring-1 ring-teal-500 dark:bg-teal-950/40'
                    : 'border-slate-200 hover:border-teal-300 dark:border-slate-800 dark:hover:border-slate-700'
                }`}
              >
                <div className="flex items-start gap-3">
                  <input
                    type="radio"
                    name="voiceProvider"
                    checked={isSelected}
                    onChange={() => selectVoiceProvider(p.id)}
                    className="mt-1 text-teal-600 focus:ring-teal-500"
                  />
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-slate-900 dark:text-white text-sm">{p.name}</span>
                      <span
                        className={`rounded-md px-1.5 py-0.5 text-[10px] font-bold ${
                          p.id === 'fast-browser'
                            ? 'bg-amber-100 text-amber-900 dark:bg-amber-950/50 dark:text-amber-200'
                            : p.id === 'groq'
                            ? 'bg-purple-100 text-purple-900 dark:bg-purple-950/50 dark:text-purple-200'
                            : p.id === 'gemini'
                            ? 'bg-blue-100 text-blue-900 dark:bg-blue-950/50 dark:text-blue-200'
                            : 'bg-emerald-100 text-emerald-900 dark:bg-emerald-950/50 dark:text-emerald-200'
                        }`}
                      >
                        {p.badge}
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{p.description}</p>
                  </div>
                </div>

                <div className="ml-2 shrink-0">
                  {p.available ? (
                    <span className="flex items-center gap-1 text-[11px] font-medium text-emerald-600 dark:text-emerald-400">
                      <CheckCircle2 className="h-3.5 w-3.5" /> Ready
                    </span>
                  ) : (
                    <span className="text-[11px] font-medium text-slate-400">Needs API Key</span>
                  )}
                </div>
              </label>
            );
          })}
        </div>
      </section>

      {/* AI Health & Generation Providers */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
              <Wifi className="h-5 w-5 text-teal-600" />
              {t.settingsStatus}
            </h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              {t.provider}: <strong className="text-teal-600">{aiStatus?.provider || 'Ollama'}</strong> · {t.model}:{' '}
              {aiStatus?.active_model || 'llama3.1'}
            </p>
          </div>
          <button
            onClick={refresh}
            disabled={checking}
            className="inline-flex items-center gap-2 rounded-xl border border-teal-200 bg-teal-50 px-3 py-2 text-sm font-semibold text-teal-800 transition hover:bg-teal-100 disabled:opacity-60 dark:border-teal-900 dark:bg-teal-950/40 dark:text-teal-200"
          >
            <RefreshCw className={`h-4 w-4 ${checking ? 'animate-spin' : ''}`} />
            {checking ? t.checking : t.settingsRefresh}
          </button>
        </div>

        <div
          className={`mt-4 flex items-center gap-2 rounded-xl px-3 py-2 text-sm ${
            isReady
              ? 'bg-emerald-50 text-emerald-800 dark:bg-emerald-950/35 dark:text-emerald-200'
              : 'bg-amber-50 text-amber-900 dark:bg-amber-950/35 dark:text-amber-200'
          }`}
        >
          {isReady ? <CheckCircle2 className="h-4 w-4" /> : <XCircle className="h-4 w-4" />} {isReady ? t.online : t.offline} ·{' '}
          {aiStatus?.message || t.statusOffline}
        </div>

        {/* Optional Fast Providers Status */}
        <div className="mt-4 grid grid-cols-1 sm:grid-cols-3 gap-2 pt-2 border-t border-slate-100 dark:border-slate-800 text-xs">
          <div className="rounded-lg bg-slate-50 dark:bg-slate-800/60 p-2.5">
            <span className="font-semibold text-slate-700 dark:text-slate-200 flex items-center gap-1">
              <Cpu className="w-3.5 h-3.5 text-teal-600" /> Local Ollama:
            </span>
            <span className="text-slate-500 dark:text-slate-400 text-[11px] block mt-0.5">
              {aiStatus?.ollama_reachable ? '🟢 Connected (llama3.1)' : '🔴 Offline'}
            </span>
          </div>
          <div className="rounded-lg bg-slate-50 dark:bg-slate-800/60 p-2.5">
            <span className="font-semibold text-slate-700 dark:text-slate-200 flex items-center gap-1">
              <Zap className="w-3.5 h-3.5 text-purple-600" /> Groq Ultra-Fast:
            </span>
            <span className="text-slate-500 dark:text-slate-400 text-[11px] block mt-0.5">
              {aiStatus?.optional_providers?.groq ? '🟢 Ready (LPU)' : '⚪ Set GROQ_API_KEY'}
            </span>
          </div>
          <div className="rounded-lg bg-slate-50 dark:bg-slate-800/60 p-2.5">
            <span className="font-semibold text-slate-700 dark:text-slate-200 flex items-center gap-1">
              <Cloud className="w-3.5 h-3.5 text-blue-600" /> Cloud LLMs:
            </span>
            <span className="text-slate-500 dark:text-slate-400 text-[11px] block mt-0.5">
              {aiStatus?.optional_providers?.openai ? 'OpenAI: Ready' : 'Claude/OpenAI: Standby'}
            </span>
          </div>
        </div>

        {notice === 'error' && <p className="mt-2 text-xs text-red-600 dark:text-red-300">{t.statusOffline}</p>}
      </section>

      {/* TTS Read-Aloud Audio */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
          <Volume2 className="h-5 w-5 text-teal-600" />
          {t.speech}
        </h2>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          {aiStatus?.speech_ready ? t.speechReady : t.speechNeedsKey}
        </p>
      </section>
    </div>
  );
}
