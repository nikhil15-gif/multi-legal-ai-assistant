import React, { useState } from 'react';
import { CheckCircle2, Globe2, Moon, RefreshCw, Settings2, Sun, Volume2, Wifi, XCircle } from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';

export default function SettingsPage({ currentLang, setCurrentLang, theme, toggleTheme, aiStatus, onRefreshAiStatus }) {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
  const [checking, setChecking] = useState(false);
  const [notice, setNotice] = useState(null);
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
        <h1 className="flex items-center gap-2 text-2xl font-extrabold text-slate-900 dark:text-white"><Settings2 className="h-6 w-6 text-teal-600" />{t.settingsTitle}</h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{t.settingsSubtitle}</p>
      </header>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white"><Globe2 className="h-5 w-5 text-teal-600" />{t.settingsLanguage}</h2>
        <div className="mt-4 grid grid-cols-3 gap-2">
          {[
            ['en', 'English'], ['hi', 'हिन्दी'], ['kn', 'ಕನ್ನಡ']
          ].map(([code, label]) => <button key={code} onClick={() => setCurrentLang(code)} className={`rounded-xl border px-3 py-2.5 text-sm font-semibold transition ${currentLang === code ? 'border-teal-500 bg-teal-50 text-teal-800 dark:bg-teal-950/50 dark:text-teal-200' : 'border-slate-200 text-slate-600 hover:border-teal-300 dark:border-slate-700 dark:text-slate-300'}`}>{label}</button>)}
        </div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-start justify-between gap-4">
          <div><h2 className="font-bold text-slate-900 dark:text-white">{t.settingsTheme}</h2><p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{t.settingsThemeText}</p></div>
          <button onClick={toggleTheme} aria-label={t.themeToggle} className="rounded-xl bg-slate-100 p-3 text-slate-700 transition hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-700">{theme === 'dark' ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}</button>
        </div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
              <Wifi className="h-5 w-5 text-teal-600" />
              AI Engine Status & Providers
            </h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              LegalSaathi AI runs dual AI providers equally: Local Ollama for private offline use and Google Gemini Flash for ultra-fast generation.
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

        {/* Dual Provider Grid */}
        <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
          {/* Google Gemini Flash Card */}
          <div className="p-3.5 rounded-xl border border-amber-200 dark:border-amber-900/50 bg-amber-50/50 dark:bg-amber-950/20 space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-bold text-xs text-amber-900 dark:text-amber-200 flex items-center gap-1.5">
                ⚡ Google Gemini Flash
              </span>
              <span className={`text-[10px] px-2 py-0.5 rounded-full font-bold uppercase ${
                aiStatus?.gemini_reachable
                  ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
                  : 'bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-400'
              }`}>
                {aiStatus?.gemini_reachable ? 'Active' : 'Offline'}
              </span>
            </div>
            <div className="text-xs text-slate-600 dark:text-slate-300 space-y-1">
              <div><span className="text-slate-400">Model:</span> <span className="font-mono font-medium">{aiStatus?.gemini_model || 'gemini-3-flash-preview'}</span></div>
              <div><span className="text-slate-400">Speed:</span> <span className="text-emerald-600 font-semibold font-mono">{aiStatus?.gemini_latency_ms ? `${aiStatus.gemini_latency_ms} ms (~1.5s)` : '~1.5s ultra-fast'}</span></div>
              <div><span className="text-slate-400">Feature:</span> Cloud multilingual (EN, HI, KN)</div>
            </div>
          </div>

          {/* Local Ollama Card */}
          <div className="p-3.5 rounded-xl border border-blue-200 dark:border-blue-900/50 bg-blue-50/50 dark:bg-blue-950/20 space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-bold text-xs text-blue-900 dark:text-blue-200 flex items-center gap-1.5">
                🦙 Local Ollama Engine
              </span>
              <span className={`text-[10px] px-2 py-0.5 rounded-full font-bold uppercase ${
                aiStatus?.ollama_reachable
                  ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
                  : 'bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-400'
              }`}>
                {aiStatus?.ollama_reachable ? 'Active' : 'Offline'}
              </span>
            </div>
            <div className="text-xs text-slate-600 dark:text-slate-300 space-y-1">
              <div><span className="text-slate-400">Model:</span> <span className="font-mono font-medium">{aiStatus?.active_model || 'llama3.1:latest'}</span></div>
              <div><span className="text-slate-400">Privacy:</span> <span className="text-blue-600 font-semibold">100% Local (CPU/GPU)</span></div>
              <div><span className="text-slate-400">Target Model:</span> {aiStatus?.target_model_installed ? 'Installed' : 'Downloading'}</div>
            </div>
          </div>
        </div>

        <div className={`mt-3 flex items-center gap-2 rounded-xl px-3 py-2 text-sm ${isReady ? 'bg-emerald-50 text-emerald-800 dark:bg-emerald-950/35 dark:text-emerald-200' : 'bg-amber-50 text-amber-900 dark:bg-amber-950/35 dark:text-amber-200'}`}>
          {isReady ? <CheckCircle2 className="h-4 w-4" /> : <XCircle className="h-4 w-4" />} {isReady ? t.online : t.offline} · {aiStatus?.message || t.statusOffline}
        </div>
        {notice === 'error' && <p className="mt-2 text-xs text-red-600 dark:text-red-300">{t.statusOffline}</p>}
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white"><Volume2 className="h-5 w-5 text-teal-600" />{t.speech}</h2>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">{aiStatus?.speech_ready ? t.speechReady : t.speechNeedsKey}</p>
      </section>
    </div>
  );
}
