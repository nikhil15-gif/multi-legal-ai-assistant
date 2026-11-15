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
              {t.settingsStatus}
            </h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              Coexisting Dual Engines: Google Gemini Flash (Cloud) & Local Ollama (Offline)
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

        {/* Dual AI Providers Status Cards */}
        <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
          {/* Google Gemini Card */}
          <div className="rounded-xl border border-sky-200 bg-sky-50/50 p-4 dark:border-sky-900/60 dark:bg-sky-950/20">
            <div className="flex items-center justify-between">
              <span className="font-bold text-sky-900 dark:text-sky-200 flex items-center gap-1.5 text-sm">
                <span>⚡</span> Google Gemini Flash
              </span>
              <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${aiStatus?.gemini_reachable ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300' : 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300'}`}>
                {aiStatus?.gemini_reachable ? 'Active (Ready)' : 'Unavailable'}
              </span>
            </div>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">
              Model: <span className="font-mono">{aiStatus?.gemini_model || 'gemini-3-flash-preview'}</span>
            </p>
            <div className="mt-2 text-[11px] text-sky-800 dark:text-sky-300 flex items-center gap-2">
              <span>Latency: <strong>{aiStatus?.gemini_latency_ms ? `${aiStatus.gemini_latency_ms} ms` : '~500 ms'}</strong></span>
              <span>·</span>
              <span>Ultra-Fast Cloud Inference</span>
            </div>
          </div>

          {/* Local Ollama Card */}
          <div className="rounded-xl border border-purple-200 bg-purple-50/50 p-4 dark:border-purple-900/60 dark:bg-purple-950/20">
            <div className="flex items-center justify-between">
              <span className="font-bold text-purple-900 dark:text-purple-200 flex items-center gap-1.5 text-sm">
                <span>🦙</span> Local Ollama
              </span>
              <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${aiStatus?.ollama_reachable ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300' : 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300'}`}>
                {aiStatus?.ollama_reachable ? 'Active (Ready)' : 'Offline'}
              </span>
            </div>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">
              Model: <span className="font-mono">{aiStatus?.active_model || 'llama3.1:latest'}</span>
            </p>
            <div className="mt-2 text-[11px] text-purple-800 dark:text-purple-300 flex items-center gap-2">
              <span>Port: <strong>11434</strong></span>
              <span>·</span>
              <span>100% On-Device Privacy</span>
            </div>
          </div>
        </div>

        <div className={`mt-4 flex items-center gap-2 rounded-xl px-3 py-2 text-sm ${isReady ? 'bg-emerald-50 text-emerald-800 dark:bg-emerald-950/35 dark:text-emerald-200' : 'bg-amber-50 text-amber-900 dark:bg-amber-950/35 dark:text-amber-200'}`}>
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
